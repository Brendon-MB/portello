"""Music newsletter/widget data from Tracearr's public library and history API."""
import re
import time
import unicodedata
from datetime import datetime, timezone
from urllib.parse import quote
from . import tracearr
from .integrations import SyncError, request as api_request
from .emby import EmbyError, _ADMIN
from .connections import media_kind

DEFAULT_EXCLUSIONS = ['Various Artists']


def normalized_artist(value):
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())


def validate_exclusions(value):
    if not isinstance(value, list) or len(value)>30 or any(not isinstance(v,str) or not v.strip() or len(v)>100 or any(ord(c)<32 for c in v) for v in value):
        raise ValueError('Enter up to 30 compilation artist names, each within 100 characters')
    return list(dict.fromkeys(v.strip() for v in value))


def filter_artists(items, enabled=True, names=None):
    excluded={normalized_artist(v) for v in (DEFAULT_EXCLUSIONS if names is None else names)} if enabled else set()
    return [item for item in items if normalized_artist(item['title']) not in excluded]


def server_id(db, client):
    from .mailer import config
    server=config(db,'tracearr_server_id')
    if server:return server
    matching=[r.get('server_id') for r in tracearr.rows(client,'servers') if r.get('server_type')==media_kind(db) and not r.get('historical')]
    if len(matching)!=1 or not matching[0]:raise SyncError('identity_mismatch')
    return matching[0]


def stamp(value):
    if not isinstance(value,str):raise SyncError('api_contract')
    try:result=datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:raise SyncError('api_contract')
    if result.tzinfo is None:raise SyncError('api_contract')
    return result.astimezone(timezone.utc)


def recently_added_library_items(db,user,client,since,media_type,count=10,now=None):
    """Newest active library items, with native checks for personal scope."""
    expected={'album':'MusicAlbum','movie':'Movie','show':'Series'}.get(media_type)
    if not expected:raise ValueError('Unsupported recently added media type')
    from .main import emby
    server=server_id(db,client);now=now or datetime.now(timezone.utc)
    params={'server_id':server,'media_type':media_type,'include_removed':'false','pageSize':100}
    results=[];seen=set();deadline=time.monotonic()+20;identities=set()
    for _ in range(20):
        if time.monotonic()>deadline:raise SyncError('pagination_timeout')
        page=api_request(client,'GET','api/v2/public/recently-added',params=params)
        rows=page.get('data') if isinstance(page,dict) else None
        if not isinstance(rows,list) or any(not isinstance(r,dict) or r.get('server_id')!=server or r.get('server_type')!=media_kind(db) or r.get('media_type')!=media_type or not isinstance(r.get('title'),str) for r in rows):raise SyncError('api_contract')
        past_window=False
        for row in rows:
            added=stamp(row.get('added_at'))
            if added<since:past_window=True;continue
            if added>now or row.get('removed_at'):continue
            ident=str(row.get('rating_key') or '')
            if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',ident):continue
            if ident in identities:continue
            identities.add(ident)
            title=row['title'];artist=''
            if user:
                prefix='/Users/'+quote(user.emby_id,safe='')+'/Items/'
                try:meta=emby.request('GET',prefix+quote(ident,safe=''),token=_ADMIN,timeout=4)
                except EmbyError as exc:
                    # Only explicit forbidden/not-found responses mean inaccessible.
                    from .emby import EmbyUnavailable
                    if isinstance(exc,EmbyUnavailable):raise SyncError('unavailable') from exc
                    continue
                if not isinstance(meta,dict) or str(meta.get('Id'))!=ident or meta.get('Type')!=expected or str(meta.get('Name','')).casefold()!=title.casefold():continue
                artist=meta.get('AlbumArtist') if isinstance(meta.get('AlbumArtist'),str) else ''
            detail=('Album artist: '+artist+' · ' if artist else '')+'Added '+added.date().isoformat()
            results.append({'title':title,'detail':detail,'item_id':ident,'year':row.get('year'),'server_id':server,'added_at':added.isoformat()})
            if len(results)>=count:return results
        meta=page.get('meta');cursor=meta.get('nextCursor') if isinstance(meta,dict) else None
        if not isinstance(meta,dict) or (cursor is not None and not isinstance(cursor,str)):raise SyncError('api_contract')
        if not cursor or past_window:return results
        if not rows or cursor in seen:raise SyncError('pagination')
        seen.add(cursor);params['cursor']=cursor
    raise SyncError('pagination_limit')


def recently_added_albums(db,user,client,since,count=10,now=None):
    return recently_added_library_items(db,user,client,since,'album',count,now)


def artist_history(db,user,client,since):
    """Rank track plays by their active library album-artist parent, not artist_name."""
    server=server_id(db,client)
    params={'since':since.isoformat(),'media_type':'track'}
    rows=tracearr.history(db,user,client,params) if user else tracearr.rows(client,'history',dict(params,server_id=server))
    if any(r.get('server_id')!=server or r.get('media_type')!='track' or (r.get('duration_ms') is not None and type(r['duration_ms']) not in (int,float)) or not isinstance(r.get('user'),dict) for r in rows):raise SyncError('api_contract')
    catalogue=tracearr.rows(client,'recently-added',{'server_id':server,'media_type':'artist','include_removed':'false'})
    artists={}
    for row in catalogue:
        if row.get('server_id')!=server or row.get('server_type')!=media_kind(db) or row.get('media_type')!='artist':raise SyncError('api_contract')
        if row.get('removed_at'):continue
        ident=str(row.get('rating_key') or '')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',ident) or not isinstance(row.get('title'),str):continue
        if ident in artists:raise SyncError('api_contract')
        artists[ident]=row
    counts={};missing=0
    for row in rows:
        artist=artists.get(str(row.get('grandparent_rating_key') or ''))
        if not artist:missing+=1;continue
        key=artist.get('media_id') or artist['rating_key']
        result=counts.setdefault(key,{'title':artist['title'],'item_id':str(artist['rating_key']),'plays':0,'watch_time_ms':0,'users':set()})
        result['plays']+=1;result['watch_time_ms']+=max(0,row.get('duration_ms') or 0)
        uid=(row.get('user') or {}).get('id')
        if uid:result['users'].add(uid)
    items=sorted(counts.values(),key=lambda r:(-r['plays'],-len(r['users']),-r['watch_time_ms'],r['title'].casefold(),r['item_id']))
    for item in items:
        item['detail']=str(item['plays'])+' track plays · Album artist';del item['users']
    return {'items':items,'mapping_missing':missing}
