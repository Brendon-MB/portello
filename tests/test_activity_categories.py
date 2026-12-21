import json,time
import pytest
from sqlalchemy import select
from app.audit import event_category,record,category_expression
from app.db import SessionLocal
from app.models import AuditEvent,User
from test_portal import setup,post,logout


@pytest.mark.parametrize('action,route,expected',[
 ('auth.login',None,'user'),('POST /logout',None,'user'),
 ('captcha.accepted',None,'user'),('POST /captcha/login/challenge',None,'user'),
 ('POST /account/preferences',None,'user'),('POST /account/password',None,'user'),
 ('POST /admin/settings',None,'admin'),('settings.email',None,'admin'),
 ('account.email.confirmation','POST /admin/users/7/account','admin'),
 ('account.email.confirmation','POST /account/email','user'),
 ('POST /admin/maintenance/save',None,'maintenance'),
 ('tool.radarr.GET',None,'admin'),('mail.template.save',None,'admin'),
])
def test_activity_classification_uses_action_and_route(action,route,expected):
    assert event_category(action,route)==expected


def test_admin_sign_in_out_belong_to_user_and_general_not_admin(client):
    setup(client);logout(client)
    assert post(client,'/login',{'name':'Owner','password':'AdminPassword123!','remember':'1'}).status_code==303
    with SessionLocal() as db:
        event=db.scalar(select(AuditEvent).where(AuditEvent.action=='auth.login').order_by(AuditEvent.id.desc()))
        payload=json.loads(event.detail)
        assert payload['category']=='user' and payload['route']=='POST /login'
        assert payload['actor']=='Owner'
        assert 'Authentication: media server; keep me signed in: On' in payload['changes']
        assert 'password' not in payload['changes'].lower()
        signed_out=db.scalar(select(AuditEvent).where(AuditEvent.action=='POST /logout').order_by(AuditEvent.id.desc()))
        assert json.loads(signed_out.detail)['category']=='user'
    for tab in ('user','general'):
        page=client.get('/admin/activity',params={'filter':tab,'q':'Authentication: media server'}).text
        assert 'Authentication: media server' in page
    page=client.get('/admin/activity',params={'filter':'admin','q':'Authentication: media server'}).text
    assert '<div class="audit-details">Authentication: media server' not in page


def test_legacy_role_based_categories_are_corrected_without_rewriting_history(client):
    setup(client)
    with SessionLocal() as db:
        uid=db.scalar(select(User.id).where(User.admin.is_(True)))
        for action,marker,category in [('auth.login','legacy-login-marker','admin'),('POST /logout','legacy-logout-marker','admin'),('POST /admin/settings','legacy-settings-marker','admin'),('POST /admin/maintenance/save','legacy-maintenance-marker','maintenance')]:
            db.add(AuditEvent(at=int(time.time()),actor_id=uid,subject_id=uid,action=action,outcome=303,detail=json.dumps({'category':category,'actor':'Owner','changes':marker})))
        db.commit()
    page=client.get('/admin/activity?filter=user').text
    assert 'legacy-login-marker' in page and 'legacy-logout-marker' in page
    assert 'legacy-settings-marker' not in page and 'legacy-maintenance-marker' not in page
    admin=client.get('/admin/activity?filter=admin').text
    assert 'legacy-settings-marker' in admin and 'legacy-maintenance-marker' in admin
    assert 'legacy-login-marker' not in admin and 'legacy-logout-marker' not in admin
    with SessionLocal() as db:
        row=db.scalar(select(AuditEvent).where(AuditEvent.action=='auth.login').order_by(AuditEvent.id.desc()))
        assert json.loads(row.detail)['category']=='admin'


def test_administrative_account_action_retains_route_context(client):
    setup(client)
    with SessionLocal() as db:uid=db.scalar(select(User.id).where(User.admin.is_(True)))
    record(uid,uid,'account.email.confirmation',303,'admin-confirmation-marker',route='POST /admin/users/2/account')
    record(uid,uid,'account.email.confirmation',303,'personal-confirmation-marker',route='POST /account/email')
    user=client.get('/admin/activity?filter=user').text
    admin=client.get('/admin/activity?filter=admin').text
    assert 'personal-confirmation-marker' in user and 'admin-confirmation-marker' not in user
    assert 'admin-confirmation-marker' in admin and 'personal-confirmation-marker' not in admin
