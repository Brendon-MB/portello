import json
from copy import deepcopy
from datetime import datetime, timezone
import pytest
from sqlalchemy import select,func
from app import main,portal
from app.db import SessionLocal
from app.models import MaintenanceNotice,MailJob,User,Config,MaintenanceMail
from app.maintenance_notices import parse_local,state,overview
from app.security import decrypt
from test_portal import setup,post,logout,login_user
from test_mail_log import transport,smtp


def fields(**changes):
    return {'title':'Planned service update','reason':'Routine service work.','kind':'maintenance','status':'scheduled','services':'Media services','starts':'2030-02-01T09:00','ends':'2030-02-01T11:00','timezone':'UTC','published':'on','revision':'0','update_text':'',**changes}


def create(client,**changes):
    result=post(client,'/admin/maintenance/save',fields(**changes),'/admin/maintenance')
    assert result.status_code==303,result.text
    with SessionLocal() as db:return db.scalar(select(MaintenanceNotice).order_by(MaintenanceNotice.id.desc())).id


def test_drafts_and_published_notices_and_revision_conflicts(client):
    setup(client)
    assert 'Add New Maintenance Notice' in client.get('/admin/maintenance').text
    ident=create(client,published='')
    assert 'Planned service update' not in client.get('/maintenance').text
    result=post(client,'/admin/maintenance/save',fields(id=str(ident),revision='1'),'/admin/maintenance')
    assert result.status_code==303
    assert 'Planned service update' in client.get('/maintenance').text
    assert 'Expected End' in client.get('/maintenance').text
    stale=post(client,'/admin/maintenance/save',fields(id=str(ident),revision='1',title='Stale edit'),'/admin/maintenance')
    assert stale.status_code==409
    assert 'Stale edit' not in client.get('/maintenance').text


def test_member_page_and_admin_permissions(client):
    setup(client);create(client)
    logout(client);login_user(client)
    assert client.get('/maintenance').status_code==200
    assert client.get('/admin/maintenance').status_code==403
    logout(client)
    assert client.get('/maintenance').status_code==401


def test_maintenance_block_preserves_layout_and_shows_dynamic_status(client):
    setup(client)
    layout=deepcopy(portal.DEFAULT)
    layout['blocks'].append(dict(id='maintenance-test',kind='maintenance_tile',region='main',span=6,order=50,title='Service updates',body='',alt=''))
    layout['blocks'].append(dict(id='maintenance-schedule',kind='maintenance_schedule',region='main',span=12,order=60,title='',body='',alt=''))
    portal.validate(layout)
    with SessionLocal() as db:main.set_config(db,'portal_published',json.dumps(layout));db.commit()
    assert 'No Scheduled Maintenance' in client.get('/home').text
    ident=create(client)
    page=client.get('/home').text
    assert 'sync-indicator sync-orange">Maintenance · Scheduled</span>' in page and 'Planned service update' in page
    assert 'href="/maintenance"' in page
    result=post(client,'/admin/maintenance/save',fields(id=str(ident),revision='1',status='resolved',update_text='All services restored.'),'/admin/maintenance')
    assert result.status_code==303
    page=client.get('/home').text
    assert 'No Scheduled Maintenance' in page
    assert 'All services restored.' in client.get('/maintenance').text
    with SessionLocal() as db:assert json.loads(db.get(Config,'portal_published').value)==layout


def test_incident_can_start_now_and_private_text_is_escaped(client):
    setup(client)
    ident=create(client,kind='incident',starts='',ends='',reason='<script>example</script>')
    with SessionLocal() as db:
        notice=db.get(MaintenanceNotice,ident)
        assert notice.status=='in_progress' and overview(db)['state']=='incident'
    page=client.get('/maintenance').text
    assert '&lt;script&gt;example&lt;/script&gt;' in page
    assert '<script>example</script>' not in page


@pytest.mark.parametrize('change',[{'ends':'2030-02-01T08:00'},{'starts':''},{'title':'x\ny'}])
def test_invalid_notice_dates_and_fields_are_rejected(client,change):
    setup(client)
    result=post(client,'/admin/maintenance/save',fields(**change),'/admin/maintenance')
    assert result.status_code==400
    with SessionLocal() as db:assert db.scalar(select(func.count()).select_from(MaintenanceNotice))==0


def test_dst_gaps_and_repeated_times_are_rejected():
    with pytest.raises(ValueError):parse_local('2030-03-31T01:30','Europe/London')
    with pytest.raises(ValueError):parse_local('2030-10-27T01:30','Europe/London')
    assert parse_local('2030-02-01T09:00','UTC')==int(datetime(2030,2,1,9,tzinfo=timezone.utc).timestamp())


def test_start_time_does_not_falsely_complete_maintenance(client):
    setup(client);ident=create(client)
    with SessionLocal() as db:
        notice=db.get(MaintenanceNotice,ident)
        assert state(notice,notice.starts-1)=='scheduled'
        assert state(notice,notice.starts)=='in_progress'
        assert state(notice,notice.ends+1)=='in_progress'


