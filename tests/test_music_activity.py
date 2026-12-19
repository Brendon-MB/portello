from contextlib import contextmanager
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace
import json
import pytest
from sqlalchemy import select
from app import main,music_activity as music,tracearr,widgets
from app.db import SessionLocal
from app.models import User
from app.emby import EmbyError
from app.integrations import SyncError
from test_portal import setup,post,logout
from test_newsletters import create


def artist(ident,name,server='server-1',**extra):
    return dict(server_id=server,server_type='emby',media_type='artist',rating_key=ident,title=name,removed_at=None,**extra)


def track(ident,user='one',**extra):
    return dict(server_id='server-1',media_type='track',grandparent_rating_key=ident,artist_name='Misleading track artist',duration_ms=60000,user={'id':user},**extra)


def test_artist_ranking_uses_album_artist_catalogue_not_track_artist_and_filters_before_limit(client,monkeypatch):
    setup(client)
    monkeypatch.setattr(music,'server_id',lambda *a:'server-1')
    catalogue=[artist('va','Various Artists'),artist('one','Actual album artist'),artist('two','Second album artist')]
    rows=[track('va') for _ in range(5)]+[track('one') for _ in range(3)]+[track('two')]+[track('missing')]
    def read(client,path,params):
        if path=='history':assert params['media_type']=='track';return rows
        assert path=='recently-added' and params['media_type']=='artist';return catalogue
    monkeypatch.setattr(tracearr,'rows',read)
    with SessionLocal() as db:
        result=music.artist_history(db,None,object(),datetime.now(timezone.utc)-timedelta(days=7))
    assert [r['title'] for r in result['items']]==['Various Artists','Actual album artist','Second album artist']
    assert music.filter_artists(result['items'])[0]['title']=='Actual album artist'
    assert music.filter_artists(result['items'],False)[0]['title']=='Various Artists'
    assert result['mapping_missing']==1


def test_compilation_matching_is_exact_case_and_whitespace_insensitive():
    items=[{'title':'  VARIOUS   Artists '},{'title':'Various Artists Tribute'},{'title':'Other compilation'}]
    assert [r['title'] for r in music.filter_artists(items)]==['Various Artists Tribute','Other compilation']
    assert music.filter_artists(items,True,['Various Artists','Other compilation'])==[{'title':'Various Artists Tribute'}]
    for value in ('Various Artists',[None],['x'*101],['line\nbreak']):
        with pytest.raises(ValueError):music.validate_exclusions(value)


def test_artist_catalogue_rejects_wrong_server(client,monkeypatch):
    setup(client);monkeypatch.setattr(music,'server_id',lambda *a:'server-1')
    monkeypatch.setattr(tracearr,'rows',lambda c,p,params:[track('one')] if p=='history' else [artist('one','Wrong server','server-2')])
    with SessionLocal() as db:
        with pytest.raises(SyncError):music.artist_history(db,None,object(),datetime.now(timezone.utc))


def test_recent_albums_use_public_album_catalogue_window_order_and_native_user_access(client,fake,monkeypatch):
    setup(client);monkeypatch.setattr(music,'server_id',lambda *a:'server-1')
    now=datetime.now(timezone.utc);calls=[]
    def album(ident,days):return dict(server_id='server-1',server_type='emby',media_type='album',rating_key=ident,title=ident,added_at=(now-timedelta(days=days)).isoformat(),removed_at=None)
    pages=[{'data':[album('blocked',1),album('allowed',2)],'meta':{'nextCursor':'page-2'}},{'data':[album('older',8)],'meta':{}}]
    def read(c,m,path,params):
        assert path=='api/v2/public/recently-added' and params['media_type']=='album';calls.append(dict(params));return pages.pop(0)
    monkeypatch.setattr(music,'api_request',read)
    def native(m,path,**kw):
        if path.endswith('/blocked'):raise EmbyError('Forbidden')
        assert path=='/Users/personal-1/Items/allowed'
        return {'Id':'allowed','Type':'MusicAlbum','Name':'allowed','AlbumArtist':'Album artist'}
    monkeypatch.setattr(fake,'request',native,raising=False)
    with SessionLocal() as db:
        result=music.recently_added_albums(db,SimpleNamespace(emby_id='personal-1'),object(),now-timedelta(days=7),10,now)
    assert [r['title'] for r in result]==['allowed']
    assert 'Album artist: Album artist' in result[0]['detail'] and calls[1]['cursor']=='page-2'


