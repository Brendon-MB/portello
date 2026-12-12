import json
from app import main, guides, page_builder, i18n
from app.db import SessionLocal
from app.models import AccessService, Guide
from test_portal import setup, post, logout, login_user


def test_existing_tracearr_guides_use_public_address_in_preview_and_published_pages(client):
    setup(client)
    address = 'https://stats.example.test:8443'
    article = {
        'title': 'Tracearr on Windows', 'summary': 'Connect to {server_host}',
        'device': 'desktop',
        'steps': [{'id':'signin','title':'Sign in','body':'Open {server_url} on port {server_port}.',
                   'image_url':'','link_url':'','link_label':''}],
    }
    with SessionLocal() as db:
        main.set_config(db, i18n.translation_key('en', 'Use your Emby username and password.'),
                        'Use your Example Media Network username and password.')
        main.set_config(db, 'tracearr_public_url', address)
        main.set_config(db, 'tracearr_url', 'http://private-tracearr:3000')
        page_builder.ensure_defaults(db)
        service = db.get(AccessService, 'tracearr')
        service.server_url = ''
        service.browser_url = address
        guide = Guide(service_key='tracearr',draft=json.dumps(article),published=json.dumps(article),version=1)
        db.add(guide)
        db.commit()
        gid = guide.id
    editor = client.get('/admin/design/home/guide/' + str(gid))
    assert editor.status_code == 200
    assert address in editor.text
    preview = post(client, f'/admin/visual-guide/{gid}/preview', {'payload':json.dumps(article)}, '/admin')
    assert preview.status_code == 200, preview.text
    assert '<p class="server-address">' + address + '</p>' in preview.text
    assert 'Use your Example Media Network username and password.' in preview.text
    assert 'Sign in with your Tracearr account.' not in preview.text
    assert 'Open ' + address + ' on port 8443.' in preview.text
    assert 'http://private-tracearr:3000' not in preview.text
    logout(client)
    assert login_user(client).status_code == 303
    published = client.get(f'/access/tracearr/guide/{gid}')
    assert published.status_code == 200
    assert '<p class="server-address">' + address + '</p>' in published.text
    assert 'Use your Example Media Network username and password.' in published.text
    assert 'Sign in with your Tracearr account.' not in published.text
    assert 'Use your Emby username and password.' not in published.text
    assert 'http://private-tracearr:3000' not in published.text
    with SessionLocal() as db:
        assert db.get(Guide, gid).published == json.dumps(article)
        main.set_config(db, i18n.translation_key('en', 'Use your Emby username and password.'),
                        'Use your updated network credentials.')
        db.commit()
    updated = client.get(f'/access/tracearr/guide/{gid}')
    assert 'Use your updated network credentials.' in updated.text
    assert 'Use your Example Media Network username and password.' not in updated.text


def test_explicit_addresses_and_tracearr_browser_fallback_are_preserved():
    service = AccessService(key='tracearr',server_url='https://explicit.example.test',browser_url='https://browser.example.test')
    assert guides.guide_address(service) == 'https://explicit.example.test'
    service.server_url = ''
    assert guides.guide_address(service) == 'https://browser.example.test'
    service.key = 'emby'
    assert guides.guide_address(service) == ''
    service.server_url = 'https://media.example.test'
    assert guides.guide_address(service) == 'https://media.example.test'
