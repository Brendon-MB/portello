import json
from sqlalchemy import select
from app import newsletters
from app.db import SessionLocal
from app.models import Config,MailJob,Language
from test_portal import setup,post
from test_newsletters import create


def enable_french():
    with SessionLocal() as db:
        row=db.get(Language,'fr')
        if row:row.enabled=True
        else:db.add(Language(code='fr',name='Français',enabled=True))
        db.commit()


def test_selectors_match_email_and_admin_has_no_tracearr_preview_selector(client):
    setup(client)
    page=client.get('/admin/newsletters/admin').text
    assert 'id="newsletter-template"' in page and 'name="mail_locale"' in page
    for value in ('admin','viewing','recent','new_season'):assert 'value="'+value+'"' in page
    assert 'id="newsletter-mode"' not in page and 'id="newsletter-user"' in page
    assert 'id="newsletter-mode"' in client.get('/admin/newsletters/viewing').text
    system=client.get('/admin/mail-editor?purpose=verify').text
    assert 'name="mail_locale"' in system and 'class="button quiet" href="/admin/translations?scope=email' not in system
    seasonal=client.get('/admin/mail-editor?purpose=new_season').text
    assert 'value="newsletter:admin"' in seasonal and 'value="newsletter:recent"' in seasonal


def test_template_switch_preserves_selected_language_in_both_editors(client):
    setup(client);enable_french()
    assert client.get('/admin/newsletters?kind=recent&mail_locale=fr',follow_redirects=False).headers['location']=='/admin/newsletters/recent?mail_locale=fr'
    assert client.get('/admin/newsletters?kind=new_season&mail_locale=fr',follow_redirects=False).headers['location']=='/admin/mail-editor?purpose=new_season&mail_locale=fr'
    assert client.get('/admin/mail-editor?purpose=newsletter:admin&mail_locale=fr',follow_redirects=False).headers['location']=='/admin/newsletters/admin?mail_locale=fr'


def test_languages_save_independently_with_separate_versions_and_english_fallback(client):
    setup(client);enable_french();path,value=create(client,'admin')
    value['subject']='English source'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0,'mail_locale':'en'},path).status_code==200
    page=client.get(path+'?mail_locale=fr').text
    assert 'English source' in page and 'data-edit-locale="fr"' in page
    with SessionLocal() as db:
        row,french=newsletters.load(db,'admin','fr')
        assert row is None and french['version']==0 and db.get(Config,'newsletter:admin:fr') is None
    french['subject']='Actualités françaises';french['blocks'][1]['body']='<p>Bonjour {username}</p>'
    save={'payload':json.dumps(french),'version':0,'mail_locale':'fr'}
    assert post(client,path+'/save',save,path).json()['version']==1
    assert post(client,path+'/save',save,path).status_code==409
    with SessionLocal() as db:
        assert json.loads(db.get(Config,'newsletter:admin').value)['subject']=='English source'
        assert json.loads(db.get(Config,'newsletter:admin:fr').value)['subject']=='Actualités françaises'
        assert db.scalar(select(MailJob)) is None
    for action in ('preview','canvas'):
        response=post(client,path+'/'+action,{'payload':json.dumps(french),'mail_locale':'fr'},path)
        assert response.status_code==200,response.text
        html=response.json()['html']
        assert '<html lang="fr">' in html and 'Bonjour' in html
        assert 'SAMPLE DATA' not in html
    assert 'Actualités françaises' in client.get(path+'?mail_locale=fr').text
    assert 'English source' in client.get(path+'?mail_locale=en').text


def test_disabled_unknown_languages_cannot_be_edited_or_saved(client):
    setup(client);path,value=create(client,'admin')
    assert client.get(path+'?mail_locale=unknown').status_code==400
    for action in ('save','canvas','preview'):
        assert post(client,path+'/'+action,{'payload':json.dumps(value),'version':0,'mail_locale':'unknown'},path).status_code==400


def test_administrator_preview_never_fetches_tracearr(client,monkeypatch):
    setup(client);path,value=create(client,'admin')
    def unexpected(*args,**kwargs):raise AssertionError('Administrator preview requested Tracearr')
    monkeypatch.setattr(newsletters,'cached_live_data',unexpected)
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live'},path)
    assert result.status_code==200 and result.json()['mode']=='sample'
    assert 'SAMPLE DATA' not in result.json()['html']
