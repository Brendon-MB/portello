"""Reusable newsletter templates and previews. This prototype never queues or sends mail."""
import json,re,secrets,time
from collections import Counter
from datetime import datetime,timezone,timedelta
from html import escape
from fastapi import APIRouter,Request,Depends,HTTPException
from sqlalchemy import select,update,delete
from .main import form,require_admin,render,redirect,templates
from .models import Config,User
from .mailer import config
from .rich_mail import clean
from .security import url_ok
from .integrations import SyncError,request as api_request
from . import tracearr

router=APIRouter()
PREFIX='newsletter:'
TYPES={'admin':'Admin News','viewing':'Media News'}
BLOCKS={'heading':'Heading','text':'Text','image':'Image / Logo','button':'Button','divider':'Divider','spacer':'Spacing','summary':'Viewing Summary','movies':'Most Popular Movies','series':'Most Watched Series','albums':'Recently Added Albums','artists':'Most Played Artists'}
DATA={'summary','movies','series','albums','artists'}


def blank(kind):
    blocks=[{'id':'heading','kind':'heading','title':'News from {app_name}' if kind=='admin' else 'Your viewing round-up'}, {'id':'welcome','kind':'text','body':'<p>Hello {username},</p><p>Here is the latest from your media network.</p>'}]
    if kind=='viewing':
        blocks += [{'id':'summary','kind':'summary','title':'Your week in viewing','scope':'user','days':7,'count':5},{'id':'movies','kind':'movies','title':'Most popular movies','scope':'overall','days':30,'count':5},{'id':'series','kind':'series','title':'Your most watched series','scope':'user','days':7,'count':5}]
    return {'kind':kind,'title':TYPES[kind],'subject':'News from {app_name}' if kind=='admin' else 'Your viewing round-up from {app_name}','blocks':blocks,'version':0}


def validate(db,value):
    if not isinstance(value,dict) or not isinstance(value.get('kind'),str) or value['kind'] not in TYPES:raise ValueError('Invalid newsletter type')
    result={k:str(value.get(k,'')).strip() for k in ('title','subject')}
    if any(not result[k] or len(result[k])>200 or any(ord(c)<32 for c in result[k]) for k in result):raise ValueError('Enter a title and subject within 200 characters')
    result['kind']=value['kind'];items=value.get('blocks')
    if not isinstance(items,list) or len(items)>30:raise ValueError('A newsletter supports up to 30 blocks')
    blocks=[];ids=set();data_count=0
    for item in items:
        if not isinstance(item,dict):raise ValueError('Invalid newsletter block')
        ident=item.get('id');kind=item.get('kind')
        if not isinstance(ident,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,60}',ident) or ident in ids or not isinstance(kind,str) or kind not in BLOCKS:raise ValueError('Invalid newsletter block')
        ids.add(ident);b={'id':ident,'kind':kind,'title':str(item.get('title',''))[:200]}
        if kind in DATA:
            data_count+=1
            if result['kind']!='viewing' or data_count>6:raise ValueError('Viewing round-ups support up to six data blocks')
            b.update(scope=item.get('scope','user'),days=item.get('days',7),count=item.get('count',5))
            if b['scope'] not in ('user','overall') or type(b['days']) is not int or b['days'] not in (7,30) or type(b['count']) is not int or b['count'] not in (5,10):raise ValueError('Invalid data-block settings')
        if kind=='artists':
            from .music_activity import validate_exclusions,DEFAULT_EXCLUSIONS
            b['exclude_compilations']=item.get('exclude_compilations',True)
            if type(b['exclude_compilations']) is not bool:raise ValueError('Invalid compilation exclusion')
            b['excluded_artists']=validate_exclusions(item.get('excluded_artists',DEFAULT_EXCLUSIONS))
        if kind=='text':b['body']=clean(str(item.get('body',''))[:10000])
        if kind in ('image','button'):
            b['align']=item.get('align','center')
            if b['align'] not in ('left','center','right'):raise ValueError('Invalid alignment')
            if kind=='image':
                from .image_sources import require_image
                b['url']=require_image(str(item.get('url','')),db,optional=True)
                width=item.get('width',200)
                if type(width) is not int or not 40<=width<=600:raise ValueError('Image width must be 40–600 pixels')
                b['width']=width
            else:b['url']=url_ok(str(item.get('url','')),optional=True)
        if kind=='spacer':
            b['height']=item.get('height',24)
            if type(b['height']) is not int or not 4<=b['height']<=100:raise ValueError('Invalid spacing')
        blocks.append(b)
    result['blocks']=blocks
    return result


