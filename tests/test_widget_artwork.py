from contextlib import contextmanager
from urllib.parse import parse_qs, urlsplit
import httpx
import pytest
from sqlalchemy import select
from app import main, widgets, tracearr
from app.db import SessionLocal
from app.models import User
from app.emby import EmbyError
from test_portal import setup, logout
from test_icon_uploads import png


@pytest.mark.parametrize('show_poster', [None, True, False])
def test_activity_favorite_uses_tracearr_series_identity(client, monkeypatch, show_poster):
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
        block = {'kind': 'widget_tracearr', 'metrics': ['favorite']}
        if show_poster is not None:
            block['show_poster'] = show_poster
        result = widgets.tracearr_metrics(db, user, block)
    metric = result['metrics'][0]
    assert metric['value'] == 'A long series title & subtitle'
    if show_poster is False:
        assert 'cover_url' not in metric
    else:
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


def test_disabled_poster_uses_title_even_if_cached_metrics_contain_a_cover():
    metric = {'key':'favorite','value':'Full series title','label':'Most watched series',
              'cover_url':'/widgets/series-cover?title=Full+series+title'}
    html = main.templates.env.get_template('widget.html').render(
        block={'kind':'widget_tracearr','show_poster':False,'widget':{'metrics':[metric]}},
        _=lambda text: text,
    )
    assert 'data-widget-cover' not in html
    assert 'class="widget-series-title">Full series title</strong>' in html


@pytest.mark.parametrize('show_poster', [True, False])
def test_show_poster_setting_survives_save_reload_and_publish(client, show_poster):
    from app.visual_builder import load, version
    from test_visual_studio import design
    setup(client)
    with SessionLocal() as db:
        layout = load(db, 'home', True)
        revision = version(db, 'home')
    layout['blocks'] = [dict(id='stats',kind='widget_tracearr',region='main',span=12,order=10,
                             metrics=['favorite'],show_poster=show_poster)]
    saved = design(client, 'home', 'save', layout, revision)
    assert saved.status_code == 200, saved.text
    with SessionLocal() as db:
        draft = load(db, 'home', True)
        revision = version(db, 'home')
    assert draft['blocks'][0]['show_poster'] is show_poster
    assert design(client, 'home', 'publish', draft, revision).status_code == 200
    with SessionLocal() as db:
        assert load(db, 'home')['blocks'][0]['show_poster'] is show_poster


@pytest.mark.parametrize('value', ['false', 0, 1, None])
def test_show_poster_setting_requires_a_boolean(value):
    with pytest.raises(ValueError, match='Invalid poster setting'):
        widgets.validate({'kind':'widget_tracearr','show_poster':value})
