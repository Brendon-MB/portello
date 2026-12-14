"""Explicit post-cutover public URL update; never changes keys or accounts."""
import argparse
from urllib.parse import urlsplit
from sqlalchemy import create_engine, text
from .settings import settings


def main():
    parser = argparse.ArgumentParser(description='Update the saved Portello public URL after a hostname migration')
    parser.add_argument('--public-url', required=True)
    args = parser.parse_args()
    url = args.public_url.rstrip('/')
    parsed = urlsplit(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        parser.error('Use an HTTP(S) portal URL without credentials, query or fragment')
    with create_engine(settings.database_url).begin() as db:
        db.execute(text("DELETE FROM config WHERE key='public_url'"))
        db.execute(text("INSERT INTO config (key,value) VALUES ('public_url',:url)"), {'url': url})
    print('Saved public URL updated. Restart Portello before testing links.')


if __name__ == '__main__':
    main()
