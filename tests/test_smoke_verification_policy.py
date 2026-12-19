"""CI journeys choose their policy explicitly; normal demos keep the off default."""
from sqlalchemy import select
from app import main
from app.db import SessionLocal
from app.email_requirement import enforced,PATH
from app.models import User,Config
from scripts.smoke import configure_verification_checks
from test_portal import setup,logout,login_user


def test_smoke_enables_its_verification_journey_in_demo_mode(client,monkeypatch):
    monkeypatch.setenv('PORTELLO_DEMO','true')
    setup(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        row=db.get(Config,'force_email_verification')
        if row:db.delete(row)
        user.email=None;user.email_verified=False;db.commit()
        assert not enforced(db,user)
    configure_verification_checks(client)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        assert enforced(db,user)
        assert db.get(Config,'force_email_verification').value=='true'
        assert db.get(Config,'email_link_minutes').value=='30'
    logout(client)
    response=login_user(client,verified=False)
    assert response.headers['location']==PATH
    assert client.get('/home',follow_redirects=False).headers['location']==PATH
