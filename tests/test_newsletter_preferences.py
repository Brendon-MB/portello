import os
import sqlite3
import subprocess
import sys
from sqlalchemy import select
from app import main
from app.db import SessionLocal
from app.models import User,LibraryPreference,MailJob
from test_portal import setup,post


def test_newsletter_preferences_are_independent_opt_ins_and_never_send(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db,'smtp_host','mail.test')
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));uid=user.id
        other=db.scalar(select(User).where(User.emby_id=='user-1'));otherid=other.id
        pref=db.get(LibraryPreference,uid)
        if not pref:pref=LibraryPreference(user_id=uid);db.add(pref)
        pref.email=True;pref.statistics=False;db.commit()
    page=client.get('/account').text
    assert 'name="newsletter_viewing"' in page and 'name="newsletter_recent"' in page
    with SessionLocal() as db:
        pref=db.get(LibraryPreference,uid)
        assert not pref.newsletter_viewing and not pref.newsletter_recent
    assert post(client,'/account/notifications',{'newsletter_viewing':'on','user_id':otherid},'/account').status_code==303
    with SessionLocal() as db:
        pref=db.get(LibraryPreference,uid)
        assert pref.newsletter_viewing and not pref.newsletter_recent
        assert pref.email and not pref.statistics
        otherpref=db.get(LibraryPreference,otherid)
        assert not otherpref or not (otherpref.newsletter_viewing or otherpref.newsletter_recent)
    assert post(client,'/account/notifications',{'newsletter_recent':'on'},'/account').status_code==303
    with SessionLocal() as db:
        pref=db.get(LibraryPreference,uid)
        assert not pref.newsletter_viewing and pref.newsletter_recent
        assert db.scalar(select(MailJob)) is None
    assert post(client,'/account/notifications',{},'/account').status_code==303
    with SessionLocal() as db:
        pref=db.get(LibraryPreference,uid)
        assert not pref.newsletter_viewing and not pref.newsletter_recent


def test_newsletter_opt_in_requires_confirmed_email_and_csrf(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db,'smtp_host','mail.test');main.set_config(db,'force_email_verification','false')
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));uid=user.id;user.email_verified=False;db.commit()
    assert client.post('/account/notifications',data={'newsletter_viewing':'on'},follow_redirects=False).status_code==403
    assert post(client,'/account/notifications',{'newsletter_viewing':'on'},'/account').status_code==409
    with SessionLocal() as db:
        pref=db.get(LibraryPreference,uid)
        assert not pref or not pref.newsletter_viewing
        assert not db.get(User,uid).email_verified


def test_preference_migration_preserves_existing_choices_and_adds_opt_out_defaults(tmp_path):
    path=tmp_path/'existing.db'
    with sqlite3.connect(path) as db:
        db.executescript("CREATE TABLE alembic_version(version_num VARCHAR(32) NOT NULL PRIMARY KEY); INSERT INTO alembic_version VALUES('0041'); CREATE TABLE users(id INTEGER PRIMARY KEY,email_verified BOOLEAN NOT NULL); INSERT INTO users VALUES(7,1); CREATE TABLE library_preferences(user_id INTEGER PRIMARY KEY,seasons BOOLEAN NOT NULL,email BOOLEAN NOT NULL,statistics BOOLEAN NOT NULL); INSERT INTO library_preferences VALUES(7,1,1,0);")
    env={**os.environ,'DATABASE_URL':'sqlite:///'+str(path)}
    subprocess.run([sys.executable,'-m','alembic','upgrade','head'],env=env,check=True,capture_output=True,text=True)
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT * FROM library_preferences').fetchone()==(7,1,1,0,0,0)
        assert db.execute('SELECT email_verified FROM users').fetchone()==(1,)
        assert db.execute('SELECT version_num FROM alembic_version').fetchone()==('0042',)


def test_combined_request_and_newsletter_preferences_queue_the_committed_version(client,monkeypatch):
    from app import preferences,seerr_permissions,group_access
    setup(client);queued=[]
    monkeypatch.setattr(seerr_permissions,'configured',lambda db:True)
    monkeypatch.setattr(group_access,'seerr_allowed',lambda db,user:True)
    monkeypatch.setattr(preferences,'queue_user',lambda db,user,force=False:queued.append(user.preferences_version))
    with SessionLocal() as db:
        main.set_config(db,'smtp_host','mail.test');main.set_config(db,'seerr_notification_mode','optional')
        user=db.scalar(select(User).where(User.emby_id=='admin-1'));uid=user.id;before=user.preferences_version;db.commit()
    assert post(client,'/account/notifications',{'requests':'on','newsletter_viewing':'on'},'/account').status_code==303
    with SessionLocal() as db:
        user=db.get(User,uid)
        assert user.seerr_notifications and db.get(LibraryPreference,uid).newsletter_viewing
        assert queued==[user.preferences_version] and user.preferences_version==before+1
