from contextlib import contextmanager
from urllib.parse import parse_qs, urlsplit
import httpx
from sqlalchemy import select
from app import main, widgets, tracearr
from app.db import SessionLocal
from app.models import User
from app.emby import EmbyError
from test_portal import setup, logout
from test_icon_uploads import png


def test_activity_favorite_uses_tracearr_series_identity(client, monkeypatch):
    setup(client)

    @contextmanager
    def connection(db):
        yield object()
    monkeypatch.setattr(tracearr, 'connection', connection)
    monkeypatch.setattr(tracearr, 'history', lambda *args: [
        {'show_title': 'A long series title & subtitle', 'grandparent_rating_key': 'series-1',
         'duration_ms': 100000},
        {'show_title': 'Other', 'grandparent_rating_key': 'series-2', 'duration_ms': 1000},
    ])
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == 'Owner'))
        result = widgets.tracearr_metrics(db, user, {'kind': 'widget_tracearr', 'metrics': ['favorite']})
    metric = result['metrics'][0]
    assert metric['value'] == 'A long series title & subtitle'
    assert parse_qs(urlsplit(metric['cover_url']).query) == {
        'title': ['A long series title & subtitle'], 'item_id': ['series-1'],
    }


def test_cover_is_user_scoped_and_keeps_credentials_on_server(client, fake, monkeypatch):
    setup(client)
    calls = []

    def metadata(method, path, **kwargs):
        calls.append(path)
        return {'Id': 'series-1', 'Name': 'Series', 'Type': 'Series'}
    monkeypatch.setattr(fake, 'request', metadata, raising=False)
    original = httpx.Client

    def image(request):
        assert request.headers['X-Emby-Token'] == 'test-api-key'
        assert 'test-api-key' not in str(request.url)
        assert request.url.path == '/emby/Items/series-1/Images/Primary'
        return httpx.Response(200, content=png(), headers={'content-type': 'image/png'})
    monkeypatch.setattr(httpx, 'Client', lambda **kwargs: original(transport=httpx.MockTransport(image), **kwargs))
    response = client.get('/widgets/series-cover', params={'title': 'Series', 'item_id': 'series-1'})
    assert response.status_code == 200
    assert response.headers['content-type'] == 'image/png'
    assert 'no-store' in response.headers['cache-control']
    assert calls == ['/Users/admin-1/Items/series-1']


def test_cover_rejects_inaccessible_items_and_anonymous_requests(client, fake, monkeypatch):
    setup(client)

    def forbidden(*args, **kwargs):
        raise EmbyError('inaccessible')
    monkeypatch.setattr(fake, 'request', forbidden, raising=False)
    assert client.get('/widgets/series-cover?title=Series&item_id=series-1').status_code == 404
    logout(client)
    assert client.get('/widgets/series-cover?title=Series&item_id=series-1').status_code == 401


def test_cover_title_search_rejects_ambiguous_matches(client, fake, monkeypatch):
    setup(client)
    monkeypatch.setattr(fake, 'request', lambda *a, **kw: {
        'Items': [{'Id': 'one', 'Name': 'Series', 'Type': 'Series'},
                  {'Id': 'two', 'Name': 'Series', 'Type': 'Series'}],
    }, raising=False)
    assert client.get('/widgets/series-cover?title=Series').status_code == 404


def test_cover_template_keeps_full_title_for_unavailable_artwork():
    metric = {'key': 'favorite', 'value': 'A full series title', 'label': 'Most watched series',
              'cover_url': '/widgets/series-cover?title=A+full+series+title'}
    html = main.templates.env.get_template('widget.html').render(
        block={'kind': 'widget_tracearr', 'widget': {'metrics': [metric]}},
        _=lambda text: text,
    )
    assert 'alt="A full series title"' in html
    assert 'class="widget-series-title">A full series title</strong>' in html
    assert 'data-widget-cover hidden' in html