def test_newsletter_artist_settings_roundtrip_sample_and_invalid_values(client):
    setup(client);path,value=create(client)
    value['blocks']=[dict(id='artists',kind='artists',title='Music',scope='overall',days=7,count=5,exclude_compilations=True,excluded_artists=['Various Artists'])]
    result=post(client,path+'/save',{'payload':json.dumps(value),'version':0},path)
    assert result.status_code==200
    result=post(client,path+'/preview',{'payload':json.dumps(value)},path).json()
    assert 'Miles Davis' in result['html'] and 'Various Artists' not in result['html']
    assert result['html'].count('src="data:image/png;base64,')==5
    value['blocks'][0]['exclude_compilations']=False
    assert 'Various Artists' in post(client,path+'/preview',{'payload':json.dumps(value)},path).json()['html']
    value['blocks'][0]['exclude_compilations']='true'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':1},path).status_code==400


def test_your_activity_artist_metric_and_image_toggle_use_shared_ranking(client,monkeypatch):
    setup(client)
    @contextmanager
    def connection(db):yield object()
    monkeypatch.setattr(tracearr,'connection',connection)
    monkeypatch.setattr(tracearr,'history',lambda *a:[])
    seen=[]
    def ranked(db,user,c,since):
        seen.append(user.emby_id)
        return {'items':[{'title':'Various Artists','item_id':'va','plays':8},{'title':'Daft Punk','item_id':'artist-1','plays':6}],'mapping_missing':0}
    monkeypatch.setattr(music,'artist_history',ranked)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        b={'kind':'widget_tracearr','metrics':['artist'],'show_artist_image':True}
        metric=widgets.tracearr_metrics(db,user,b)['metrics'][0]
        assert metric['value']=='Daft Punk' and '/widgets/artist-cover?' in metric['cover_url']
        assert 'item_id=artist-1' in metric['cover_url'] and metric['context_values']=={'plays':6}
        b['show_artist_image']=False
        assert 'cover_url' not in widgets.tracearr_metrics(db,user,b)['metrics'][0]
        b['exclude_compilations']=False
        assert widgets.tracearr_metrics(db,user,b)['metrics'][0]['value']=='Various Artists'
        assert seen==['user-1']*3


def test_artist_widget_cover_is_square_and_checks_native_account(client,fake,monkeypatch):
    import httpx
    from test_icon_uploads import png
    setup(client);paths=[]
    def metadata(m,path,**kw):paths.append(path);return {'Id':'artist-1','Name':'Daft Punk','Type':'MusicArtist'}
    monkeypatch.setattr(fake,'request',metadata,raising=False)
    original=httpx.Client
    def image(r):
        assert r.url.params['maxHeight']=='144' and r.url.params['maxWidth']=='144'
        return httpx.Response(200,content=png())
    monkeypatch.setattr(httpx,'Client',lambda **kw:original(transport=httpx.MockTransport(image),**kw))
    response=client.get('/widgets/artist-cover?title=Daft+Punk&item_id=artist-1')
    assert response.status_code==200 and 'no-store' in response.headers['cache-control']
    assert paths==['/Users/admin-1/Items/artist-1']
    logout(client)
    assert client.get('/widgets/artist-cover?title=Daft+Punk&item_id=artist-1').status_code==401


def test_artist_widget_flag_persists_through_builder_publish(client):
    from app.visual_builder import load,version
    from test_visual_studio import design
    setup(client)
    with SessionLocal() as db:layout=load(db,'home',True);revision=version(db,'home')
    layout['blocks']=[dict(id='stats',kind='widget_tracearr',region='main',span=12,order=10,metrics=['artist'],show_artist_image=False,exclude_compilations=True,excluded_artists=['Various Artists'])]
    assert design(client,'home','save',layout,revision).status_code==200
    with SessionLocal() as db:revision=version(db,'home')
    assert design(client,'home','publish',layout,revision).status_code==200
    with SessionLocal() as db:
        block=load(db,'home')['blocks'][0]
        assert block['metrics']==['artist'] and block['show_artist_image'] is False and block['exclude_compilations'] is True
    for flag in (None,1,'false'):
        with pytest.raises(ValueError):widgets.validate(dict(block,show_artist_image=flag))


