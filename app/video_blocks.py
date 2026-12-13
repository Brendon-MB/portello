"""Validated tutorial video sources, without accepting arbitrary embed HTML."""
import re
from urllib.parse import urlsplit, parse_qs
from .security import url_ok


def source(value):
    if not isinstance(value, str) or len(value) > 2000:
        raise ValueError('Enter a video URL')
    if not value:
        return {'kind': 'empty', 'url': ''}
    url_ok(value)
    parsed = urlsplit(value)
    host = (parsed.hostname or '').lower()
    if host in ('youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be', 'www.youtube-nocookie.com', 'youtube-nocookie.com'):
        if parsed.port not in (None, 443, 80):
            raise ValueError('Invalid YouTube URL')
        parts = parsed.path.strip('/').split('/')
        ident = parts[0] if host == 'youtu.be' else parse_qs(parsed.query).get('v', [''])[0] if parsed.path == '/watch' else parts[1] if len(parts) == 2 and parts[0] in ('embed', 'shorts', 'live') else ''
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}', ident):
            raise ValueError('Enter a YouTube video link')
        return {'kind': 'youtube', 'url': 'https://www.youtube-nocookie.com/embed/' + ident}
    return {'kind': 'file', 'url': value}
