import json
from sqlalchemy import select,update
from app import main
from app.db import SessionLocal
from app.email_requirement import PATH,required
from app.models import User,Token,MailJob,Config
from app.security import decrypt,digest
from test_portal import setup,post,logout,login_user,smtp


def demo():
    with SessionLocal() as db:return db.scalar(select(User).where(User.emby_id=='user-1'))


def start(client,mail=True):
    setup(client)
    if mail:assert smtp(client).status_code==303
    logout(client)
    response=login_user(client,verified=False)
    assert response.status_code==303 and response.headers['location']==PATH
    return demo().id


def send_link(client,email='first@example.com'):
    response=post(client,'/account/email',{'email':email,'current':'DemoPassword123!'},PATH)
    assert response.status_code==303,response.text
    with SessionLocal() as db:
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()))
        return json.loads(decrypt(job.payload))['token']


def test_first_login_cannot_bypass_email_requirement_and_confirmation_unlocks(client):
    uid=start(client)
    for path in ['/home','/account','/access/emby','/services/emby/open']:
        response=client.get(path,follow_redirects=False)
        assert response.status_code==303 and response.headers['location']==PATH
    assert client.get('/admin/users').status_code==403
    assert post(client,'/account/preferences',{'enabled':'on'},PATH).status_code==403
    assert 'verify your email address' in client.get(PATH).text.lower()
    raw=send_link(client)
    assert 'first@example.com' in client.get(PATH).text
    assert demo().email is None and not demo().email_verified
    assert client.get('/verify-email?token='+raw).status_code==200
    assert not demo().email_verified  # Opening the link is not confirmation.
    assert post(client,'/verify-email',{'token':raw},'/verify-email?token='+raw).status_code==200
    user=demo();assert user.email=='first@example.com' and user.email_verified
    assert client.get('/home').status_code==200
    assert client.get(PATH,follow_redirects=False).headers['location']=='/home'
    logout(client)
    assert login_user(client,verified=False).headers['location']=='/home'


def test_resend_invalidates_old_link_and_expired_link_keeps_gate(client):
    start(client)
    first=send_link(client);second=send_link(client,'corrected@example.com')
    assert client.get('/verify-email?token='+first).status_code==400
    with SessionLocal() as db:
        db.execute(update(Token).where(Token.digest==digest(second)).values(expires=main.now()-1));db.commit()
    assert client.get('/verify-email?token='+second).status_code==400
    assert client.get('/home',follow_redirects=False).headers['location']==PATH
    assert not demo().email_verified


def test_legacy_valid_or_invalid_addresses_without_proof_remain_restricted(client):
    uid=start(client)
    for email in ['legacy@example.com','invalid-address']:
        with SessionLocal() as db:
            user=db.get(User,uid);user.email=email;user.email_verified=False;db.commit()
        assert client.get('/home',follow_redirects=False).headers['location']==PATH
    # Even a stale verified flag cannot make an invalid address valid.
    with SessionLocal() as db:user=db.get(User,uid);user.email_verified=True;db.commit()
    assert required(demo())
    assert client.get('/home',follow_redirects=False).headers['location']==PATH


def test_admin_can_fix_smtp_but_cannot_bypass_gate(client):
    setup(client)
    with SessionLocal() as db:
        owner=db.scalar(select(User).where(User.admin.is_(True)));owner.email_verified=False;db.commit()
    assert client.get('/home',follow_redirects=False).headers['location']==PATH
    assert client.get('/admin/emails?tab=smtp').status_code==200
    assert post(client,'/admin/smtp',{'smtp_host':'mailpit','smtp_port':'1025','smtp_mode':'plain','smtp_from':'portal@example.com'},'/admin/emails?tab=smtp').status_code==303
    assert client.get('/admin/users',follow_redirects=False).headers['location']==PATH
    assert logout(client).status_code==303


def test_missing_smtp_or_failed_queue_never_grants_access(client,monkeypatch):
    start(client,mail=False)
    assert 'Email delivery is not configured' in client.get(PATH).text
    response=post(client,'/account/email',{'email':'first@example.com','current':'DemoPassword123!'},PATH)
    assert response.status_code==503 and not demo().email_verified
    with SessionLocal() as db:main.set_config(db,'smtp_host','mailpit');db.commit()
    def fail(*args,**kwargs):raise RuntimeError('queue failure')
    monkeypatch.setattr(main,'enqueue_mail',fail)
    assert post(client,'/account/email',{'email':'first@example.com','current':'DemoPassword123!'},PATH).status_code==503
    assert 'confirmation link has been queued' not in client.get(PATH).text
    assert client.get('/home',follow_redirects=False).headers['location']==PATH


