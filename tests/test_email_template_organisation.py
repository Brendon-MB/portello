from app.db import SessionLocal
from app import main
from app.models import Config
from test_portal import setup


def test_system_titles_and_newsletter_location_preserve_season_template(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db,'new_season_subject','My saved season subject');db.commit()
    system=client.get('/admin/emails').text
    for title in ('Maintenance and Service Updates','Address Verification','Password Recovery','Email Changed Notification','Password Changed Notification'):
        assert title in system
    assert 'purpose=invite' not in system and 'purpose=new_season' not in system
    news=client.get('/admin/newsletters').text
    assert 'purpose=new_season' in news and 'New Season Notification' in news
    editor=client.get('/admin/mail-editor?purpose=new_season')
    assert editor.status_code==200 and 'My saved season subject' in editor.text
    assert 'value="new_season"' in editor.text and 'value="invite"' not in editor.text
    assert client.get('/admin/mail-editor?purpose=invite').status_code==404
    with SessionLocal() as db:assert db.get(Config,'new_season_subject').value=='My saved season subject'


def test_save_email_sends_confirmation_and_removes_separate_send_button(client):
    import json
    from sqlalchemy import select
    from app.models import User,MailJob,Token
    from app.security import decrypt
    from test_portal import post,smtp
    setup(client);smtp(client)
    with SessionLocal() as db:uid=db.scalar(select(User.id).where(User.emby_id=='user-1'))
    path=f'/admin/users/{uid}/account'
    response=post(client,path,{'action':'email','email':'confirm@example.com'},f'/admin/users/{uid}')
    assert response.status_code==303,response.text
    with SessionLocal() as db:
        user=db.get(User,uid)
        assert user.email is None and not user.email_verified
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()))
        assert json.loads(decrypt(job.payload))['purpose']=='verify'
        token=db.scalar(select(Token).where(Token.user_id==uid,Token.used.is_(False)))
        assert token.email=='confirm@example.com' and token.version==user.version
        count=len(list(db.scalars(select(MailJob))))
    page=client.get(f'/admin/users/{uid}').text
    assert 'value="invite"' not in page and 'Confirmation Pending' in page
    assert post(client,path,{'action':'email','email':'confirm@example.com'},f'/admin/users/{uid}').status_code==409
    with SessionLocal() as db:assert len(list(db.scalars(select(MailJob))))==count


def test_saving_unchanged_confirmed_email_does_not_send_again(client):
    from sqlalchemy import select
    from app.models import User,MailJob,Token
    from test_portal import post,smtp
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email='confirmed@example.com';user.email_verified=True;db.commit()
    assert post(client,f'/admin/users/{uid}/account',{'action':'email','email':'confirmed@example.com'},f'/admin/users/{uid}').status_code==303
    with SessionLocal() as db:
        assert db.get(User,uid).email_verified
        assert db.scalar(select(MailJob)) is None and db.scalar(select(Token)) is None


def test_admin_email_change_retains_verified_address_until_confirmation(client):
    import json
    from sqlalchemy import select
    from app.models import User,MailJob,Token
    from app.security import decrypt
    from test_portal import post,smtp
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email='old@example.com';user.email_verified=True;db.commit()
    assert post(client,f'/admin/users/{uid}/account',{'action':'email','email':'new@example.com'},f'/admin/users/{uid}').status_code==303
    with SessionLocal() as db:
        user=db.get(User,uid)
        assert user.email=='old@example.com' and user.email_verified
        payloads=[json.loads(decrypt(job.payload)) for job in db.scalars(select(MailJob))]
        assert [(p['purpose'],p['recipient']) for p in payloads]==[('email_changed','old@example.com'),('verify','new@example.com')]
        raw=payloads[-1]['token']
    assert post(client,'/forgot',{'email':'new@example.com'},'/forgot').status_code==200
    with SessionLocal() as db:assert db.scalar(select(Token).where(Token.purpose=='reset')) is None
    assert post(client,'/verify-email',{'token':raw},'/verify-email?token='+raw).status_code==200
    with SessionLocal() as db:
        user=db.get(User,uid)
        assert user.email=='new@example.com' and user.email_verified


def test_unverified_profile_email_cannot_request_password_recovery(client):
    from sqlalchemy import select
    from app.models import User,Token
    from test_portal import post,smtp
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.email='unverified@example.com';user.email_verified=False;db.commit()
    assert post(client,'/forgot',{'email':'unverified@example.com'},'/forgot').status_code==200
    with SessionLocal() as db:assert db.scalar(select(Token).where(Token.purpose=='reset')) is None
