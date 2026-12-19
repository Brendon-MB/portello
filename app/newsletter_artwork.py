"""Private newsletter artwork snapshots, using the activity widget's native covers.

No media-server URLs or credentials are placed in HTML. Previews embed bounded
raster images; the MIME helper converts these to CID attachments for email.
"""
import base64
import hashlib
import re
import time
import httpx
from pathlib import Path
from urllib.parse import quote
from .emby import EmbyError, _ADMIN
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
        self.deadline = None

    def cover(self, item, kind, user=None):
        """Return a private snapshot, or an explicit empty cover if unavailable."""
        if self.deadline is None:
            self.deadline = time.monotonic() + 20
        if time.monotonic() > self.deadline:
            return ''
        key = (kind, item.get('media_id'), item.get('item_id'), item['title'],
               item.get('server_id'), user.id if user else None)
        if key in self.cache:
            return self.cache[key]
        value = ''
        try:
            native = self.resolve(item, kind, user)
            if native and time.monotonic() <= self.deadline:
                content, mime = fetch_primary(self.db, native, width=120,
                                              height=120 if kind in ('albums','artists') else 180,
                                              max_bytes=MAX_IMAGE_BYTES)
                if self.used + len(content) <= MAX_TOTAL_BYTES:
                    self.used += len(content)
                    value = data_url(content, mime)
        except (EmbyError, SyncError, ValueError, TypeError, KeyError, httpx.HTTPError):
            pass
        self.cache[key] = value
        return value

    def resolve(self, item, kind, user):
        from .main import emby
        expected = {'movies': 'Movie', 'series': 'Series', 'albums': 'MusicAlbum', 'artists': 'MusicArtist'}[kind]
        ident = item.get('item_id')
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
            if not isinstance(result, dict) or result.get('id') != media_id:
                return None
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
            result = emby.request('GET', prefix + '/' + quote(str(ident), safe=''), token=_ADMIN, timeout=4)
            matches = [result] if isinstance(result, dict) and str(result.get('Id')) == str(ident) else []
        elif user and user.emby_id:
            result = emby.request('GET', prefix, token=_ADMIN, timeout=4, params={
                'SearchTerm': item['title'], 'IncludeItemTypes': expected,
                'Recursive': 'true', 'Limit': 100,
            })
            matches = result.get('Items', []) if isinstance(result, dict) else []
        else:
            return None
        matches = [m for m in matches if isinstance(m, dict) and m.get('Type') == expected
                   and str(m.get('Name', '')).casefold() == item['title'].casefold()
                   and (not item.get('year') or m.get('ProductionYear') == item['year'])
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
