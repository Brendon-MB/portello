"""Regression coverage for newsletter review after 0.2.3."""
import json
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace
import pytest
from app import newsletters,music_activity as music
from app.db import SessionLocal
from app.models import Config
from app.integrations import SyncError
from test_portal import setup,post
from test_newsletters import create


@pytest.mark.parametrize('kind,expected', [('admin',set()),('viewing',newsletters.VIEWING_DATA),('recent',newsletters.RECENT_DATA)])
def test_fixed_editor_palettes(client,kind,expected):
    setup(client)
    html=client.get('/admin/newsletters/'+kind).text
    for block in newsletters.DATA:
        assert ('data-newsletter-add="'+block+'"' in html)==(block in expected)
    if kind=='viewing':assert 'Most Watched Shows' in html


def test_restricted_new_blocks_preserve_existing_saved_content(client):
    setup(client);path,value=create(client)
    extra={'id':'legacy-album','kind':'albums','title':'Previously saved albums','scope':'overall','days':30,'count':5}
    value['blocks'].append(extra)
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==400
    with SessionLocal() as db:
        db.get(Config,'newsletter:viewing').value=json.dumps(value);db.commit()
    assert post(client,path+'/preview',{'payload':json.dumps(value)},path).status_code==200
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    value['blocks'][-1]['id']='new-album'
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':1},path).status_code==400
    value['blocks'].pop()
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':1},path).status_code==200


@pytest.mark.parametrize('block,title',[('recent_movies','The Grand Budapest Hotel'),('recent_shows','Severance')])
def test_recent_movie_and_show_samples_include_portrait_covers(client,block,title):
    setup(client);path,value=create(client,'recent')
    value['blocks']=[dict(id='recent',kind=block,title='New additions',scope='overall',days=7,count=5)]
    result=post(client,path+'/preview',{'payload':json.dumps(value)},path)
    assert result.status_code==200,result.text
    html=result.json()['html']
    assert title in html and 'Added 1 days ago' in html
    assert html.count('src="data:image/png;base64,')==5 and 'height="120"' in html
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200


@pytest.mark.parametrize('media,native',[('movie','Movie'),('show','Series')])
def test_recent_catalogue_filters_dates_removed_and_personal_access(client,fake,monkeypatch,media,native):
    setup(client);monkeypatch.setattr(music,'server_id',lambda *a:'server-1')
    now=datetime.now(timezone.utc);calls=[]
    def row(ident,days,**extra):return dict(server_id='server-1',server_type='emby',media_type=media,rating_key=ident,title=ident,added_at=(now-timedelta(days=days)).isoformat(),**extra)
    pages=[{'data':[row('future',-1),row('removed',1,removed_at=now.isoformat()),row('blocked',1),row('wrong-type',1),row('allowed',2)],'meta':{'nextCursor':'next'}},{'data':[row('allowed',2),row('other',3),row('old',8)],'meta':{}}]
    def read(c,m,path,params):
        assert path=='api/v2/public/recently-added' and params['media_type']==media and params['server_id']=='server-1'
        calls.append(dict(params));return pages.pop(0)
    monkeypatch.setattr(music,'api_request',read)
    def request(m,path,**kwargs):
        ident=path.rsplit('/',1)[1]
        if ident=='blocked':return {}
        return {'Id':ident,'Type':'Episode' if ident=='wrong-type' else native,'Name':ident}
    monkeypatch.setattr(fake,'request',request,raising=False)
    with SessionLocal() as db:
        result=music.recently_added_library_items(db,SimpleNamespace(emby_id='personal-1'),object(),now-timedelta(days=7),media,10,now)
    assert [r['title'] for r in result]==['allowed','other']
    assert calls[1]['cursor']=='next' and all(r['server_id']=='server-1' for r in result)


@pytest.mark.parametrize('bad', [{'server_id':'wrong'},{'media_type':'episode'},{'server_type':'plex'}])
def test_recent_catalogue_rejects_mismatched_contract(client,monkeypatch,bad):
    setup(client);monkeypatch.setattr(music,'server_id',lambda *a:'server-1')
    row=dict(server_id='server-1',server_type='emby',media_type='show',rating_key='1',title='Show',added_at=datetime.now(timezone.utc).isoformat());row.update(bad)
    monkeypatch.setattr(music,'api_request',lambda *a,**k:{'data':[row],'meta':{}})
    with SessionLocal() as db:
        with pytest.raises(SyncError):music.recently_added_library_items(db,None,object(),datetime.now(timezone.utc)-timedelta(days=7),'show')


def test_recent_personal_catalogue_is_independent_of_statistics_opt_out(client,fake,monkeypatch):
    from sqlalchemy import select
    from app.models import User,LibraryPreference
    setup(client);monkeypatch.setattr(newsletters.tracearr,'configured',lambda db:True)
    monkeypatch.setattr(newsletters,'live_data',lambda *a:{'items':[{'title':'Accessible addition'}]})
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        pref=db.get(LibraryPreference,user.id)
        if not pref:pref=LibraryPreference(user_id=user.id);db.add(pref)
        pref.statistics=False;db.commit()
        block=dict(kind='recent_movies',scope='user',days=7,count=5)
        assert newsletters.cached_live_data(db,user,block,{})['items'][0]['title']=='Accessible addition'
        fake.disabled=True
        with pytest.raises(SyncError,match='identity_mismatch'):newsletters.cached_live_data(db,user,block,{})


def test_preview_frame_loader_regressions():
    import subprocess
    subprocess.run(['node','scripts/test_newsletter_preview.cjs'],check=True)


@pytest.mark.parametrize('kind,native',[('recent_movies','Movie'),('recent_shows','Series')])
def test_recent_artwork_uses_matching_native_type_and_portrait_size(client,fake,monkeypatch,kind,native):
    from app import newsletter_artwork as artwork
    from test_icon_uploads import png
    setup(client);seen=[]
    monkeypatch.setattr(fake,'request',lambda *a,**k:{'Id':'item-1','Type':native,'Name':'New item'},raising=False)
    def cover(db,ident,**kwargs):
        seen.append((ident,kwargs['width'],kwargs['height']));return png(),'image/png'
    monkeypatch.setattr(artwork,'fetch_primary',cover)
    with SessionLocal() as db:
        value=artwork.Artwork(db).cover({'title':'New item','item_id':'item-1'},kind,SimpleNamespace(id=12,emby_id='native-12'))
    assert value.startswith('data:image/png;base64,') and seen==[('item-1',120,180)]
