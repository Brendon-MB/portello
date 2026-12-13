from sqlalchemy import update
from app.db import SessionLocal
from app.models import Session
from test_portal import setup, logout


def test_signed_out_home_redirects_to_login(client):
    setup(client)
    assert client.get('/home').status_code == 200
    logout(client)
    response=client.get('/home',follow_redirects=False)
    assert response.status_code == 303
    assert response.headers['location'] == '/login'
    assert client.get('/home',follow_redirects=True).status_code == 200


def test_expired_session_home_redirects_to_login(client):
    setup(client)
    with SessionLocal() as db:
        db.execute(update(Session).values(expires=1));db.commit()
    response=client.get('/home',follow_redirects=False)
    assert response.status_code == 303
    assert response.headers['location'] == '/login'