def test_wrong_password_invalid_duplicate_email_and_cooldown(client):
    start(client)
    assert post(client,'/account/email',{'email':'bad','current':'DemoPassword123!'},PATH).status_code==400
    assert post(client,'/account/email',{'email':'first@example.com','current':'wrong'},PATH).status_code==502
    assert post(client,'/account/email',{'email':'owner@example.com','current':'DemoPassword123!'},PATH).status_code==409
    send_link(client);send_link(client)
    assert post(client,'/account/email',{'email':'first@example.com','current':'DemoPassword123!'},PATH).status_code==429
    assert not demo().email_verified


def test_proxy_authorization_rejects_unverified_accounts(client):
    from app.tools_proxy import authorize
    from types import SimpleNamespace
    uid=start(client)
    with SessionLocal() as db:
        user=db.get(User,uid);user.tool_access='["sonarr"]';main.set_config(db,'sonarr_enabled','true');db.commit()
        req=SimpleNamespace(cookies=client.cookies)
        assert authorize(db,req,'sonarr') is None
        main.set_config(db,'force_email_verification','false');db.commit()
        assert authorize(db,req,'sonarr').user_id==uid


def test_admin_changed_email_requires_fresh_confirmation(client):
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email='old@example.com';user.email_verified=True;db.commit()
    response=post(client,f'/admin/users/{uid}/account',{'action':'email','email':'new@example.com'},'/admin/users/'+str(uid))
    assert response.status_code==303
    assert demo().email=='old@example.com' and demo().email_verified
    with SessionLocal() as db:
        token=db.scalar(select(Token).where(Token.user_id==uid,Token.purpose=='verify',Token.used.is_(False)))
        assert token.email=='new@example.com'
    logout(client)
    assert login_user(client,verified=False).headers['location']!=PATH


def test_issued_seerr_ticket_cannot_bypass_missing_verification(client,monkeypatch,fake):
    import re
    from test_permissions_bridge import configure_bridge
    setup(client);configure_bridge(monkeypatch);monkeypatch.setattr('app.emby.emby',fake)
    logout(client);login_user(client,verified=False)
    page=client.get('/services/seerr/open')
    ticket=re.search(r'name="ticket" value="([^"]+)"',page.text)[1]
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));user.email_verified=False;db.commit()
    response=client.post('/portello-login',data={'ticket':ticket},headers={'origin':'http://testserver','host':'requests.test'},follow_redirects=False)
    assert response.status_code==403
    assert 'connect.sid' not in response.headers.get('set-cookie','')


def test_general_email_settings_panel_and_policy_toggle_affect_existing_sessions(client):
    setup(client)
    page=client.get('/admin/emails?tab=templates').text
    assert page.lower().index('general email settings')<page.lower().index('<h2>email templates</h2>')
    assert 'name="force_email_verification" checked' in page
    assert post(client,'/admin/email-settings',{},'/admin/emails').status_code==303
    assert 'name="force_email_verification" checked' not in client.get('/admin/emails').text
    logout(client);assert login_user(client,verified=False).headers['location']=='/home'
    assert client.get('/home').status_code==200
    assert not demo().email_verified
    assert post(client,'/admin/email-settings',{'force_email_verification':'on'},'/account').status_code==403
    # Policy changes take effect on the next request, including existing sessions.
    with SessionLocal() as db:main.set_config(db,'force_email_verification','true');db.commit()
    assert client.get('/home',follow_redirects=False).headers['location']==PATH


def test_unverified_admin_can_turn_enforcement_off_and_back_on(client):
    setup(client)
    with SessionLocal() as db:
        owner=db.scalar(select(User).where(User.admin.is_(True)));owner.email_verified=False;db.commit()
    assert client.get('/home',follow_redirects=False).headers['location']==PATH
    assert post(client,'/admin/email-settings',{},'/admin/emails').status_code==303
    assert client.get('/home').status_code==200
    assert post(client,'/admin/email-settings',{'force_email_verification':'on'},'/admin/emails').status_code==303
    assert client.get('/home',follow_redirects=False).headers['location']==PATH
    from test_audit_details import latest
    assert 'Force email verification: On' in latest('settings.email')[1]['changes']


def test_unverified_legacy_addresses_do_not_allow_password_recovery(client):
    start(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));user.email='legacy@example.com';user.email_verified=False;db.commit()
    assert post(client,'/forgot',{'email':'legacy@example.com'},'/forgot').status_code==200
    with SessionLocal() as db:
        assert db.scalar(select(Token).where(Token.purpose=='reset')) is None
    assert client.get('/home',follow_redirects=False).headers['location']==PATH
