import re
from app import main
from app.db import SessionLocal
from test_portal import setup, post, csrf, logout
from test_icon_uploads import png


def favicon(client, path='/login'):
    page = client.get(path)
    assert page.status_code == 200
    return re.search(r'<link rel="icon" href="([^"]+)"', page.text)[1]


def test_identity_logo_is_public_favicon_and_updates_with_uploads(client):
    setup(client)
    original = favicon(client, '/home')
    assert client.get(original).status_code == 200
    logos = []
    for size in (2, 3):
        data = dict(csrf=csrf(client, '/admin/branding'), app_name='Family media', public_url='http://testserver', brand_display='name')
        response = client.post('/admin/settings', data=data, files={'icon_file':('logo.png',png(size,size),'image/png')}, follow_redirects=False)
        assert response.status_code == 303
        with SessionLocal() as db:
            url = main.config(db, 'logo_url')
        logos.append(url)
        for path in ('/home', '/admin/branding', '/login'):
            assert favicon(client, path) == url
    assert logos[0] != logos[1]
    logout(client)
    assert favicon(client) == logos[-1]
    assert client.get(logos[-1]).status_code == 200


def test_light_only_logo_is_used_and_removal_restores_default(client):
    setup(client)
    original = favicon(client, '/home')
    data = dict(csrf=csrf(client, '/admin/branding'), app_name='Family media', public_url='http://testserver')
    response = client.post('/admin/settings', data=data, files={'icon_file_light':('logo.png',png(2,2),'image/png')}, follow_redirects=False)
    assert response.status_code == 303
    with SessionLocal() as db:
        light = main.config(db, 'logo_url_light')
    assert favicon(client, '/home') == light
    assert post(client, '/admin/settings', dict(app_name='Family media',public_url='http://testserver',remove_logo_light='on'), '/admin/branding').status_code == 303
    assert favicon(client, '/home') == original
