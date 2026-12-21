import json,time,smtplib
from datetime import datetime,timezone
from types import SimpleNamespace
import pytest
from sqlalchemy import select,func
from app import main,newsletters,newsletter_delivery as delivery
from app.db import SessionLocal
from app.models import Config,User,LibraryPreference,NewsletterPublication,NewsletterSchedule,NewsletterRun,NewsletterDelivery,MailDelivery
from test_portal import setup,post,smtp
from test_mail_log import transport
from test_newsletters import create


def payload(client,ident='admin'):
    path,value=create(client,ident)
    value['blocks']=[{'id':'text','kind':'text','body':'<p>Hello {username}. Published news.</p>'}]
    return path,value


def publish(client,path,value,**extra):
    fields={'payload':json.dumps(value),'version':str(value['version']),'mail_locale':'en','schedule_enabled':'off','schedule_version':'0',**extra}
    audience=post(client,path+'/publication-preview',fields,path)
    assert audience.status_code==200,audience.text
    fields.update(confirm='on',confirmed_count=str(audience.json()['recipients']))
    return post(client,path+'/publish',fields,path)


def test_fixed_editions_duplicate_layouts_languages_and_lock_data_windows(client):
    setup(client);path,value=create(client,'viewing')
    value['subject']='Custom layout subject'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    with SessionLocal() as db:
        _,seven=newsletters.load(db,'viewing');row,thirty=newsletters.load(db,'viewing_30')
        assert row is None and thirty['subject']==seven['subject']
        assert [b['id'] for b in thirty['blocks']]==[b['id'] for b in seven['blocks']]
        assert all(b['days']==7 for b in seven['blocks'] if b['kind'] in newsletters.DATA)
        assert all(b['days']==30 for b in thirty['blocks'] if b['kind'] in newsletters.DATA)
    page=client.get('/admin/newsletters').text
    for ident,label in newsletters.TYPES.items():assert label in page and 'href="/admin/newsletters/'+ident+'"' in page
    assert 'Viewing Roundup (7 days)' in page and 'Recently Added (30 days)' in page


def test_install_and_draft_save_do_not_enable_delivery(client,transport):
    setup(client);smtp(client);path,value=payload(client,'recent')
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    delivery.run_due()
    with SessionLocal() as db:
        assert db.scalar(select(NewsletterPublication)) is None
        assert db.scalar(select(NewsletterRun)) is None
        assert db.scalar(select(NewsletterSchedule)) is None
        pref=LibraryPreference(user_id=db.scalar(select(User.id).where(User.emby_id=='admin-1')));db.add(pref);db.commit()
        assert not any(getattr(pref,key) for key in delivery.PREFS.values())
    assert not transport.messages


def test_test_email_uses_own_confirmed_address_inline_covers_and_no_save(client,transport):
    setup(client);smtp(client);path,value=create(client,'viewing')
    result=post(client,path+'/test',{'payload':json.dumps(value),'mode':'sample','user_id':'999','recipient':'other@example.com'},path)
    assert result.status_code==200,result.text
    assert len(transport.messages)==1
    message=transport.messages[0]
    assert message['To']=='owner@example.com' and 'Hello Owner' in message.get_body(preferencelist=('html',)).get_content()
    assert 'cid:' in message.get_body(preferencelist=('html',)).get_content() and list(message.iter_attachments())==[]
    assert any(part.get_content_maintype()=='image' for part in message.walk())
    with SessionLocal() as db:
        assert json.loads(db.get(Config,'newsletter:viewing').value)['version']==0
        assert db.scalar(select(NewsletterRun)) is None
        log=db.scalar(select(MailDelivery));assert log.context=='newsletter_test' and log.state=='accepted'