def load(db,ident):
    if not re.fullmatch(r'[a-f0-9]{16}',ident):raise HTTPException(404,'Newsletter not found')
    row=db.get(Config,PREFIX+ident)
    if not row:raise HTTPException(404,'Newsletter not found')
    return row,json.loads(row.value)


@router.get('/admin/newsletters')
def index(request:Request):
    require_admin(request);kind=request.query_params.get('kind','')
    if kind and kind not in TYPES:raise HTTPException(400,'Invalid newsletter type')
    saved=[]
    for row in request.state.db.scalars(select(Config).where(Config.key.startswith(PREFIX))):
        value=json.loads(row.value)
        if not kind or value['kind']==kind:saved.append(dict(value,id=row.key[len(PREFIX):]))
    return render(request,'newsletters.html',newsletters=sorted(saved,key=lambda x:x['title'].lower()),newsletter_types=TYPES,newsletter_kind=kind)


@router.post('/admin/newsletters/create')
def create(request:Request,data=Depends(form)):
    require_admin(request);kind=data.get('kind')
    if kind not in TYPES:raise ValueError('Choose a newsletter type')
    ident=secrets.token_hex(8);value=blank(kind)
    request.state.db.add(Config(key=PREFIX+ident,value=json.dumps(value)));request.state.db.commit()
    request.state.audit_action='newsletter.create';request.state.audit_detail='Newsletter: '+value['title']
    return redirect('/admin/newsletters/'+ident)


@router.get('/admin/newsletters/{ident}')
def editor(request:Request,ident:str):
    require_admin(request);_,value=load(request.state.db,ident)
    users=list(request.state.db.scalars(select(User).where(User.active.is_(True),User.emby_id.is_not(None)).order_by(User.name)))
    return render(request,'newsletter_editor.html',newsletter=dict(value,id=ident),newsletter_blocks={k:v for k,v in BLOCKS.items() if value['kind']=='viewing' or k not in DATA},newsletter_users=users,newsletter_kind=value['kind'])


def decode(data):
    try:return json.loads(data.get('payload','{}'))
    except (TypeError,ValueError):raise ValueError('Invalid newsletter content')


@router.post('/admin/newsletters/{ident}/save')
def save(request:Request,ident:str,data=Depends(form)):
    require_admin(request);db=request.state.db;row,old=load(db,ident);value=validate(db,decode(data))
    if value['kind']!=old['kind']:raise ValueError('Newsletter type cannot change')
    if str(old['version'])!=data.get('version'):raise HTTPException(409,'This newsletter changed. Reload before saving.')
    value['version']=old['version']+1
    changed=db.execute(update(Config).where(Config.key==row.key,Config.value==row.value).values(value=json.dumps(value)))
    if changed.rowcount!=1:db.rollback();raise HTTPException(409,'This newsletter changed. Reload before saving.')
    db.commit();request.state.audit_action='newsletter.save';request.state.audit_detail='Newsletter template: '+value['title']+'; '+str(len(value['blocks']))+' blocks'
    return {'version':value['version']}



@router.post('/admin/newsletters/{ident}/delete')
def delete_template(request:Request,ident:str,data=Depends(form)):
    require_admin(request);db=request.state.db;row,value=load(db,ident)
    if str(value['version'])!=data.get('version'):
        raise HTTPException(409,'This newsletter changed. Reload before deleting.')
    removed=db.execute(delete(Config).where(Config.key==row.key,Config.value==row.value))
    if removed.rowcount!=1:
        db.rollback();raise HTTPException(409,'This newsletter changed. Reload before deleting.')
    db.commit();request.state.audit_action='newsletter.delete'
    request.state.audit_detail='Newsletter template: '+value['title']+'; ID: '+ident+'; type: '+value['kind']
    return redirect('/admin/newsletters')


def public_server(db,client):
    server=config(db,'tracearr_server_id')
    if server:return server
    from .connections import media_kind
    servers=[row.get('server_id') for row in tracearr.rows(client,'servers') if row.get('server_type')==media_kind(db) and not row.get('historical')]
    if len(servers)!=1 or not servers[0]:raise SyncError('Select the matching media server in Tracearr settings')
    return servers[0]


