import json
from contextlib import contextmanager
import pytest
from sqlalchemy import select
from app import main,newsletters
from app.db import SessionLocal
from app.models import Config,MailJob,User
from test_portal import setup,post,logout,login_user


def create(client,kind='viewing'):
    response=post(client,'/admin/newsletters/create',{'kind':kind},'/admin/emails')
    assert response.status_code==303
    path=response.headers['location']
    with SessionLocal() as db:value=json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)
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
    assert 'sandbox=""' in editor.text and "script-src 'self'" in editor.headers['content-security-policy']
    assert 'No newsletter is sent' in editor.text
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
        assert json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)['title']=='Weekend viewing'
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


def test_delete_draft_requires_admin_csrf_and_current_version(client):
    setup(client);path,value=create(client);other,_=create(client,'admin')
    from html.parser import HTMLParser
    class Forms(HTMLParser):
        def handle_starttag(self,tag,attrs):
            data=dict(attrs)
            if tag=='form' and data.get('action')==path+'/delete':self.confirmation=data.get('data-confirm-delete','')
    listing=Forms();listing.feed(client.get('/admin/newsletters').text)
    assert value['title'] in listing.confirmation
    assert client.post(path+'/delete',data={'version':'0'},follow_redirects=False).status_code==403
    assert post(client,path+'/delete',{'version':'9'},'/admin/newsletters').status_code==409
    assert client.get(path).status_code==200
    logout(client);login_user(client)
    assert post(client,path+'/delete',{'version':'0'},'/account').status_code==403
    logout(client)
    from test_portal import PASSWORD
    assert post(client,'/login',{'name':'Owner','password':PASSWORD},'/login').status_code==303
    result=post(client,path+'/delete',{'version':'0'},'/admin/newsletters')
    assert result.status_code==303 and result.headers['location']=='/admin/newsletters'
    assert client.get(path).status_code==404 and client.get(other).status_code==200
    with SessionLocal() as db:
        from app.models import AuditEvent
        event=db.scalar(select(AuditEvent).where(AuditEvent.action=='newsletter.delete'))
        assert event and value['title'] in event.detail and path.rsplit('/',1)[-1] in event.detail
        assert db.scalar(select(MailJob)) is None


def test_newsletter_submenus_filter_types_and_follow_the_editor(client):
    from html.parser import HTMLParser
    class Navigation(HTMLParser):
        def __init__(self):super().__init__();self.active=[];self.targets=[]
        def handle_starttag(self,tag,attrs):
            data=dict(attrs)
            if tag=='a':
                self.targets.append(data.get('href',''))
                if data.get('aria-current')=='page':self.active.append(data.get('href',''))
    setup(client)
    admin,_=create(client,'admin');media,_=create(client,'viewing')
    for kind,path,other,label in [('admin',admin,media,'Admin News'),('viewing',media,admin,'Media News')]:
        response=client.get('/admin/newsletters?kind='+kind)
        assert response.status_code==200 and '<h1>'+label+'</h1>' in response.text
        nav=Navigation();nav.feed(response.text)
        assert path in nav.targets and other not in nav.targets
        assert '/admin/newsletters' in nav.active and '/admin/newsletters?kind='+kind in nav.active
        editor=Navigation();editor.feed(client.get(path).text)
        assert '/admin/newsletters?kind='+kind in editor.active
        assert '/admin/newsletters?kind='+('viewing' if kind=='admin' else 'admin') not in editor.active


def test_newsletter_landing_groups_reusable_templates_in_two_panels(client):
    import re
    setup(client);admin,_=create(client,'admin');media,_=create(client,'viewing')
    page=client.get('/admin/newsletters').text
    panels=re.findall(r'<section class="card newsletter-template-panel">(.*?)</section>',page,re.S)
    assert len(panels)==2
    assert '<h2>Admin News Templates</h2>' in panels[0]
    assert '<h2>Media News Templates</h2>' in panels[1]
    assert 'href="'+admin+'"' in panels[0] and 'href="'+media+'"' not in panels[0]
    assert 'href="'+media+'"' in panels[1] and 'href="'+admin+'"' not in panels[1]
    assert 'Saved Drafts' not in page and 'Delete Draft' not in page
    assert 'data-confirm-delete=' in panels[0] and 'data-confirm-delete=' in panels[1]
    editor=client.get(admin).text
    assert 'Save Template' in editor and 'Save Draft' not in editor
