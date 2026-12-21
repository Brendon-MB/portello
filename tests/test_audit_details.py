import json
from types import SimpleNamespace
from sqlalchemy import select
from app import main
from app.audit import actor_label,config_changes,layout_changes,record,request_action
from app.db import SessionLocal
from app.models import AuditEvent,Config,User
from test_portal import setup,post,logout
from test_rich_mail import edit
from test_visual_studio import design
from app.visual_builder import load
from test_guide_publication import journey,article,content


def latest(action):
    with SessionLocal() as db:
        row=db.scalar(select(AuditEvent).where(AuditEvent.action==action).order_by(AuditEvent.id.desc()))
        assert row is not None
        return row,json.loads(row.detail)


def test_email_template_actions_identify_template_locale_and_actor_without_body(client,monkeypatch):
    setup(client)
    monkeypatch.setattr('app.email_editor.send',lambda *args,**kwargs:None)
    for action in ('save','preview','test'):
        assert edit(client,action=action).status_code in (200,303)
        row,detail=latest('mail.template.'+action)
        assert detail['actor']=='Owner' and row.actor_id is not None
        assert 'Address Verification (verify)' in detail['changes'] and 'Language: en' in detail['changes']
        assert '<h2>' not in detail['changes'] and '{link}' not in detail['changes']
    assert edit(client,action='save',mail_locale='fr').status_code==303
    assert 'Language: fr' in latest('mail.template.save')[1]['changes']


def test_config_differences_are_committed_only_and_private_values_hidden(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db,'app_name','Before');db.commit();db.info.clear()
        main.set_config(db,'app_name','After')
        main.set_config(db,'smtp_password','secret-value')
        db.rollback()
        assert config_changes(db)==''
        main.set_config(db,'app_name','After')
        main.set_config(db,'smtp_password','secret-value');db.commit()
        changes=config_changes(db)
        assert 'app name: Before → After' in changes
        assert 'smtp password: updated' in changes and 'secret-value' not in changes
        main.set_config(db,'app_name','After');db.commit()
        assert config_changes(db)==''


def test_settings_endpoint_records_changed_fields(client):
    setup(client)
    response=post(client,'/admin/settings',{'app_name':'Renamed portal','public_url':'http://testserver','browser_title':'New browser title','date_format':'dd/mm/yyyy'},'/admin/branding')
    assert response.status_code==303
    changes=latest('POST /admin/settings')[1]['changes']
    assert 'app name: Portello → Renamed portal' in changes
    assert 'browser title:' in changes


def test_denied_admin_request_is_anonymous_and_not_a_successful_change(client):
    setup(client);logout(client)
    response=post(client,'/admin/settings',{'app_name':'Should not save','public_url':'http://testserver'},'/login')
    assert response.status_code==401
    row,detail=latest('POST /admin/settings')
    assert row.actor_id is None and detail['actor']=='Anonymous (not signed in)'
    assert 'Settings changed:' not in detail['changes']
    post(client,'/login',{'name':'Owner','password':'AdminPassword123!'})
    page=client.get('/admin/activity?filter=admin').text
    assert 'Attempted' in page and 'Anonymous (not signed in)' in page
    assert '<th>Initiating account</th>' in page and '>Guest<' not in page


def test_guides_identified_on_create_restore_and_unpublish(client):
    setup(client)
    created=journey(client,'emby','new-guide',{'title':'Tablet setup'})
    assert created.status_code==200
    gid=created.json()['id']
    assert 'Tablet setup' in latest('POST /admin/visual-howto/emby/new-guide')[1]['changes']
    value=content();value['title']='Tablet setup'
    assert article(client,gid,'publish',value).status_code==200
    assert article(client,gid,'restore',value).status_code==200
    assert article(client,gid,'unpublish',value).status_code==200
    for action,verb in [('restore','Restored published guide'),('unpublish','Unpublished')]:
        changes=latest(f'POST /admin/visual-guide/{gid}/{action}')[1]['changes']
        assert verb in changes and f'Tablet setup (#{gid})' in changes and 'Application: emby' in changes


def test_header_page_and_changed_settings_are_identified(client):
    setup(client)
    with SessionLocal() as db:value=load(db,'header',True)
    # A block edit is logged by its identity and kind without its content.
    value['blocks'][0]['order']=999
    assert design(client,'header','save',value).status_code==200
    changes=latest('POST /admin/design/header/save')[1]['changes']
    assert 'Page: header' in changes and 'Block ' in changes and 'edited' in changes
    page=client.get('/admin/activity').text
    assert 'Header · Draft saved' in page


def test_metadata_remains_valid_json_and_missing_accounts_not_guests(client):
    setup(client)
    record(None,None,'POST /admin/settings',401,'é'*9000)
    row,detail=latest('POST /admin/settings')
    assert len(detail['changes'])==8000
    assert actor_label(999)=='Unknown account (#999)'
    request=SimpleNamespace(method='GET',url=SimpleNamespace(path='/library/open/private-link-key'))
    assert request_action(request)=='GET /library/open/[hidden]'
    changes=layout_changes({'page_settings':{'title':'Old'},'blocks':[]},{'page_settings':{'title':'New'},'blocks':[]})
    assert changes=='page settings: title changed'
