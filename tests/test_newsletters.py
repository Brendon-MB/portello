import json
from contextlib import contextmanager
import pytest
from sqlalchemy import select
from app import main,newsletters
from app.db import SessionLocal
from app.models import Config,MailJob,User
from test_portal import setup,post,logout,login_user


def create(client,kind='viewing'):
    """Seed a fixed slot for existing persistence/preview regression tests."""
    path='/admin/newsletters/'+kind
    with SessionLocal() as db:
        row=db.get(Config,'newsletter:'+kind)
        if row is None:
            row=Config(key='newsletter:'+kind,value=json.dumps(newsletters.blank(kind)))
            db.add(row);db.commit()
        value=json.loads(row.value)
    assert client.get(path).status_code==200
    return path,value


def test_newsletter_entry_and_editor_are_admin_only(client):
    assert client.get('/admin/newsletters').status_code==401
    setup(client)
    page=client.get('/admin/emails').text
    assert '<h2>Newsletter Templates</h2>' not in page
    assert '<h2>Email Templates</h2>' in page
    assert page.index('href="/admin/emails"')<page.index('href="/admin/newsletters"')<page.index('href="/admin/maintenance"')
    path,value=create(client)
    editor=client.get(path)
    assert editor.status_code==200 and 'data-newsletter-add="movies"' in editor.text
    assert 'sandbox="allow-same-origin"' in editor.text and 'allow-scripts' not in editor.text and "script-src 'self'" in editor.headers['content-security-policy']
    assert 'Save Draft keeps changes private' in editor.text
    logout(client);login_user(client)
    assert client.get('/admin/newsletters').status_code==403 and client.get(path).status_code==403


def test_draft_roundtrip_conflict_and_sample_preview_do_not_send_mail(client):
    setup(client);path,value=create(client)
    value['title']='Weekend viewing';value['blocks'][0]['title']='Hello {username}'
    response=post(client,path+'/save',{'payload':json.dumps(value),'version':0},path)
    assert response.status_code==200 and response.json()['version']==1
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==409
    preview=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'sample'},path)
    assert preview.status_code==200,preview.text
    result=preview.json()
    assert 'SAMPLE DATA' in result['html'] and 'Hello Alex' in result['html']
    assert 'The Grand Budapest Hotel' in result['html'] and '12 h 45 min' in result['html']
    with SessionLocal() as db:
        assert json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)['title']=='Viewing Roundup (7 days)'
        assert db.scalar(select(MailJob)) is None


def test_admin_news_validation_sanitization_and_live_errors(client):
    setup(client);path,value=create(client,'admin')
    value['blocks'][1]['body']='<p>News</p><script>alert(1)</script>'
    result=post(client,path+'/preview',{'payload':json.dumps(value)},path).json()
    assert 'alert(1)' not in result['html'] and '<p>News</p>' in result['html']
    value['blocks'].append({'id':'unauthorized','kind':'movies'})
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==400
    path,value=create(client)
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live'},path).json()
    assert result['mode']=='live' and result['warnings']
    assert 'The Grand Budapest Hotel' not in result['html'] and 'SAMPLE DATA' not in result['html']
    assert 'Live data unavailable' in result['html']


def test_popular_rank_uses_tracearr_plays_viewers_watchtime_and_complete_ties(monkeypatch):
    calls=[]
    def row(ident,title,plays,viewers,watch):return dict(media_id=ident,title=title,plays=plays,unique_users=viewers,watch_time_ms=watch)
    pages=[{'data':[row('a','More plays',20,1,1),row('b','Shorter tie',10,2,3)],'meta':{'nextCursor':'next'}},{'data':[row('c','More viewers',10,4,1),row('d','Longer tie',10,2,10)],'meta':{}}]
    def request(client,method,path,params,timeout):
        calls.append(dict(params));assert path=='api/v2/public/top-media' and timeout==15;return pages.pop(0)
    monkeypatch.setattr(newsletters,'api_request',request)
    result=newsletters.top_media(None,'server-1','movie',30,3)
    assert [r['title'] for r in result]==['More plays','More viewers','Longer tie']
    assert len(calls)==2 and calls[0]['sort']=='plays' and calls[0]['server_id']=='server-1' and calls[1]['cursor']=='next'


def test_live_data_uses_selected_recipient_and_rejects_unmapped_identity(client,monkeypatch):
    setup(client);path,value=create(client)
    with SessionLocal() as db:uid=db.scalar(select(User.id).where(User.emby_id=='user-1'))
    value['blocks']=[{'id':'personal','kind':'series','scope':'user','days':7,'count':5,'title':'Your series'}]
    @contextmanager
    def connection(db):yield object()
    monkeypatch.setattr(newsletters.tracearr,'configured',lambda db:True)
    from app.newsletter_artwork import Artwork
    monkeypatch.setattr(Artwork,'cover',lambda *args,**kwargs:'')
    monkeypatch.setattr(newsletters.tracearr,'connection',connection)
    seen=[]
    def history(db,user,client,params):
        seen.append(user.id);return [{'show_title':'Personal show','duration_ms':120000,'started_at':'2026-12-18T00:00:00Z'}]
    monkeypatch.setattr(newsletters.tracearr,'history',history)
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live','user_id':uid},path).json()
    assert seen==[uid] and 'Personal show' in result['html']
    # Simulate a new fetch after the short-lived live snapshot expires.
    with SessionLocal() as db:
        from app.models import PortalCache
        db.query(PortalCache).update({'checked_at':0});db.commit()
    def reject(*args,**kwargs):raise newsletters.SyncError('identity_mismatch')
    monkeypatch.setattr(newsletters.tracearr,'history',reject)
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live','user_id':uid},path).json()
    assert result['warnings'] and 'Personal show' not in result['html']


