"""Private newsletter artwork snapshots, using the activity widget's native covers.

No media-server URLs or credentials are placed in HTML. Previews embed bounded
raster images; the MIME helper converts these to CID attachments for email.
"""
import base64
import hashlib
import re
import httpx
from pathlib import Path
from urllib.parse import quote
from .emby import EmbyError, EmbyUnavailable, _ADMIN
from .integrations import SyncError, request as api_request
from .widget_artwork import fetch_primary

ID = re.compile(r'[A-Za-z0-9_-]{1,128}')
MAX_IMAGE_BYTES = 256 * 1024
MAX_TOTAL_BYTES = 4 * 1024 * 1024
SAMPLES = Path(__file__).parent / 'static' / 'newsletter-samples'


def data_url(content, mime):
    return 'data:' + mime + ';base64,' + base64.b64encode(content).decode('ascii')


def sample_cover(kind, index):
    return data_url((SAMPLES / (kind + '-' + str(index % 3) + '.png')).read_bytes(), 'image/png')


class Artwork:
    def __init__(self, db):
        self.db = db
        self.cache = {}
        self.used = 0
        self.failure = None

    def cover(self, item, kind, user=None):
        """Return a private snapshot, or an explicit empty cover if unavailable."""
        key = (kind, item.get('media_id'), item.get('item_id'), item['title'],
               item.get('server_id'), user.id if user else None)
        if key in self.cache:
            return self.cache[key]
        value = ''
        try:
            native = self.resolve(item, kind, user)
            if native:
                content, mime = fetch_primary(self.db, native, width=120,
                                              height=120 if kind in ('albums','artists') else 180,
                                              max_bytes=MAX_IMAGE_BYTES)
                if self.used + len(content) <= MAX_TOTAL_BYTES:
                    self.used += len(content)
                    value = data_url(content, mime)
        except EmbyUnavailable:
            self.failure='media_unavailable'
        except SyncError as exc:
            if exc.code in ('unavailable','authentication'):self.failure='tracearr_unavailable'
        except (httpx.TimeoutException,httpx.NetworkError):
            self.failure='media_unavailable'
        except (EmbyError,ValueError,TypeError,KeyError,httpx.HTTPError):
            pass
        self.cache[key] = value
        return value


    def populate(self, blocks, user=None, force_personal=False):
        """Fetch independent covers concurrently, without sharing ORM sessions.

        Keep rankings when a cover fails. Stop queued calls after repeated failures from a
        provider, while allowing the other provider's independent work to finish.
        """
        from concurrent.futures import ThreadPoolExecutor
        from threading import Lock
        from .db import SessionLocal
        from .models import User
        guard=Lock();failures={'media':0,'tracearr':0};jobs={}
        for block in blocks:
            for item in block.get('items',[]):
                personal=user if force_personal or block.get('scope')=='user' else None
                key=(block['kind'],item.get('media_id'),item.get('item_id'),item['title'],item.get('year'),item.get('server_id'),personal.id if personal else None)
                if key not in jobs:jobs[key]=(dict(item),block['kind'],personal.id if personal else None)
        def load(job):
            item,kind,uid=job
            with guard:
                if failures['media']>=4 or (item.get('media_id') and failures['tracearr']>=4):return '',0
            with SessionLocal() as db:
                personal=db.get(User,uid) if uid is not None else None
                if uid is not None and (not personal or not personal.active or personal.emby_missing or not personal.emby_id):return '',0
                worker=Artwork(db);cover=worker.cover(item,kind,personal)
                with guard:
                    if worker.failure=='media_unavailable':failures['media']+=1
                    elif worker.failure=='tracearr_unavailable':failures['tracearr']+=1
                    else:
                        failures['media']=0
                        if item.get('media_id'):failures['tracearr']=0
                return cover,worker.used
        with ThreadPoolExecutor(max_workers=4,thread_name_prefix='newsletter-cover') as pool:
            results=dict(zip(jobs,pool.map(load,jobs.values())))
        for key,(cover,size) in results.items():
            if self.used+size<=MAX_TOTAL_BYTES:self.used+=size;self.cache[key]=cover
            else:self.cache[key]=''
        missing=False
        for block in blocks:
            for item in block.get('items',[]):
                personal=user if force_personal or block.get('scope')=='user' else None
                key=(block['kind'],item.get('media_id'),item.get('item_id'),item['title'],item.get('year'),item.get('server_id'),personal.id if personal else None)
                item['cover']=self.cache.get(key,'');missing=missing or not item['cover']
        return missing


    def resolve(self, item, kind, user):
        from .main import emby
        expected = {'movies': 'Movie', 'series': 'Series', 'recent_movies':'Movie', 'recent_shows':'Series', 'albums': 'MusicAlbum', 'artists': 'MusicArtist'}[kind]
        ident = item.get('item_id');canonical=False
        if item.get('media_id'):
            # Overall ranks identify canonical Tracearr media. Resolve only an
            # active copy on the already selected media server, never another server.
            from . import tracearr
            from .connections import media_kind
            media_id = str(item['media_id'])
            if not ID.fullmatch(media_id):
                return None
            with tracearr.connection(self.db) as client:
                result = api_request(client, 'GET', 'api/v2/public/media/' + quote(media_id, safe=''))
            if not isinstance(result,dict) or not ID.fullmatch(str(result.get('id',''))):return None
            aliases=result.get('merged_ids',[])
            if result['id']!=media_id and (not isinstance(aliases,list) or media_id not in aliases):return None
            canonical=True
            copies = result.get('availability')
            if not isinstance(copies, list):
                return None
            candidates = sorted({str(c.get('rating_key', '')) for c in copies
                                 if isinstance(c, dict) and c.get('server_id') == item.get('server_id')
                                 and c.get('server_type') == media_kind(self.db)
                                 and not c.get('removed_at') and ID.fullmatch(str(c.get('rating_key', '')))})
            ident = candidates[0] if candidates else None
            if not ident:
                return None
        if ident and not ID.fullmatch(str(ident)):
            return None
        prefix = '/Users/' + quote(user.emby_id, safe='') + '/Items' if user and user.emby_id else '/Items'
        if ident:
            if user and user.emby_id:
                result=emby.request('GET',prefix+'/'+quote(str(ident),safe=''),token=_ADMIN,timeout=4)
                matches=[result] if isinstance(result,dict) and str(result.get('Id'))==str(ident) else []
            else:
                # Emby exposes /Items?Ids=... for an unscoped item lookup,
                # not GET /Items/{id}. Personal lookups remain user-scoped.
                result=emby.request('GET','/Items',token=_ADMIN,timeout=4,params={'Ids':str(ident),'IncludeItemTypes':expected,'Limit':2})
                matches=[m for m in result.get('Items',[]) if isinstance(m,dict) and str(m.get('Id'))==str(ident)] if isinstance(result,dict) else []
        elif user and user.emby_id:
            result = emby.request('GET', prefix, token=_ADMIN, timeout=4, params={
                'SearchTerm': item['title'], 'IncludeItemTypes': expected,
                'Recursive': 'true', 'Limit': 100,
            })
            matches = result.get('Items', []) if isinstance(result, dict) else []
        else:
            return None
        matches = [m for m in matches if isinstance(m, dict) and m.get('Type') == expected
                   and (canonical or str(m.get('Name','')).casefold()==item['title'].casefold())
                   and (canonical or not item.get('year') or m.get('ProductionYear')==item['year'])
                   and ID.fullmatch(str(m.get('Id', '')))]
        return str(matches[0]['Id']) if len(matches) == 1 else None


def add_email_html(message, html):
    """Attach newsletter HTML with deduplicated CID covers, never data-URI images.

    This prepares a MIME message only; it does not queue or send email.
    """
    images = {}
    total = 0
    pattern = re.compile(r'src="data:(image/(?:png|jpeg));base64,([A-Za-z0-9+/=]+)"')

    def replace(match):
        nonlocal total
        content = base64.b64decode(match[2], validate=True)
        if len(content) > MAX_IMAGE_BYTES:
            raise ValueError('Newsletter artwork exceeds the size limit')
        from .avatars import clean
        content, mime = clean(content)
        ident = hashlib.sha256(content).hexdigest() + '@portello'
        if ident not in images:
            total += len(content)
            if total > MAX_TOTAL_BYTES:
                raise ValueError('Newsletter artwork exceeds the total size limit')
            images[ident] = (content, mime)
        return 'src="cid:' + ident + '"'

    rendered = pattern.sub(replace, html)
    message.add_alternative(rendered, subtype='html')
    part = message.get_payload()[-1]
    for ident, (content, mime) in images.items():
        part.add_related(content, maintype='image', subtype=mime.split('/')[1],
                         cid='<' + ident + '>', disposition='inline')
