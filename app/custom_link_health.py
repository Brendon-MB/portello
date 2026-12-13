"""Cached HTTP availability for administrator-authored application links."""
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit, urlunsplit
import httpx
from sqlalchemy import select
from .models import MenuItem, PortalCache, AccessService
from .security import digest, url_ok


def target_url(db, item):
    service = db.get(AccessService, item.access_service) if item.access_service else None
    return service.browser_url if service and service.browser_url else item.url


def cache_key(item, url=None):
    return digest('custom-link-health:' + str(item.id) + ':' + (item.url if url is None else url))


def resolve(db, key):
    if re.fullmatch(r'menu:[0-9]+', key):
        return db.get(MenuItem, int(key.split(':')[1]))
    if key.startswith('access:'):
        return db.scalar(select(MenuItem).where(MenuItem.access_service == key.split(':', 1)[1]))
    return None


def public_status(db, key):
    item = resolve(db, key)
    if not item or not item.monitor_status:
        return None
    url = target_url(db, item)
    if not url:
        return None
    row = db.get(PortalCache, cache_key(item, url))
    if not row or time.time() - row.checked_at > 150:
        return 'unknown'
    try:
        state = json.loads(row.data)['state']
    except (ValueError, KeyError, TypeError):
        return 'unknown'
    return state if state in ('online', 'offline') else 'unknown'


def probe(url):
    try:
        url_ok(url)
        parsed = urlsplit(url)
        target = urlunsplit(parsed._replace(fragment=''))
        with httpx.Client(timeout=5, trust_env=False, follow_redirects=False) as client:
            with client.stream('GET', target) as response:
                # A sign-in redirect or authentication challenge proves the interface is reachable.
                return 'online' if 200 <= response.status_code < 400 or response.status_code in (401, 403) else 'offline'
    except (httpx.HTTPError, httpx.InvalidURL, ValueError):
        return 'offline'


def refresh(db, *, force=False):
    current = int(time.time())
    pending = []
    for item in db.scalars(select(MenuItem).where(MenuItem.monitor_status.is_(True))):
        url = target_url(db, item)
        if not url:
            continue
        key = cache_key(item, url)
        row = db.get(PortalCache, key)
        if not force and row and current - row.checked_at < 60:
            continue
        pending.append((key, url))
    if not pending:
        return
    with ThreadPoolExecutor(max_workers=3) as pool:
        states = list(pool.map(probe, [url for key, url in pending]))
    for (key, url), state in zip(pending, states):
        db.merge(PortalCache(key=key, data=json.dumps({'state': state}), checked_at=int(time.time())))
    db.commit()