def test_bulk_mail_queues_fifty_users_once_and_uses_delivery_worker(client,transport):
    setup(client);smtp(client);ident=create(client)
    with SessionLocal() as db:
        for n in range(50):db.add(User(name=f'Member {n}',email=f'member{n}@example.com',emby_id=f'maintenance-member-{n}',active=True))
        db.add(User(name='Disabled example',email='disabled@example.com',active=False))
        db.commit()
    response=post(client,f'/admin/maintenance/{ident}/notify',{'revision':'1','confirm':'on'},'/admin/maintenance')
    assert response.status_code==303,response.text
    assert "queued: 51" in client.get(response.headers["location"]).text
    with SessionLocal() as db:
        jobs=list(db.scalars(select(MailJob)))
        assert len(jobs)==51  # administrator plus fifty members
        assert all(json.loads(decrypt(job.payload))['purpose']=='maintenance' for job in jobs)
    response=post(client,f'/admin/maintenance/{ident}/notify',{'revision':'1','confirm':'on'},'/admin/maintenance')
    assert response.status_code==303 and 'queued: 0' in client.get(response.headers['location']).text
    for _ in range(6):main.deliver_mail()
    assert len(transport.messages)==51
    assert all('Planned service update' in message['Subject'] for message in transport.messages)
    assert 'Maintenance and service update' in client.get('/admin/activity/mail').text


def test_email_confirmation_and_current_revision_are_required(client,transport):
    setup(client);smtp(client);ident=create(client)
    assert post(client,f'/admin/maintenance/{ident}/notify',{'revision':'1'},'/admin/maintenance').status_code==400
    assert post(client,f'/admin/maintenance/{ident}/notify',{'revision':'0','confirm':'on'},'/admin/maintenance').status_code==409
    assert post(client,f'/admin/maintenance/{ident}/notify',{'revision':'1','confirm':'on'},'/admin/maintenance').status_code==303
    assert post(client,'/admin/maintenance/save',fields(id=str(ident),revision='1',title='Updated schedule'),'/admin/maintenance').status_code==303
    main.deliver_mail()
    assert not transport.messages  # queued outdated snapshot must not be delivered
    assert post(client,f'/admin/maintenance/{ident}/notify',{'revision':'2','confirm':'on'},'/admin/maintenance').status_code==303
    main.deliver_mail()
    assert len(transport.messages)==1 and 'Updated schedule' in transport.messages[0]['Subject']


def test_maintenance_template_can_be_tested_without_notifying_members(client,transport):
    from test_rich_mail import edit
    setup(client);smtp(client)
    response=edit(client,purpose='maintenance',action='test',subject='${app_name} — maintenance preview',html='<p>${maintenance_reason}</p><a href="${link}">Status</a>')
    assert response.status_code==200,response.text
    assert len(transport.messages)==1
    assert transport.messages[0]['To']=='owner@example.com'
    assert 'Example maintenance reason.' in transport.messages[0].get_body(preferencelist=('html',)).get_content()
    with SessionLocal() as db:assert db.scalar(select(func.count()).select_from(MailJob))==0


def test_builder_exposes_maintenance_blocks_without_modifying_existing_page(client):
    setup(client)
    page=client.get('/admin/design/home')
    assert page.status_code==200
    # The regular block validator accepts both member-page block types.
    for kind in ['maintenance_tile','maintenance_schedule']:
        layout=deepcopy(portal.DEFAULT)
        layout['blocks'].append(dict(id=kind,kind=kind,region='main',span=6,order=50,title='',body='',alt=''))
        portal.validate(layout)


def test_tile_can_be_saved_through_real_builder_and_link_to_custom_page(client):
    from test_application_behavior import state as builder_state,write
    setup(client)
    layout,revision=builder_state()
    layout['blocks']=[dict(id='maintenance-live',kind='maintenance_tile',region='main',span=6,order=10,title='Service status',icon='wrench',url='/pages/maintenance')]
    response=write(client,layout,revision)
    assert response.status_code==200,response.text
    assert 'href="/pages/maintenance"' in client.get('/home').text
    assert 'Service status' in client.get('/home').text
    layout['blocks'][0]['url']='https://example.com'
    with pytest.raises(ValueError):portal.validate(layout)
    layout['blocks'][0]['url']='/maintenance';layout['blocks'][0]['icon']='bad<script>'
    with pytest.raises(ValueError):portal.validate(layout)


def test_draft_and_withdrawn_notice_emails_do_not_send(client,transport):
    setup(client);smtp(client);ident=create(client,published='')
    result=post(client,f'/admin/maintenance/{ident}/notify',{'revision':'1','confirm':'on'},'/admin/maintenance')
    assert result.status_code==400
    assert not transport.messages
    assert post(client,'/admin/maintenance/save',fields(id=str(ident),revision='1'),'/admin/maintenance').status_code==303
    assert post(client,f'/admin/maintenance/{ident}/notify',{'revision':'2','confirm':'on'},'/admin/maintenance').status_code==303
    with SessionLocal() as db:
        owner=db.scalar(select(User).where(User.email=='owner@example.com'));owner.portal_disabled=True;db.commit()
    main.deliver_mail()
    assert not transport.messages


