from types import SimpleNamespace
import json,time,re
import pytest
from sqlalchemy import select
from app import main
from app.db import SessionLocal
from app.email_policy import link_state
from app.models import User,MailJob,Token,AuditEvent
from app.security import decrypt
from test_portal import setup,post,smtp


@pytest.mark.parametrize('email,verified,login,expected',[
    (None,False,None,'Send Invitation'),
    (None,False,123,'Send Invitation'),
    ('',False,123,'Send Invitation'),
    ('existing@example.com',False,None,'Send Confirmation'),
    ('existing@example.com',True,None,'Send Confirmation'),
    ('existing@example.com',True,123,'Send Confirmation'),
])
def test_action_depends_only_on_saved_email(email,verified,login,expected):
    user=SimpleNamespace(email=email,email_verified=verified,first_login_at=login)
    state=link_state(user)
    assert state['ready_label']==expected and state['label']==expected
    pending=link_state(user,SimpleNamespace(expires=12345))
    assert pending['label']==('Confirmation Pending' if email else 'Invite Pending')
    assert pending['expires']==12345


def email_form(client, uid):
    response=client.get('/admin/users/'+str(uid))
    assert response.status_code==200,response.text
    forms=re.findall(r'<form\b.*?</form>',response.text,re.S)
    return next(form for form in forms if 'action="/admin/users/'+str(uid)+'/account"' in form and 'name="email"' in form)


@pytest.mark.parametrize('verified',[False,True])
def test_profile_and_sending_use_confirmation_for_saved_email_without_login(client,verified):
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email='existing@example.com';user.email_verified=verified;user.first_login_at=None;db.commit()
    assert 'Send Confirmation' in email_form(client,uid)
    response=post(client,'/admin/user-email',{'id':uid,'email':'replacement@example.com'},'/admin/users')
    assert response.status_code==200
    with SessionLocal() as db:
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()))
        assert json.loads(decrypt(job.payload))['purpose']=='verify'
        assert db.scalar(select(AuditEvent.action).where(AuditEvent.subject_id==uid).order_by(AuditEvent.id.desc()).limit(1))=='account.email.confirmation'
        user=db.get(User,uid)
        assert user.email=='existing@example.com' and user.email_verified==verified
    form=email_form(client,uid)
    assert 'Confirmation Pending' in form and 'disabled' in form
    with SessionLocal() as db:
        for token in db.scalars(select(Token).where(Token.user_id==uid)):token.expires=int(time.time())-1
        db.commit()
    form=email_form(client,uid)
    assert 'Send Confirmation' in form and 'data-pending-expires=' not in form


def test_account_panel_send_uses_invitation_when_no_saved_email_even_after_login(client):
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email=None;user.email_verified=False;user.first_login_at=123;db.commit()
    response=post(client,f'/admin/users/{uid}/account',{'action':'invite','email':'new@example.com'},'/admin/users')
    assert response.status_code==303
    with SessionLocal() as db:
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()))
        assert json.loads(decrypt(job.payload))['purpose']=='invite'
