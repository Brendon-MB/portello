import json,time
from sqlalchemy import select
from app import main
from app.db import SessionLocal
from app.models import User,Token,MailJob,Config
from app.security import decrypt,digest
from app.email_requirement import enforced
from app.email_layout import document
from test_portal import setup,post,smtp


def test_outlook_layout_centres_logo_and_renders_button_as_table():
    html=document('<img src="/static/portello-logo.png" width="200" style="margin-left:auto;margin-right:auto"><a href="https://example.com" style="background-color:#167cdb;display:table;margin-left:auto;margin-right:auto;padding:10px 18px;color:white">Confirm</a>')
    assert html.count('role="presentation"')>=5
    assert '<td align="center"><img' in html and 'bgcolor="#167cdb"' in html
    assert 'href="https://example.com"' in html and '>Confirm</a>' in html


def test_demo_default_off_preserves_explicit_policy(client,monkeypatch):
    setup(client)
    monkeypatch.setenv('PORTELLO_DEMO','true')
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        user.email=None;user.email_verified=False
        row=db.get(Config,'force_email_verification')
        if row:db.delete(row)
        db.commit();assert not enforced(db,user)
        main.set_config(db,'force_email_verification','true');db.commit();assert enforced(db,user)
    monkeypatch.delenv('PORTELLO_DEMO')


def test_link_expiry_snapshot_matches_template_and_queue_after_policy_change(client,monkeypatch):
    setup(client);smtp(client)
    assert post(client,'/admin/email-settings',{'force_email_verification':'on','email_link_minutes':'45'},'/admin/emails').status_code==303
    assert 'data-link-minutes="45"' in client.get('/admin/mail-editor').text
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        raw=main.issue_token(db,user,'verify','person@example.com');token=db.get(Token,digest(raw))
        assert token.minutes==45 and 2690<=token.expires-int(time.time())<=2700
        main.enqueue_mail(db,'verify',raw,'person@example.com')
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()));assert job.expires==token.expires
        main.set_config(db,'email_link_minutes','10');db.commit()
        sent=[];monkeypatch.setattr(main,'send',lambda *args:sent.append(args[-1]))
        main.mail_token(db,user,'verify',raw,'person@example.com')
        assert sent[0]['minutes']=='45'
    assert post(client,'/admin/email-settings',{'email_link_minutes':'0'},'/admin/emails').status_code==400


def test_invite_and_confirmation_pending_use_saved_email_presence(client):
    setup(client);smtp(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'));uid=user.id
        user.first_login_at=None;db.commit()
    response=post(client,'/admin/user-email',{'id':uid,'email':'new@example.com'},'/admin/users')
    assert response.status_code==200
    with SessionLocal() as db:
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()));assert json.loads(decrypt(job.payload))['purpose']=='verify'
    from test_email_action_presence import email_form
    page=email_form(client,uid)
    assert 'Confirmation Pending' in page and 'value="invite"' not in page
    assert post(client,'/admin/user-email',{'id':uid,'email':'new@example.com'},'/admin/users').status_code==409
    with SessionLocal() as db:
        for token in db.scalars(select(Token).where(Token.user_id==uid)):token.expires=int(time.time())-1
        db.get(User,uid).email='existing@example.com';db.get(User,uid).email_verified=False;db.commit()
    assert 'value="invite"' not in email_form(client,uid)
    assert post(client,'/admin/user-email',{'id':uid,'email':'new@example.com'},'/admin/users').status_code==200
    with SessionLocal() as db:
        job=db.scalar(select(MailJob).order_by(MailJob.id.desc()));assert json.loads(decrypt(job.payload))['purpose']=='verify'
    assert 'Confirmation Pending' in email_form(client,uid)


def test_old_saved_variables_are_editable_but_not_valid_for_new_templates(client):
    from app.rich_mail import validate
    import pytest
    setup(client)
    with SessionLocal() as db:main.set_config(db,'maintenance_html','<p>${title}</p>');db.commit()
    assert client.get('/admin/mail-editor?purpose=maintenance').status_code==200
    assert '${title}' in client.get('/admin/mail-editor?purpose=maintenance').text
    with pytest.raises(ValueError):validate('${title}',subject=True)
    with pytest.raises(ValueError):validate('${details}',subject=True)
    assert '{maintenance_reason}' in validate('{maintenance_reason}',subject=True)
