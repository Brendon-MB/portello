import httpx
import pytest
from sqlalchemy import select
from app import main
from app.db import SessionLocal
from app.emby import EmbyClient, EmbyError, EmbyUnavailable
from app.models import User
from app.security import verify
from test_portal import setup, post, logout, login_user


def unavailable(*args, **kwargs):
    raise EmbyUnavailable("offline")


def test_offline_login_uses_last_verified_password(client, fake, monkeypatch):
    setup(client)
    logout(client)
    assert login_user(client).status_code == 303
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == "demo"))
        assert user.password_hash != fake.password_value
        assert verify(user.password_hash, fake.password_value)
        user.email_verified = True
        user.email = "demo@example.com"
        db.commit()
    logout(client)
    monkeypatch.setattr(fake, "authenticate", unavailable)
    monkeypatch.setattr(fake, "user", unavailable)
    assert post(client, "/login", {"name": "demo", "password": "wrong"}).status_code == 401
    assert post(client, "/login", {"name": "demo@example.com", "password": fake.password_value,
                                    "remember": "1"}).status_code == 303
    assert client.get("/home").status_code == 200
    assert client.get("/account").status_code == 200


def test_explicit_rejection_never_uses_cached_credentials(client, fake, monkeypatch):
    setup(client)
    logout(client)
    assert login_user(client).status_code == 303
    logout(client)

    def reject(*args):
        raise EmbyError("credentials rejected")
    monkeypatch.setattr(fake, "authenticate", reject)
    assert login_user(client).status_code == 401


@pytest.mark.parametrize("flag", ["portal_disabled", "emby_missing", "active"])
def test_locally_revoked_users_cannot_login_offline(client, fake, monkeypatch, flag):
    setup(client)
    logout(client)
    assert login_user(client).status_code == 303
    logout(client)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == "demo"))
        setattr(user, flag, flag != "active")
        db.commit()
    monkeypatch.setattr(fake, "authenticate", unavailable)
    assert login_user(client).status_code == 401


def test_new_user_without_verified_hash_cannot_login_offline(client, fake, monkeypatch):
    setup(client)
    logout(client)
    monkeypatch.setattr(fake, "authenticate", unavailable)
    assert login_user(client).status_code == 401


def test_admin_session_keeps_portal_settings_available(client, fake, monkeypatch):
    setup(client)
    monkeypatch.setattr(fake, "user", unavailable)
    assert client.get("/admin").status_code == 200
    assert post(client, "/admin/settings", {"app_name": "Portello", "public_url": "http://testserver"}, "/admin").status_code == 303
    monkeypatch.setattr(fake, "users", unavailable)
    assert post(client, "/admin/sync", {}, "/admin").status_code == 502


@pytest.mark.parametrize("failure,unavailable_error", [
    (httpx.ConnectError("offline"), True),
    (httpx.ReadTimeout("timeout"), True),
    (503, True), (401, False), (403, False), (404, False),
])
def test_only_transport_and_server_failures_allow_offline_auth(monkeypatch, failure, unavailable_error):
    def request(*args, **kwargs):
        if isinstance(failure, Exception):
            raise failure
        return httpx.Response(failure, request=httpx.Request("GET", "http://media.test"))
    monkeypatch.setattr(httpx.Client, "request", request)
    with pytest.raises(EmbyError) as caught:
        EmbyClient("http://media.test", "key").user("id")
    assert isinstance(caught.value, EmbyUnavailable) == unavailable_error


def test_other_service_proxy_keeps_local_grants_during_outage(client, fake, monkeypatch):
    import json
    from types import SimpleNamespace
    from app.tools_proxy import authorize
    setup(client)
    monkeypatch.setattr(fake, "user", unavailable)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == "Owner"))
        user.tool_access = json.dumps(["radarr"])
        main.set_config(db, "radarr_enabled", "true")
        db.commit()
        request = SimpleNamespace(cookies={"portello_session": client.cookies.get("portello_session")})
        assert authorize(db, request, "radarr").user_id == user.id
        assert authorize(db, request, "sonarr") is None


def test_outage_notice_uses_cached_status_and_recovers(client, fake, monkeypatch):
    import time
    from app.models import ConnectionCheck
    setup(client)
    monkeypatch.setattr(fake, "user", unavailable)
    with SessionLocal() as db:
        db.merge(ConnectionCheck(service="emby", state="error", detail="Server unreachable",
                                 checked_at=int(time.time())))
        db.commit()
    page = client.get("/home")
    assert page.status_code == 200
    assert 'data-application-warning="access:emby" >' in page.text
    assert "is currently unavailable" in page.text
    assert client.get("/api/application-status").json()["access:emby"] == "offline"
    with SessionLocal() as db:
        row = db.get(ConnectionCheck, "emby")
        row.state = "connected"
        db.commit()
    assert client.get("/api/application-status").json()["access:emby"] == "online"


def test_invalidation_removes_offline_password(client):
    setup(client)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == "Owner"))
        assert user.password_hash
        main.invalidate(db, user, clear_password=True)
        db.refresh(user)
        assert user.password_hash is None


def test_reconnection_sync_revokes_disabled_account(client, fake):
    setup(client)
    logout(client)
    assert login_user(client).status_code == 303
    fake.disabled = True
    with SessionLocal() as db:
        main.sync_users(db)
        user = db.scalar(select(User).where(User.name == "demo"))
        assert not user.active
        assert user.password_hash is None
    assert client.get("/account").status_code == 401


def test_successful_online_login_refreshes_cached_password(client, fake):
    setup(client)
    logout(client)
    assert login_user(client).status_code == 303
    logout(client)
    old_password = fake.password_value
    fake.password_value = "ChangedPassword123!"
    assert post(client, "/login", {"name": "demo", "password": old_password}).status_code == 401
    assert post(client, "/login", {"name": "demo", "password": fake.password_value}).status_code == 303
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == "demo"))
        assert verify(user.password_hash, fake.password_value)
        assert not verify(user.password_hash, old_password)