def test_invalid_payload_bounds_and_image_urls(client):
    setup(client);path,value=create(client,'admin')
    value['blocks']=[{'id':'button','kind':'button','url':'javascript:alert(1)'}]
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==400
    value['blocks']=[{'id':'same','kind':'heading'}]*2
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==400
    value['blocks']=[{'id':str(n),'kind':'heading'} for n in range(31)]
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==400


def test_bad_ranking_schema_fails_closed(monkeypatch):
    monkeypatch.setattr(newsletters,'api_request',lambda *args,**kwargs:{'data':[], 'meta':None})
    with pytest.raises(newsletters.SyncError):newsletters.top_media(None,'server-1','movie',30,5)


def test_live_personal_preview_requires_recipient_and_respects_statistics_opt_out(client,monkeypatch):
    setup(client);path,value=create(client)
    value['blocks']=[{'id':'summary','kind':'summary','scope':'user','days':7,'count':5,'title':'Your viewing'}]
    monkeypatch.setattr(newsletters.tracearr,'configured',lambda db:True)
    def forbidden(*args,**kwargs):raise AssertionError('Private history must not be fetched')
    monkeypatch.setattr(newsletters.tracearr,'history',forbidden)
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live'},path).json()
    assert result['warnings'] and '12 h 45 min' not in result['html']
    from app.models import LibraryPreference
    with SessionLocal() as db:
        uid=db.scalar(select(User.id).where(User.emby_id=='user-1'))
        pref=db.get(LibraryPreference,uid)
        if not pref:pref=LibraryPreference(user_id=uid);db.add(pref)
        pref.statistics=False;db.commit()
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live','user_id':uid},path).json()
    assert result['warnings'] and '12 h 45 min' not in result['html']


def test_fixed_templates_cannot_be_created_deleted_or_renamed(client):
    setup(client)
    assert post(client,'/admin/newsletters/create',{'kind':'viewing'},'/admin/newsletters').status_code==410
    path,value=create(client)
    assert client.post(path+'/delete',data={'version':'0'},follow_redirects=False).status_code==403
    assert post(client,path+'/delete',{'version':'0'},path).status_code==405
    value['title']='Unbounded campaign name'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    with SessionLocal() as db:
        assert json.loads(db.get(Config,'newsletter:viewing').value)['title']=='Viewing Roundup (7 days)'
        assert db.scalar(select(MailJob)) is None
    logout(client);login_user(client)
    assert post(client,'/admin/newsletters/create',{'kind':'admin'},'/account').status_code==403
    assert post(client,path+'/delete',{'version':1},'/account').status_code==403


def test_fixed_landing_has_three_templates_and_no_newsletter_submenu(client):
    setup(client)
    page=client.get('/admin/newsletters').text
    assert '<h2>Newsletter Templates</h2>' in page
    for kind,label in newsletters.TYPES.items():
        assert 'href="/admin/newsletters/'+kind+'"' in page
        assert '>'+label+'</a>' in page
        editor=client.get('/admin/newsletters/'+kind)
        assert editor.status_code==200 and 'Save Draft' in editor.text
        assert 'id="newsletter-template"' in editor.text and 'name="mail_locale"' in editor.text
        assert 'id="newsletter-title"' not in editor.text
    assert 'Create Template' not in page and 'data-confirm-delete=' not in page and '/create' not in page
    assert '?kind=' not in page and 'Admin News Templates' not in page and 'Media News Templates' not in page
    assert client.get('/admin/newsletters?kind=viewing',follow_redirects=False).headers['location']=='/admin/newsletters/viewing'


def test_default_template_get_and_preview_are_read_only_and_legacy_data_is_retained(client):
    setup(client)
    legacy='newsletter:0123456789abcdef'
    with SessionLocal() as db:
        db.add(Config(key=legacy,value=json.dumps(newsletters.blank('admin'))));db.commit()
    for kind in newsletters.TYPES:
        path='/admin/newsletters/'+kind
        assert client.get(path).status_code==200
        value=newsletters.blank(kind)
        assert post(client,path+'/canvas',{'payload':json.dumps(value)},path).status_code==200
        assert post(client,path+'/preview',{'payload':json.dumps(value),'mode':'sample'},path).status_code==200
    assert client.get('/admin/newsletters/0123456789abcdef').status_code==404
    with SessionLocal() as db:
        assert db.get(Config,legacy) is not None
        assert list(db.scalars(select(Config.key).where(Config.key.in_(['newsletter:'+kind for kind in newsletters.TYPES]))))==[]
        assert db.scalar(select(MailJob)) is None


def test_first_fixed_save_creates_one_slot_and_stale_save_cannot_overwrite(client):
    setup(client);path='/admin/newsletters/recent';value=newsletters.blank('recent')
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==409
    value['kind']='viewing'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':1},path).status_code==400
    with SessionLocal() as db:assert len(list(db.scalars(select(Config).where(Config.key=='newsletter:recent'))))==1