def test_admin_publish_requires_confirmation_and_queues_once_then_delivers(client,transport):
    setup(client);smtp(client);path,value=payload(client)
    bad=post(client,path+'/publish',{'payload':json.dumps(value),'version':0},path)
    assert bad.status_code==409
    result=publish(client,path,value)
    assert result.status_code==200,result.text
    assert result.json()['queued']==1 and not transport.messages
    with SessionLocal() as db:
        assert db.scalar(select(NewsletterDelivery)).state=='queued'
        publication=db.get(NewsletterPublication,('admin','en'))
        assert json.loads(publication.content)['blocks'][0]['body']=='<p>Hello {username}. Published news.</p>'
    value['version']=result.json()['version']
    assert publish(client,path,value).status_code==409
    # Later draft edits cannot replace this queued publication.
    value['blocks'][0]['body']='<p>Unpublished secret draft.</p>'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':value['version']},path).status_code==200
    delivery.deliver_pending();delivery.deliver_pending()
    assert len(transport.messages)==1
    html=transport.messages[0].get_body(preferencelist=('html',)).get_content()
    assert 'Published news' in html and 'Unpublished secret draft' not in html
    with SessionLocal() as db:assert db.scalar(select(NewsletterDelivery)).state=='accepted'


def test_media_publication_is_off_until_enabled_and_has_independent_opt_ins(client,monkeypatch):
    setup(client);smtp(client);path,value=payload(client,'viewing_30')
    result=publish(client,path,value)
    assert result.status_code==200,result.text
    with SessionLocal() as db:
        schedule=db.get(NewsletterSchedule,'viewing_30');assert not schedule.enabled and schedule.next_run_at is None
        assert delivery.eligible(db,'viewing_30')==[]
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));pref=LibraryPreference(user_id=user.id,newsletter_viewing_30=True);db.add(pref);db.commit()
        assert [u.id for u in delivery.eligible(db,'viewing_30')]==[user.id]
        assert delivery.eligible(db,'viewing')==[]
    enabled=post(client,path+'/schedule',{'schedule_enabled':'on','schedule_version':result.json()['schedule_version'],'monthday':'31','send_time':'09:30'},path)
    assert enabled.status_code==200,enabled.text
    with SessionLocal() as db:
        schedule=db.get(NewsletterSchedule,'viewing_30');assert schedule.enabled and schedule.next_run_at
    assert post(client,path+'/schedule',{'schedule_enabled':'off','schedule_version':'0'},path).status_code==409


def test_schedule_occurrence_is_deduplicated_and_never_backfills_old_runs(client,monkeypatch):
    setup(client);smtp(client);path,value=payload(client,'recent')
    result=publish(client,path,value,schedule_enabled='on')
    assert result.status_code==200,result.text
    now=int(time.time());monkeypatch.setattr(delivery,'deliver_pending',lambda *a:None)
    with SessionLocal() as db:
        schedule=db.get(NewsletterSchedule,'recent');schedule.next_run_at=now-1;db.commit()
    delivery.run_due(now);delivery.run_due(now)
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(NewsletterRun))==1
        schedule=db.get(NewsletterSchedule,'recent');schedule.next_run_at=now-90000;db.commit()
    delivery.run_due(now)
    with SessionLocal() as db:assert db.scalar(select(func.count()).select_from(NewsletterRun))==1


@pytest.mark.parametrize('change',['opt_out','unverified','disabled','address'])
def test_queued_media_rechecks_recipient_before_sending(client,transport,change):
    setup(client);smtp(client);path,value=payload(client,'recent')
    assert publish(client,path,value,schedule_enabled='on').status_code==200
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));uid=user.id
        pref=LibraryPreference(user_id=uid,newsletter_recent=True);db.add(pref);db.commit()
        delivery.enqueue_run(db,'test-run','recent',delivery.snapshots(db,'recent'));db.commit()
        if change=='opt_out':pref.newsletter_recent=False
        elif change=='unverified':user.email_verified=False
        elif change=='disabled':user.active=False
        else:user.email='replacement@example.com'
        db.commit()
    delivery.deliver_pending()
    assert not transport.messages
    with SessionLocal() as db:assert db.scalar(select(NewsletterDelivery)).state=='skipped'


def test_ambiguous_smtp_attempt_is_not_automatically_resent(client,transport):
    setup(client);smtp(client);path,value=payload(client)
    assert publish(client,path,value).status_code==200
    transport.fail=smtplib.SMTPServerDisconnected('private SMTP details')
    delivery.deliver_pending()
    transport.fail=None;delivery.deliver_pending()
    with SessionLocal() as db:assert db.scalar(select(NewsletterDelivery)).state=='uncertain'
    assert not transport.messages