def top_media(client,server,kind,days,count):
    # Public /top-media uses the shelf's counted-play aggregates. Collect the
    # complete boundary tie so viewer/watch-time ties are not cut by API ID order.
    params={'server_id':server,'media_type':kind,'days':days,'sort':'plays','pageSize':1000}
    result=[];seen=set();deadline=time.monotonic()+20
    for _ in range(20):
        if time.monotonic()>deadline:raise SyncError('Ranking request timed out')
        page=api_request(client,'GET','api/v2/public/top-media',params=params)
        rows=page.get('data') if isinstance(page,dict) else None
        if not isinstance(rows,list) or any(not isinstance(r,dict) or not isinstance(r.get('title'),str) or any(type(r.get(k)) not in (int,float) or r[k]<0 for k in ('plays','unique_users','watch_time_ms')) for r in rows):raise SyncError('Unsupported Tracearr ranking response')
        meta=page.get('meta')
        if not isinstance(meta,dict):raise SyncError('Unsupported Tracearr ranking pagination')
        cursor=meta.get('nextCursor')
        if cursor is not None and not isinstance(cursor,str):raise SyncError('Unsupported Tracearr ranking cursor')
        result.extend(rows)
        cutoff=sorted((r['plays'] for r in result),reverse=True)[count-1] if len(result)>=count else None
        if not cursor or (cutoff is not None and rows and rows[-1]['plays']<cutoff):
            return sorted(result,key=lambda r:(-r['plays'],-r['unique_users'],-r['watch_time_ms'],r.get('media_id','')))[:count]
        if not rows or cursor in seen:raise SyncError('Invalid ranking pagination')
        seen.add(cursor);params['cursor']=cursor
    raise SyncError('Ranking tie exceeds preview limit')


