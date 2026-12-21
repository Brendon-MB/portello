import base64
from contextlib import contextmanager
from email.message import EmailMessage
from types import SimpleNamespace
import httpx
import pytest
from app import main, newsletter_artwork as artwork
from app.db import SessionLocal
from test_portal import setup, post
from test_newsletters import create
from test_icon_uploads import png


def test_samples_have_movie_series_and_square_album_covers(client):
    setup(client);path,value=create(client,'recent')
    value['blocks']=[dict(id=k,kind=k,title=k,scope='user',days=7,count=5) for k in ('recent_movies','recent_shows','albums')]
    response=post(client,path+'/preview',{'payload':__import__('json').dumps(value),'mode':'sample'},path)
    assert response.status_code==200
    html=response.json()['html']
    assert html.count('src="data:image/png;base64,')==15
    assert 'height="80"' in html and 'height="120"' in html
    assert 'SAMPLE DATA' in html
    assert 'data:' in client.get(path).headers['content-security-policy']


def test_personal_cover_checks_native_user_access_and_keeps_credentials_private(client,fake,monkeypatch):
    setup(client);calls=[]
    def metadata(method,path,**kw):
        calls.append(path)
        return {'Id':'movie-1','Type':'Movie','Name':'Movie','ProductionYear':2026}
    monkeypatch.setattr(fake,'request',metadata,raising=False)
    original=httpx.Client
    def image(request):
        assert request.headers['X-Emby-Token']=='test-api-key'
        assert request.url.path=='/emby/Items/movie-1/Images/Primary'
        assert request.url.params['maxWidth']=='120'
        assert request.url.params['maxHeight']=='180'
        return httpx.Response(200,content=png())
    monkeypatch.setattr(httpx,'Client',lambda **kw:original(transport=httpx.MockTransport(image),**kw))
    with SessionLocal() as db:
        helper=artwork.Artwork(db)
        user=SimpleNamespace(id=42,emby_id='native-42')
        item={'title':'Movie','item_id':'movie-1','year':2026}
        cover=helper.cover(item,'movies',user)
        assert cover.startswith('data:image/png;base64,') and 'test-api-key' not in cover
        assert helper.cover(item,'movies',user)==cover
        assert calls==['/Users/native-42/Items/movie-1']


def test_overall_cover_only_resolves_active_copy_on_matching_server(client,fake,monkeypatch):
    setup(client)
    @contextmanager
    def connection(db):yield object()
    from app import tracearr
    monkeypatch.setattr(tracearr,'connection',connection)
    monkeypatch.setattr(artwork,'api_request',lambda *a,**kw:{'id':'canonical-1','availability':[
        {'server_id':'other-server','server_type':'emby','rating_key':'wrong'},
        {'server_id':'server-1','server_type':'emby','rating_key':'removed','removed_at':'2026-01-01'},
        {'server_id':'server-1','server_type':'emby','rating_key':'correct','removed_at':None}]})
    calls=[]
    def metadata(method,path,**kw):
        calls.append((path,kw.get('params')));return {'Items':[{'Id':'correct','Name':'Series','Type':'Series'}]}
    monkeypatch.setattr(fake,'request',metadata,raising=False)
    monkeypatch.setattr(artwork,'fetch_primary',lambda *a,**kw:(png(),'image/png'))
    with SessionLocal() as db:
        helper=artwork.Artwork(db)
        assert helper.cover({'title':'Series','media_id':'canonical-1','server_id':'server-1'},'series')
        assert calls==[('/Items',{'Ids':'correct','IncludeItemTypes':'Series','Limit':2})]
        assert helper.cover({'title':'Series','media_id':'canonical-1','server_id':'missing'},'series')==''
        assert calls==[('/Items',{'Ids':'correct','IncludeItemTypes':'Series','Limit':2})]


def test_missing_or_ambiguous_artwork_never_uses_another_title(client,fake,monkeypatch):
    setup(client)
    monkeypatch.setattr(fake,'request',lambda *a,**kw:{'Items':[
        {'Id':'a','Type':'Movie','Name':'Same'}, {'Id':'b','Type':'Movie','Name':'Same'}]},raising=False)
    def forbidden(*a,**kw):raise AssertionError('No image should be fetched')
    monkeypatch.setattr(artwork,'fetch_primary',forbidden)
    with SessionLocal() as db:
        helper=artwork.Artwork(db);user=SimpleNamespace(id=1,emby_id='native-1')
        assert helper.cover({'title':'Same'},'movies',user)==''
        assert helper.cover({'title':'Same','item_id':'../../bad'},'movies',user)==''


def test_email_artwork_is_embedded_once_and_does_not_require_portal_login():
    raw=png();uri=artwork.data_url(raw,'image/png');msg=EmailMessage();msg.set_content('Newsletter')
    artwork.add_email_html(msg,'<img src="'+uri+'"><img src="'+uri+'">')
    html=msg.get_body(preferencelist=('html',)).get_content()
    assert 'data:image' not in html and html.count('src="cid:')==2
    images=[p for p in msg.walk() if p.get_content_maintype()=='image']
    assert len(images)==1 and images[0].get_payload(decode=True)==raw
    assert images[0]['Content-Disposition']=='inline'


def test_invalid_or_oversized_email_artwork_is_rejected():
    for raw in (b'not an image',b'x'*(artwork.MAX_IMAGE_BYTES+1)):
        message=EmailMessage();message.set_content('Newsletter')
        with pytest.raises(ValueError):artwork.add_email_html(message,'<img src="'+artwork.data_url(raw,'image/png')+'">')
