import json
import time
from types import SimpleNamespace
import httpx
import pytest
from app import main, custom_link_health, application_status
from app.custom_link_health import refresh as refresh_links
from app.db import SessionLocal
from app.models import MenuItem, PortalCache
from test_portal import setup, logout, login_user
from test_application_behavior import row, write, state


@pytest.mark.parametrize('status,expected', [(200,'online'),(204,'online'),(302,'online'),
                                            (401,'online'),(403,'online'),(404,'offline'),(500,'offline'),(503,'offline')])
def test_http_status_is_checked_without_following_redirects(monkeypatch, status, expected):
    original = httpx.Client
    visited = []

    def handler(request):
        visited.append(str(request.url))
        assert 'authorization' not in request.headers
        return httpx.Response(status, headers={'location':'http://other.test/signin'})
    monkeypatch.setattr(httpx, 'Client', lambda **kwargs: original(transport=httpx.MockTransport(handler), **kwargs))
    assert custom_link_health.probe('http://192.168.50.104:8409/ui/#/dashboard') == expected
    assert visited == ['http://192.168.50.104:8409/ui/']


def test_connection_failure_is_offline(monkeypatch):
    original = httpx.Client
    def handler(request):
        raise httpx.ConnectError('unreachable')
    monkeypatch.setattr(httpx, 'Client', lambda **kwargs: original(transport=httpx.MockTransport(handler), **kwargs))
    assert custom_link_health.probe('http://local.test') == 'offline'


def test_cache_refresh_interval_url_changes_and_stale_status(client, monkeypatch):
    setup(client)
    observed = []
    monkeypatch.setattr(custom_link_health, 'probe', lambda url: observed.append(url) or 'online')
    with SessionLocal() as db:
        item = MenuItem(monitor_status=True,label='Prowlarr',url='http://192.168.50.104:9696',position=1,menu_key='admin')
        db.add(item)
        db.commit()
        key = 'menu:' + str(item.id)
        assert custom_link_health.public_status(db, key) == 'unknown'
        refresh_links(db)
        assert custom_link_health.public_status(db, key) == 'online'
        refresh_links(db)
        assert observed == ['http://192.168.50.104:9696']
        item.url = 'http://192.168.50.105:9696'
        db.commit()
        assert custom_link_health.public_status(db, key) == 'unknown'
        refresh_links(db)
        assert observed[-1] == item.url
        cached = db.get(PortalCache, custom_link_health.cache_key(item))
        cached.checked_at = int(time.time()) - 151
        db.commit()
        assert custom_link_health.public_status(db, key) == 'unknown'


def test_custom_status_is_shown_on_admin_cards_and_excluded_from_member_api(client, monkeypatch):
    setup(client)
    with SessionLocal() as db:
        item = MenuItem(monitor_status=True,label='Ersatz TV',url='http://192.168.50.104:8409',position=1,menu_key='admin')
        db.add(item)
        db.commit()
        key = 'menu:' + str(item.id)
        db.add(PortalCache(key=custom_link_health.cache_key(item),data=json.dumps({'state':'online'}),checked_at=int(time.time())))
        db.commit()
    layout, revision = state()
    block = row('local-admin-link',key,'direct',url='http://192.168.50.104:8409')
    block.update(visibility='admins',show_status=True,warn_on_problem=True)
    layout['blocks'] = [block]
    assert write(client,layout,revision).status_code == 200
    assert client.get('/api/application-status').json()[key] == 'online'
    html = client.get('/home').text
    assert 'data-application-health="' + key + '" data-state="online"' in html
    assert 'data-application-warning="' + key + '"' in html
    logout(client)
    assert login_user(client).status_code == 303
    assert key not in client.get('/api/application-status').json()
    assert 'http://192.168.50.104:8409' not in client.get('/home').text


def test_custom_guide_identity_resolves_to_the_same_link_status(client):
    setup(client)
    from app.models import AccessService
    with SessionLocal() as db:
        db.add(AccessService(key='service-wizarr',name='Wizarr',browser_url='http://wizarr.test'))
        item = MenuItem(monitor_status=True,label='Wizarr',url='http://wizarr.test',access_service='service-wizarr',position=1)
        db.add(item)
        db.commit()
        db.add(PortalCache(key=custom_link_health.cache_key(item),data='{"state":"offline"}',checked_at=int(time.time())))
        db.commit()
        assert application_status.card_status(db,SimpleNamespace(admin=True),'access:service-wizarr') == 'offline'
        assert application_status.card_status(db,SimpleNamespace(admin=False),'access:service-wizarr') is None


def test_guide_link_checks_its_current_published_browser_address(client, monkeypatch):
    setup(client)
    from app.models import AccessService
    visited = []
    monkeypatch.setattr(custom_link_health, 'probe', lambda url: visited.append(url) or 'online')
    with SessionLocal() as db:
        service = AccessService(key='service-local',name='Local app',browser_url='http://new-local.test')
        db.add(service)
        item = MenuItem(monitor_status=True,label='Local app',url='http://old-local.test',access_service=service.key,position=1)
        db.add(item)
        db.commit()
        refresh_links(db)
        assert visited == ['http://new-local.test']
        assert custom_link_health.public_status(db, 'access:service-local') == 'online'
        service.browser_url = 'http://changed-local.test'
        db.commit()
        assert custom_link_health.public_status(db, 'access:service-local') == 'unknown'


@pytest.mark.parametrize('url', ['file:///private/file', 'http://user:secret@local.test', 'http://[invalid', 'http://local.test:badport'])
def test_invalid_or_credentialed_addresses_do_not_trigger_requests(monkeypatch, url):
    monkeypatch.setattr(httpx, 'Client', lambda **kwargs: pytest.fail('Invalid URL must not be requested'))
    assert custom_link_health.probe(url) == 'offline'


def test_monitoring_is_opt_in_and_can_be_disabled_in_custom_link_settings(client, monkeypatch):
    from test_portal import post
    from sqlalchemy import select
    setup(client)
    data = dict(label='Sonarr local', url='http://192.168.50.100:8989', position='10', menu_key='admin')
    assert post(client, '/admin/menu', data, '/admin/integrations').status_code == 303
    observed = []
    monkeypatch.setattr(custom_link_health, 'probe', lambda url: observed.append(url) or 'online')
    with SessionLocal() as db:
        item = db.scalar(select(MenuItem).where(MenuItem.label == data['label']))
        ident = item.id
        key = 'menu:' + str(ident)
        assert item.monitor_status is False
        refresh_links(db)
        assert observed == []
        assert custom_link_health.public_status(db, key) is None
    data.update(id=str(ident), monitor_status='on')
    assert post(client, '/admin/menu', data, '/admin/integrations').status_code == 303
    with SessionLocal() as db:
        assert db.get(MenuItem, ident).monitor_status is True
        refresh_links(db)
        assert observed == [data['url']]
        assert custom_link_health.public_status(db, key) == 'online'
    assert 'name="monitor_status" checked' in client.get('/admin/integrations/custom').text
    data.pop('monitor_status')
    assert post(client, '/admin/menu', data, '/admin/integrations').status_code == 303
    with SessionLocal() as db:
        refresh_links(db, force=True)
        assert observed == [data['url']]
        assert custom_link_health.public_status(db, key) is None
    assert key not in client.get('/api/application-status').json()