def test_artist_image_toggle_is_independent_of_series_poster_and_cached_urls():
    metric={'key':'artist','label':'Most played artist','value':'Daft Punk','cover_url':'/widgets/artist-cover?title=Daft+Punk'}
    template=main.templates.env.get_template('widget.html')
    b={'kind':'widget_tracearr','show_poster':False,'show_artist_image':True,'widget':{'metrics':[metric]}}
    html=template.render(block=b,_=lambda text,**values:text.format(**values))
    assert 'widget-artist' in html and 'height="72"' in html and 'data-widget-cover hidden' in html
    b['show_artist_image']=False
    html=template.render(block=b,_=lambda text,**values:text.format(**values))
    assert 'data-widget-cover' not in html and '>Daft Punk</strong>' in html


def test_artist_image_respects_statistics_opt_out(client,fake,monkeypatch):
    setup(client)
    from app.models import LibraryPreference
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='admin-1'))
        widgets.preference(db,user).statistics=False;db.commit()
    def forbidden(*a,**kw):raise AssertionError('No upstream image lookup after opt-out')
    monkeypatch.setattr(fake,'request',forbidden,raising=False)
    assert client.get('/widgets/artist-cover?title=Daft+Punk&item_id=artist-1').status_code==404


def test_artist_caption_keeps_label_and_plays_in_one_layout_row():
    from html.parser import HTMLParser
    class Cell(HTMLParser):
        def __init__(self):super().__init__();self.depth=0;self.artist_depth=None;self.children=[]
        def handle_starttag(self,tag,attrs):
            values=dict(attrs)
            if self.artist_depth is not None and self.depth==self.artist_depth+1:self.children.append((tag,values.get('class')))
            if 'widget-artist' in values.get('class','').split():self.artist_depth=self.depth
            if tag not in ('img','br','input','hr','meta','link'):self.depth+=1
        def handle_endtag(self,tag):
            self.depth-=1
            if self.depth==self.artist_depth:self.artist_depth=None
    metric={'key':'artist','label':'Most played artist','value':'Daft Punk','cover_url':'/widgets/artist-cover?title=Daft+Punk','context':'Album artist · {plays} track plays','context_values':{'plays':3}}
    template=main.templates.env.get_template('widget.html')
    html=template.render(block={'kind':'widget_tracearr','widget':{'metrics':[metric]}},_=lambda text,**values:text.format(**values))
    parsed=Cell();parsed.feed(html)
    assert parsed.children==[('div','widget-activity-value'),('div','widget-artist-caption')]
    assert '>Daft Punk</strong>' in html and 'Album artist · 3 track plays' in html


def test_loaded_artist_artwork_keeps_name_visible_and_failed_covers_restore_fallback():
    import shutil,subprocess
    from pathlib import Path
    node=shutil.which('node')
    if not node:pytest.skip('Node is required for cover load/error behavior')
    script=r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Image {
 constructor(artist){this.artist=artist;this.complete=true;this.naturalWidth=72;this.hidden=true;this.title={hidden:false};this.parentElement={querySelector:()=>this.title};}
 matches(){return true;} closest(){return this.artist?{}:null;}
}
const artist=new Image(true),series=new Image(false),handlers={};
const document={addEventListener:(name,fn)=>handlers[name]=fn,querySelectorAll:()=>[artist,series]};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document,HTMLImageElement:Image});
assert.equal(artist.hidden,false);assert.equal(artist.title.hidden,false);
assert.equal(series.hidden,false);assert.equal(series.title.hidden,true);
for(const image of [artist,series]){image.naturalWidth=0;handlers.error({target:image});assert.equal(image.hidden,true);assert.equal(image.title.hidden,false);}
artist.naturalWidth=72;handlers.load({target:artist});assert.equal(artist.title.hidden,false);
"""
    subprocess.run([node,'-e',script,str(Path('app/static/widget-artwork.js'))],check=True,capture_output=True,text=True)
