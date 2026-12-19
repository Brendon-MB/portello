"""Authenticated, user-scoped media covers; upstream credentials stay on the server."""
import re
from urllib.parse import quote
import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response
from .avatars import clean
from .connections import emby_connection, media_kind
from .emby import EmbyError, _ADMIN
from .icons import MAX_BYTES

router = APIRouter()


@router.get('/widgets/series-cover')
def series_cover(request: Request, title: str, item_id: str = ''):
    return scoped_cover(request,title,item_id,'Series')


@router.get('/widgets/artist-cover')
def artist_cover(request: Request, title: str, item_id: str = ''):
    return scoped_cover(request,title,item_id,'MusicArtist')


def scoped_cover(request,title,item_id,expected):
    from .main import require_user, emby
    user = require_user(request)
    unavailable='Artist image unavailable' if expected=='MusicArtist' else 'Series cover unavailable'
    if expected=='MusicArtist':
        from .widgets import preference
        if not preference(request.state.db,user).statistics:raise HTTPException(404,'Artist image unavailable')
    if not user.emby_id or not title.strip() or len(title) > 500:
        raise HTTPException(404, unavailable)
    if item_id and not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', item_id):
        raise HTTPException(404, unavailable)
    user_path = '/Users/' + quote(user.emby_id, safe='') + '/Items'
    try:
        if item_id:
            series = emby.request('GET', user_path + '/' + quote(item_id, safe=''), token=_ADMIN)
            matches = [series] if isinstance(series, dict) and str(series.get('Id')) == item_id else []
        else:
            page = emby.request('GET', user_path, token=_ADMIN, params={
                'SearchTerm': title, 'IncludeItemTypes': expected,
                'Recursive': 'true', 'Limit': 100,
            })
            matches = page.get('Items', []) if isinstance(page, dict) else []
        if not isinstance(matches, list):
            raise HTTPException(404, unavailable)
        matches = [item for item in matches if isinstance(item, dict)
                   and item.get('Type') == expected
                   and str(item.get('Name', '')).casefold() == title.casefold()
                   and re.fullmatch(r'[A-Za-z0-9_-]{1,128}', str(item.get('Id', '')))]
        if len(matches) != 1:
            raise HTTPException(404, unavailable)
        content, mime = fetch_primary(request.state.db, str(matches[0]['Id']),height=144 if expected=='MusicArtist' else 216)
        return Response(content, media_type=mime, headers={'Cache-Control': 'private, no-store'})
    except (EmbyError, httpx.HTTPError, ValueError):
        raise HTTPException(404, unavailable)


def fetch_primary(db, item_id, *, width=144, height=216, max_bytes=MAX_BYTES):
    base, key = emby_connection()
    if not base or not key:
        raise ValueError('Cover unavailable')
    headers = {'X-Emby-Token': key}
    if media_kind(db) == 'jellyfin':
        headers = {'Authorization': 'MediaBrowser Client="Portello", Device="Portal", '
                   'DeviceId="portello-portal", Version="1.0", Token="' + key + '"'}
    path = '/Items/' + quote(item_id, safe='') + '/Images/Primary'
    with httpx.Client(timeout=4, trust_env=False, follow_redirects=False) as client:
        with client.stream('GET', base.rstrip('/') + path, headers=headers,
                           params={'maxWidth': width, 'maxHeight': height, 'format': 'png'}) as response:
            response.raise_for_status()
            raw = bytearray()
            for chunk in response.iter_bytes():
                raw.extend(chunk)
                if len(raw) > max_bytes:
                    raise ValueError('Image too large')
    return clean(bytes(raw))
