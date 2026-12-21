from contextlib import contextmanager
from types import SimpleNamespace
from threading import Barrier,Lock,get_ident
import json
import time
import pytest
from sqlalchemy import select
from app import main,newsletters,newsletter_artwork as artwork
from app.db import SessionLocal
from app.models import User,PortalCache,LibraryPreference
from app.integrations import SyncError
from test_icon_uploads import png
from test_portal import setup,post
from test_newsletters import create


def test_overall_movie_uses_supported_emby_query_and_canonical_copy_identity(client,fake,monkeypatch):
    setup(client)
    @contextmanager
    def connection(db):yield object()
    monkeypatch.setattr(newsletters.tracearr,'connection',connection)
    monkeypatch.setattr(artwork,'api_request',lambda *a,**kw:{'id':'canonical-new','merged_ids':['canonical-old'],'availability':[{'server_id':'server-1','server_type':'emby','rating_key':'movie-1','removed_at':None}]})
    seen=[]
    def metadata(method,path,**kwargs):
        seen.append((method,path,kwargs['params']))
        assert path=='/Items' and kwargs['params']['Ids']=='movie-1'
        return {'Items':[{'Id':'movie-1','Type':'Movie','Name':'A localised movie title','ProductionYear':2025}]}
    monkeypatch.setattr(fake,'request',metadata,raising=False)
    monkeypatch.setattr(artwork,'fetch_primary',lambda *a,**kw:(png(),'image/png'))
    with SessionLocal() as db:
        cover=artwork.Artwork(db).cover({'title':'Canonical title','year':2026,'media_id':'canonical-old','server_id':'server-1'},'movies')
        assert cover.startswith('data:image/png;base64,')
    assert seen==[('GET','/Items',{'Ids':'movie-1','IncludeItemTypes':'Movie','Limit':2})]


def test_later_cover_is_not_lost_after_twenty_seconds(client,fake,monkeypatch):
    setup(client)
    def metadata(method,path,**kwargs):
        ident=path.rsplit('/',1)[-1]
        return {'Id':ident,'Type':'Movie' if ident=='movie' else 'Series','Name':ident}
    monkeypatch.setattr(fake,'request',metadata,raising=False)
    monkeypatch.setattr(artwork,'fetch_primary',lambda *a,**kw:(png(),'image/png'))
    with SessionLocal() as db,monkeypatch.context() as scoped:
        clock=[0];scoped.setattr(time,'monotonic',lambda:clock[0])
        helper=artwork.Artwork(db);user=SimpleNamespace(id=1,emby_id='native-1')
        assert helper.cover({'title':'movie','item_id':'movie'},'movies',user)
        clock[0]=25
        assert helper.cover({'title':'series','item_id':'series'},'series',user)


def test_cover_pool_runs_independently_and_reuses_duplicate_entries(client,monkeypatch):
    setup(client);barrier=Barrier(4,timeout=5);lock=Lock();seen=[]
    def cover(worker,item,kind,user=None):
        with lock:seen.append((get_ident(),id(worker.db),item['title']))
        barrier.wait();worker.used=10;return 'cover-'+item['title']
    monkeypatch.setattr(artwork.Artwork,'cover',cover)
    blocks=[{'kind':'movies','scope':'overall','items':[{'title':'a','item_id':'a'},{'title':'b','item_id':'b'}]},
            {'kind':'series','scope':'overall','items':[{'title':'c','item_id':'c'},{'title':'d','item_id':'d'}]},
            {'kind':'movies','scope':'overall','items':[{'title':'a','item_id':'a'}]}]
    with SessionLocal() as db:
        assert not artwork.Artwork(db).populate(blocks)
    assert len(seen)==4 and len({row[0] for row in seen})==4 and len({row[1] for row in seen})==4
    assert [item['cover'] for block in blocks for item in block['items']]==['cover-a','cover-b','cover-c','cover-d','cover-a']


def test_tracearr_artwork_outage_does_not_cancel_personal_series_covers(client,monkeypatch):
    setup(client)
    def cover(worker,item,kind,user=None):
        if item.get('media_id'):worker.failure='tracearr_unavailable';return ''
        return 'personal-series-cover'
    monkeypatch.setattr(artwork.Artwork,'cover',cover)
    blocks=[{'kind':'movies','scope':'overall','items':[{'title':'Movie','media_id':'canonical'}]}, {'kind':'series','scope':'user','items':[{'title':'Series','item_id':'native'}]}]
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        assert artwork.Artwork(db).populate(blocks,user)
    assert blocks[0]['items'][0]['cover']=='' and blocks[1]['items'][0]['cover']=='personal-series-cover'


def test_live_cache_reuses_recent_data_and_labels_transport_outage_fallback(client,monkeypatch):
    setup(client);calls=[]
    monkeypatch.setattr(newsletters.tracearr,'configured',lambda db:True)
    def live(db,user,block,cache):calls.append(1);return {'items':[{'title':'Actual movie','detail':'3 plays'}]}
    monkeypatch.setattr(newsletters,'live_data',live)
    block=dict(kind='movies',scope='overall',days=30,count=5)
    with SessionLocal() as db:
        first=newsletters.cached_live_data(db,None,block,{})
        assert newsletters.cached_live_data(db,None,{**block,'title':'Different label'},{})==first and len(calls)==1
        row=db.scalar(select(PortalCache));row.checked_at=int(time.time())-61;db.commit()
        monkeypatch.setattr(newsletters,'live_data',lambda *a:(_ for _ in ()).throw(SyncError('unavailable')))
        stale=newsletters.cached_live_data(db,None,block,{})
        assert stale['items']==first['items'] and 'last successful live data' in stale['warning']
        row.checked_at=int(time.time())-601;db.commit()
        with pytest.raises(SyncError):newsletters.cached_live_data(db,None,block,{})