def test_public_beta_defaults_include_empty_tile_without_automatic_emails(client):
    setup(client,fresh_layout=True)
    with SessionLocal() as db:
        layout=json.loads(db.get(Config,'portal_published').value)
        assert any(block['kind']=='maintenance_tile' for block in layout['blocks'])
        assert db.scalar(select(func.count()).select_from(MaintenanceNotice))==0
        assert db.scalar(select(func.count()).select_from(MailJob))==0
    assert 'No Scheduled Maintenance' in client.get('/home').text
    create(client)
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(MailJob))==0


def test_editor_uses_identity_timezone_and_updated_copy(client):
    from app.server_time import configure
    setup(client)
    configure('Europe/London')
    try:
        page=client.get('/admin/maintenance').text
        assert '<h1>' not in page and 'Administration · Maintenance' in page
        assert 'Add New Maintenance Notice' in page
        assert 'Notices stay in draft until published, users can be emailed an advisory after publishing.' in page
        assert 'name="timezone"' not in page and '<datalist' not in page
        ident=create(client,timezone='Invalid/Zone')  # no per-notice override is accepted
        with SessionLocal() as db:
            item=db.get(MaintenanceNotice,ident)
            assert item.timezone=='Europe/London'
            expected=item.starts
        configure('America/New_York')
        page=client.get('/admin/maintenance').text
        assert '2030-02-01T04:00' in page  # same instant, five hours earlier locally
        result=post(client,'/admin/maintenance/save',fields(id=str(ident),revision='1',starts='2030-02-01T04:00',ends='2030-02-01T06:00',notice_timezone='America/New_York'),'/admin/maintenance')
        assert result.status_code==303
        with SessionLocal() as db:assert db.get(MaintenanceNotice,ident).starts==expected
        result=post(client,'/admin/maintenance/save',fields(id=str(ident),revision='2',notice_timezone='Europe/London'),'/admin/maintenance')
        assert result.status_code==409
    finally:
        configure('')


@pytest.mark.parametrize('status,color',[('scheduled','orange'),('in_progress','red'),('resolved','green'),('cancelled','yellow')])
def test_public_notice_formatting_and_badge_colors(client,status,color):
    setup(client)
    create(client,status=status)
    page=client.get('/maintenance').text
    assert '<em>Routine service work.</em>' in page
    assert '<strong>Affected Services:</strong>' in page
    assert '<strong>Start:</strong> <time>' in page
    assert '<strong>Expected End:</strong> <time>' in page
    assert f'class="sync-indicator sync-{color}"' in page
    assert 'section-heading maintenance-page-heading' in page
    assert '<header class="section-heading"' not in page


def test_delete_only_unchanged_drafts_without_any_advisory_history(client):
    setup(client)
    draft=create(client,published='')
    published_id=create(client)
    notified=create(client,published='')
    with SessionLocal() as db:
        db.add(MaintenanceMail(notice_id=notified,revision=1,recipient_hash='example-history'));db.commit()
    page=client.get('/admin/maintenance').text
    assert f'form="delete-notice-{draft}"' in page
    assert f'form="delete-notice-{published_id}"' not in page
    assert f'form="delete-notice-{notified}"' not in page
    for ident,revision in [(draft,'0'),(published_id,'1'),(notified,'1')]:
        assert post(client,f'/admin/maintenance/{ident}/delete',{'revision':revision},'/admin/maintenance').status_code==409
    assert post(client,f'/admin/maintenance/{draft}/delete',{'revision':'1'},'/admin/maintenance').status_code==303
    with SessionLocal() as db:
        assert db.get(MaintenanceNotice,draft) is None
        assert db.get(MaintenanceNotice,published_id) is not None
        assert db.get(MaintenanceNotice,notified) is not None
    assert post(client,f'/admin/maintenance/{draft}/delete',{'revision':'1'},'/admin/maintenance').status_code==404
    logout(client);login_user(client)
    assert post(client,f'/admin/maintenance/{notified}/delete',{'revision':'1'},'/home').status_code==403


def test_admin_schedule_keeps_admin_navigation_and_matches_published_frontend_notices(client):
    setup(client)
    create(client,title='Published Example')
    create(client,title='Private Draft Example',published='')
    public=client.get('/maintenance').text
    response=client.get('/admin/maintenance/schedule')
    assert response.status_code==200
    admin=response.text
    assert 'class="admin-sidebar"' in admin and 'class="admin-content"' in admin
    assert 'href="/admin/maintenance/schedule" aria-current="page"' in admin
    assert 'class="admin-sidebar"' not in public
    for page in [public,admin]:
        assert 'Published Example' in page and 'Private Draft Example' not in page
    logout(client);login_user(client)
    assert client.get('/maintenance').status_code==200
    assert client.get('/admin/maintenance/schedule').status_code==403
    logout(client)
    assert client.get('/admin/maintenance/schedule').status_code==401