def test_weekly_monthly_and_dst_dates_are_calendar_based():
    def epoch(value):return int(datetime.fromisoformat(value).timestamp())
    assert delivery.next_occurrence('recent_30',0,31,'09:00','UTC',epoch('2027-02-01T00:00:00+00:00'))==epoch('2027-02-28T09:00:00+00:00')
    assert delivery.next_occurrence('recent_30',0,31,'09:00','UTC',epoch('2028-02-01T00:00:00+00:00'))==epoch('2028-02-29T09:00:00+00:00')
    assert delivery.next_occurrence('viewing',6,1,'02:30','America/New_York',epoch('2026-03-07T00:00:00+00:00'))==epoch('2026-03-08T07:30:00+00:00')
    assert delivery.next_occurrence('viewing',6,1,'01:30','America/New_York',epoch('2026-11-01T05:31:00+00:00'))==epoch('2026-11-08T06:30:00+00:00')


def test_enabled_schedule_requires_published_content(client):
    setup(client)
    response=post(client,'/admin/newsletters/recent/schedule',{'schedule_enabled':'on'},'/admin/newsletters/recent')
    assert response.status_code==400


def test_production_filters_overall_titles_by_recipient_library_access(client,monkeypatch):
    from app.newsletter_artwork import Artwork
    setup(client);_,value=create(client,'viewing')
    value['blocks']=[dict(id='movies',kind='movies',title='Popular',scope='overall',days=7,count=5)]
    monkeypatch.setattr(newsletters,'cached_live_data',lambda *a:{'items':[{'title':'Allowed movie','detail':'2 plays','item_id':'ok'},{'title':'Private movie','detail':'9 plays','item_id':'private'}]})
    monkeypatch.setattr(Artwork,'resolve',lambda self,item,kind,user:'ok' if item['item_id']=='ok' else None)
    monkeypatch.setattr(Artwork,'populate',lambda *a,**k:False)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='admin-1'))
        result=newsletters.render_message(db,value,'live',user,delivery=True)
    assert 'Allowed movie' in result['html'] and 'Private movie' not in result['html'] and not result['data_errors']


def test_schedule_pause_stops_already_queued_media(client,transport):
    setup(client);smtp(client);path,value=payload(client,'recent')
    published=publish(client,path,value,schedule_enabled='on')
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));db.add(LibraryPreference(user_id=user.id,newsletter_recent=True));db.commit()
        delivery.enqueue_run(db,'pause-test','recent',delivery.snapshots(db,'recent'));db.commit()
    assert post(client,path+'/schedule',{'schedule_enabled':'off','schedule_version':published.json()['schedule_version']},path).status_code==200
    delivery.deliver_pending()
    assert not transport.messages
    with SessionLocal() as db:assert db.scalar(select(NewsletterDelivery)).error_code=='schedule_paused'


def test_same_audience_and_published_content_are_required_at_confirmation(client):
    setup(client);smtp(client);path,value=payload(client)
    result=post(client,path+'/publish',{'payload':json.dumps(value),'version':0,'confirm':'on','confirmed_count':'999'},path)
    assert result.status_code==409
    with SessionLocal() as db:
        assert db.scalar(select(NewsletterPublication)) is None and db.scalar(select(NewsletterRun)) is None


def test_thirty_day_copy_preserves_existing_language_content(client):
    from app.models import Language
    setup(client)
    with SessionLocal() as db:
        french=db.get(Language,'fr');french.enabled=True
        value=newsletters.blank('recent');value['subject']='Ajouts français';value['version']=4
        db.add(Config(key='newsletter:recent:fr',value=json.dumps(value)));db.commit()
        row,copy=newsletters.load(db,'recent_30','fr')
        assert row is None and copy['subject']=='Ajouts français' and copy['version']==0
        assert all(b['days']==30 for b in copy['blocks'] if b['kind'] in newsletters.DATA)
        assert json.loads(db.get(Config,'newsletter:recent:fr').value)['version']==4