@pytest.mark.parametrize('code',['authentication','identity_mismatch','statistics_disabled','api_contract'])
def test_cache_never_falls_back_after_auth_identity_or_consent_failure(client,monkeypatch,code):
    setup(client);monkeypatch.setattr(newsletters.tracearr,'configured',lambda db:True)
    monkeypatch.setattr(newsletters,'live_data',lambda *a:{'items':[{'title':'Earlier data'}]})
    block=dict(kind='movies',scope='overall',days=30,count=5)
    with SessionLocal() as db:
        newsletters.cached_live_data(db,None,block,{})
        row=db.scalar(select(PortalCache));row.checked_at=int(time.time())-61;db.commit()
        monkeypatch.setattr(newsletters,'live_data',lambda *a:(_ for _ in ()).throw(SyncError(code)))
        with pytest.raises(SyncError,match=code):newsletters.cached_live_data(db,None,block,{})


def test_private_cache_rechecks_statistics_consent_and_native_permissions(client,fake,monkeypatch):
    setup(client);calls=[];monkeypatch.setattr(newsletters.tracearr,'configured',lambda db:True)
    def live(*a):calls.append(1);return {'items':[{'title':'Private series'}]}
    monkeypatch.setattr(newsletters,'live_data',live)
    block=dict(kind='series',scope='user',days=7,count=5)
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.emby_id=='user-1'))
        newsletters.cached_live_data(db,user,block,{})
        pref=db.get(LibraryPreference,user.id)
        if not pref:pref=LibraryPreference(user_id=user.id);db.add(pref)
        pref.statistics=False;db.commit()
        with pytest.raises(SyncError,match='statistics_disabled'):newsletters.cached_live_data(db,user,block,{})
        pref.statistics=True;db.commit();fake.disabled=True
        with pytest.raises(SyncError,match='identity_mismatch'):newsletters.cached_live_data(db,user,block,{})
    assert len(calls)==1


def test_one_live_block_failure_keeps_other_live_content_and_identifies_the_block(client,monkeypatch):
    setup(client);path,value=create(client,'viewing')
    value['blocks']=[dict(id='movies',kind='movies',title='Movies',scope='overall',days=30,count=5),dict(id='series',kind='series',title='Series',scope='overall',days=30,count=5)]
    def live(db,user,block,cache):
        if block['kind']=='movies':raise SyncError('unavailable')
        return {'items':[{'title':'Series that loaded','detail':'2 plays'}]}
    monkeypatch.setattr(newsletters,'cached_live_data',live)
    monkeypatch.setattr(artwork.Artwork,'populate',lambda *a:False)
    result=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'live'},path)
    assert result.status_code==200
    data=result.json()
    assert 'Series that loaded' in data['html'] and any('Most Popular Movies' in warning and 'timed out' in warning for warning in data['warnings'])
    assert 'SAMPLE DATA' not in data['html'] and 'The Grand Budapest Hotel' not in data['html']


def test_outdated_preview_responses_cannot_replace_newer_content_or_recipient_selection():
    import subprocess
    from pathlib import Path
    source=Path('app/static/newsletters.js').read_text()
    helper=source[source.index(' function previewCurrent('):source.index(' function view(preview)')]
    helper=next(line for line in source.splitlines() if line.strip().startswith('const previewMode='))+'\n'+helper
    program="""
const assert=require('node:assert/strict');let content='original';
const settings={'#newsletter-mode':{value:'live'},'#newsletter-user':{value:'1'}};
const snapshot=()=>content,root={isConnected:true,querySelector:id=>settings[id]};
"""+helper+"""
const saved={content:'original',mode:'live',user:'1'};
assert.equal(previewCurrent(saved),true);
content='edited';assert.equal(previewCurrent(saved),false);content='original';
settings['#newsletter-user'].value='2';assert.equal(previewCurrent(saved),false);settings['#newsletter-user'].value='1';
settings['#newsletter-mode'].value='sample';assert.equal(previewCurrent(saved),false);settings['#newsletter-mode'].value='live';
root.isConnected=false;assert.equal(previewCurrent(saved),false);
"""
    subprocess.run(['node','-e',program],check=True)


def test_one_failed_cover_does_not_cancel_other_queued_images(client,monkeypatch):
    setup(client)
    def cover(worker,item,kind,user=None):
        if item['title']=='bad':worker.failure='media_unavailable';return ''
        return 'cover-'+item['title']
    monkeypatch.setattr(artwork.Artwork,'cover',cover)
    blocks=[{'kind':'movies','scope':'overall','items':[{'title':name,'item_id':name} for name in ['bad','one','two','three','four','five']]}]
    with SessionLocal() as db:assert artwork.Artwork(db).populate(blocks)
    assert [item['cover'] for item in blocks[0]['items']]==['','cover-one','cover-two','cover-three','cover-four','cover-five']