def sample(block):
    if block['kind']=='summary':return {'metrics':[('Watch time','12 h 45 min'),('Plays','18'),('Active days','5')]}
    titles={'movies':['The Grand Budapest Hotel','Arrival','The Martian','Spirited Away','The Truman Show','Dune','WALL·E','Interstellar','Paddington','The Iron Giant'],'series':['Severance','The Expanse','Slow Horses','The Bear','Only Murders in the Building','Frasier','Silo','Dark','Ted Lasso','Foundation'],'artists':['Various Artists','Miles Davis','Fleetwood Mac','The Beatles','Daft Punk','Joni Mitchell','Talking Heads','Pink Floyd','Massive Attack','Kate Bush','Steely Dan','David Bowie'],'albums':['Kind of Blue','Rumours','Abbey Road','Discovery','Blue','Remain in Light','The Wall','Mezzanine','Hounds of Love','Aja']}[block['kind']]
    from .newsletter_artwork import sample_cover
    items=[{'title':title,'detail':('Added '+str(i//2+1)+' days ago') if block['kind']=='albums' else str(40-i*2)+(' track plays · Album artist' if block['kind']=='artists' else ' plays'),'cover':sample_cover(block['kind'],i)} for i,title in enumerate(titles)]
    if block['kind']=='artists':
        from .music_activity import filter_artists
        items=filter_artists(items,block.get('exclude_compilations',True),block.get('excluded_artists'))
    return {'items':items[:block['count']]}


def live_data(db,user,block,cache):
    if not tracearr.configured(db):raise SyncError('Configure Tracearr in Applications to load live activity')
    if block['kind'] in ('albums','artists'):
        from .music_activity import recently_added_albums,artist_history,filter_artists
        if block['scope']=='user' and not user:raise SyncError('Choose a preview recipient')
        personal=user if block['scope']=='user' else None
        if personal and block['kind']=='artists':
            from .widgets import preference
            if not preference(db,personal).statistics:raise SyncError('statistics_disabled')
        key=('music',block['kind'],personal.id if personal else 'overall',block['days'])
        if key not in cache:
            with tracearr.connection(db) as client:
                since=datetime.now(timezone.utc)-timedelta(days=block['days'])
                cache[key]={'items':recently_added_albums(db,personal,client,since,10)} if block['kind']=='albums' else artist_history(db,personal,client,since)
        result=cache[key]
        items=filter_artists(result['items'],block.get('exclude_compilations',True),block.get('excluded_artists')) if block['kind']=='artists' else result['items']
        return {'items':[dict(r) for r in items[:block['count']]],'mapping_missing':result.get('mapping_missing',0)}
    if block['scope']=='overall' and block['kind'] in ('movies','series'):
        key=('top',block['kind'],block['days'])
        if key not in cache:
            with tracearr.connection(db) as client:
                server=public_server(db,client)
                cache[key]=[dict(r,server_id=server) for r in top_media(client,server,'movie' if block['kind']=='movies' else 'show',block['days'],10)]
        return {'items':[{'title':r['title'],'detail':str(r['plays'])+' plays · '+str(r['unique_users'])+' viewers','media_id':r.get('media_id'),'server_id':r['server_id'],'year':r.get('year')} for r in cache[key][:block['count']]]}
    if block['scope']=='user':
        if not user:raise SyncError('Choose a preview recipient for personal activity')
        from .widgets import preference
        if not preference(db,user).statistics:raise SyncError('This user has disabled activity statistics')
    key=('history',user.id if block['scope']=='user' else 'overall',block['days'])
    if key not in cache:
        start=(datetime.now(timezone.utc)-timedelta(days=block['days'])).isoformat()
        with tracearr.connection(db) as client:
            if block['scope']=='user':cache[key]=tracearr.history(db,user,client,{'since':start})
            else:
                server=public_server(db,client)
                values=tracearr.rows(client,'history',{'since':start,'server_id':server})
                if any(row.get('server_id')!=server or type(row.get('duration_ms',0)) not in (int,float) for row in values):raise SyncError('Invalid server activity response')
                cache[key]=values
    rows=cache[key]
    if block['kind']=='summary':
        minutes=int(sum(max(0,r.get('duration_ms') or 0) for r in rows)/60000)
        return {'metrics':[('Watch time',str(minutes//60)+' h '+str(minutes%60)+' min'),('Plays',str(len(rows))),('Active days',str(len({str(r.get('started_at',''))[:10] for r in rows})))]}
    counts=Counter()
    for row in rows:
        title=row.get('show_title') if block['kind']=='series' else row.get('title') if row.get('media_type')=='movie' else None
        if title:counts[title]+=max(0,row.get('duration_ms') or 0) if block['kind']=='series' else 1
    items=[]
    for title,amount in counts.most_common(block['count']):
        related=[r for r in rows if (r.get('show_title') if block['kind']=='series' else r.get('title'))==title]
        identity_key='grandparent_rating_key' if block['kind']=='series' else 'rating_key'
        ids={str(r[identity_key]) for r in related if r.get(identity_key)}
        items.append({'title':title,'detail':str(int(amount/60000))+' min watched' if block['kind']=='series' else str(amount)+' plays',
                      'item_id':next(iter(ids)) if len(ids)==1 else None})
    return {'items':items}


@router.post('/admin/newsletters/{ident}/preview')
def preview(request:Request,ident:str,data=Depends(form)):
    require_admin(request);db=request.state.db;_,old=load(db,ident);value=validate(db,decode(data))
    if value['kind']!=old['kind']:raise ValueError('Invalid newsletter type')
    mode=data.get('mode','sample')
    if mode not in ('sample','live'):raise ValueError('Invalid preview mode')
    uid=data.get('user_id','')
    user=db.get(User,int(uid)) if str(uid).isdigit() else None
    if uid and (not user or not user.active or not user.emby_id):raise ValueError('Choose an active media user')
    name=user.name if user else 'Alex';app_name=config(db,'app_name','Portello');blocks=[];cache={};warnings=[]
    from .newsletter_artwork import Artwork
    artwork=Artwork(db)
    from .variables import substitute as render_variables
    def substitute(text):return render_variables(text,{'username':name,'app_name':app_name},strict=False)
    for block in value['blocks']:
        item=dict(block);item['title']=substitute(item['title'])
        if item['kind']=='text':item['body']=clean(render_variables(item['body'],{'username':escape(name),'app_name':escape(app_name)},strict=False))
        if item['kind'] in DATA:
            item['caption']=('Personal activity' if item['scope']=='user' else 'Overall server activity')+' · Last '+str(item['days'])+' days'
            if item['kind']=='albums':item['caption']=('Recipient’s accessible library' if item['scope']=='user' else 'Overall server library')+' · Added in the last '+str(item['days'])+' days'
            elif item['kind']=='artists':item['caption']+=' · Album artist · Derived from track history'
            if item['scope']=='overall' and item['kind'] in ('movies','series'):item['caption']+=' · Tracearr plays, then viewers and watch time'
            elif item['scope']=='user' and item['kind']=='series':item['caption']+=' · Ranked by watch time'
            try:
                item.update(sample(item) if mode=='sample' else live_data(db,user,item,cache))
                if item.get('mapping_missing'):warnings.append('Some track plays lack an active album-artist mapping and were omitted.')
                if mode=='live' and item.get('items'):
                    for ranked in item['items']:
                        ranked['cover']=artwork.cover(ranked,item['kind'],user if item['scope']=='user' else None)
                    if any(not ranked['cover'] for ranked in item['items']):
                        warnings.append('Some covers are unavailable; those entries show an artwork placeholder.')
            except (SyncError,ValueError,TypeError,KeyError):
                message='Live data unavailable for this block. Check Tracearr configuration, API support and recipient mapping.'
                item['error']=message;warnings.append(message)
        blocks.append(item)
    html=templates.env.get_template('newsletter_document.html').render(blocks=blocks,subject=substitute(value['subject']),sample=mode=='sample')
    return {'html':html,'warnings':list(dict.fromkeys(warnings)),'mode':mode,'recipient':name}