def test_media_native_disable_and_live_failure_cannot_send_stub_emails(client,transport,monkeypatch):
    setup(client);smtp(client);path,value=payload(client,'recent')
    assert publish(client,path,value,schedule_enabled='on').status_code==200
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));db.add(LibraryPreference(user_id=user.id,newsletter_recent=True));db.commit()
        delivery.enqueue_run(db,'native-disabled','recent',delivery.snapshots(db,'recent'));db.commit()
    monkeypatch.setattr(main.emby,'user',lambda ident:{'Id':ident,'Policy':{'IsDisabled':True}})
    delivery.deliver_pending()
    with SessionLocal() as db:
        assert db.scalar(select(NewsletterDelivery)).error_code=='native_account_unavailable'
        delivery.enqueue_run(db,'data-failure','recent',delivery.snapshots(db,'recent'));db.commit()
    monkeypatch.setattr(main.emby,'user',lambda ident:{'Id':ident,'Policy':{'IsDisabled':False}})
    monkeypatch.setattr(newsletters,'render_message',lambda *a,**k:{'html':'<p>Do not email this error</p>','warnings':[],'data_errors':['Live data unavailable']})
    delivery.deliver_pending()
    with SessionLocal() as db:assert db.scalar(select(NewsletterDelivery).where(NewsletterDelivery.run_key=='data-failure')).state=='failed'
    assert not transport.messages


def test_browser_side_draft_publish_test_and_preview_workflow():
    import subprocess
    subprocess.run(['node','scripts/test_newsletter_workflow.cjs'],check=True)


def test_scheduled_media_sends_only_after_publish_enable_and_user_opt_in(client,transport):
    from app.models import AuditEvent
    setup(client);smtp(client);path,value=payload(client,'recent')
    assert publish(client,path,value,schedule_enabled='on').status_code==200
    now=int(time.time())
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='admin-1'))
        db.add(LibraryPreference(user_id=user.id,newsletter_recent=True));db.get(NewsletterSchedule,'recent').next_run_at=now-1;db.commit()
    delivery.run_due(now);delivery.run_due(now)
    assert len(transport.messages)==1
    message=transport.messages[0]
    assert message['To']=='owner@example.com' and message['Message-ID']
    assert 'Manage newsletter preferences' in message.get_body(preferencelist=('html',)).get_content()
    with SessionLocal() as db:
        assert db.scalar(select(NewsletterDelivery)).state=='accepted'
        audit=db.scalar(select(AuditEvent).where(AuditEvent.action=='newsletter.delivery').order_by(AuditEvent.id.desc()))
        assert json.loads(audit.detail)['actor']=='System'


def test_delivery_migration_preserves_existing_data_and_defaults_new_editions_off(tmp_path):
    import os,sqlite3,subprocess,sys
    path=tmp_path/'newsletter-upgrade.db'
    saved=json.dumps({'subject':'Keep this draft','version':9})
    with sqlite3.connect(path) as db:
        db.executescript("CREATE TABLE alembic_version(version_num VARCHAR(32) NOT NULL PRIMARY KEY); INSERT INTO alembic_version VALUES('0043'); CREATE TABLE users(id INTEGER PRIMARY KEY,email_verified BOOLEAN NOT NULL); INSERT INTO users VALUES(7,1); CREATE TABLE config(key VARCHAR(100) PRIMARY KEY,value TEXT); CREATE TABLE library_preferences(user_id INTEGER PRIMARY KEY,seasons BOOLEAN NOT NULL,email BOOLEAN NOT NULL,statistics BOOLEAN NOT NULL,newsletter_viewing BOOLEAN NOT NULL DEFAULT 0,newsletter_recent BOOLEAN NOT NULL DEFAULT 0); INSERT INTO library_preferences VALUES(7,1,1,0,0,1);")
        db.execute('INSERT INTO config VALUES(?,?)',('newsletter:recent',saved))
    env={**os.environ,'DATABASE_URL':'sqlite:///'+str(path)}
    subprocess.run([sys.executable,'-m','alembic','upgrade','head'],env=env,check=True,capture_output=True,text=True)
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT * FROM library_preferences').fetchone()==(7,1,1,0,0,1,0,0)
        assert db.execute('SELECT value FROM config').fetchone()==(saved,)
        assert db.execute('SELECT email_verified FROM users').fetchone()==(1,)
        tables={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {'newsletter_publications','newsletter_schedules','newsletter_runs','newsletter_deliveries'}<=tables
        assert db.execute('SELECT count(*) FROM newsletter_publications').fetchone()==(0,)
        assert db.execute('SELECT count(*) FROM newsletter_schedules').fetchone()==(0,)
