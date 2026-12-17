from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app import main
from app.db import SessionLocal


def request(db, uid=1):
    return SimpleNamespace(state=SimpleNamespace(db=db,admin_native_checked=True,user=SimpleNamespace(id=uid,admin=True,emby_id="admin-example")),client=SimpleNamespace(host='192.168.50.10'))


def test_fifty_distinct_invites_are_allowed(client):
    with SessionLocal() as db:
        req=request(db)
        for n in range(50):
            main.admin_mail_limit(req,f'user{n}@example.com')


def test_same_recipient_stays_limited_across_administrators(client):
    with SessionLocal() as db:
        for n in range(5):
            main.admin_mail_limit(request(db,n+1),'person@example.com')
        with pytest.raises(HTTPException) as error:
            main.admin_mail_limit(request(db,10),'PERSON@example.com')
        assert error.value.status_code==429
        assert int(error.value.headers['Retry-After'])>0


def test_admin_quota_is_separate_from_tests_and_other_admins(client):
    with SessionLocal() as db:
        for n in range(100):
            main.admin_mail_limit(request(db),f'user{n}@example.com')
        with pytest.raises(HTTPException):
            main.admin_mail_limit(request(db),'another@example.com')
        main.admin_mail_limit(request(db,2),'different@example.com')
        for _ in range(30):main.admin_mail_limit(request(db))
        with pytest.raises(HTTPException):main.admin_mail_limit(request(db))
        main.admin_mail_limit(request(db,2))
