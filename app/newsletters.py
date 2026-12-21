"""Fixed newsletter drafts, language variants and previews."""
import json,re,time
from collections import Counter
from datetime import datetime,timezone,timedelta
from html import escape
from fastapi import APIRouter,Request,Depends,HTTPException
from sqlalchemy import select,update
from sqlalchemy.dialects.sqlite import insert
from .main import form,require_admin,render,redirect,templates
from .models import Config,User,PortalCache,LibraryPreference
from .mailer import config
from .rich_mail import clean
from .security import url_ok,digest
from .integrations import SyncError,request as api_request
from .emby import EmbyError
from . import tracearr,i18n

router=APIRouter()
PREFIX='newsletter:'
TYPES={'admin':'Administrator','viewing':'Viewing Roundup (7 days)','viewing_30':'Viewing Roundup (30 days)','recent':'Recently Added (7 days)','recent_30':'Recently Added (30 days)'}
KINDS={'admin','viewing','recent'}

def template_kind(ident):return ident.removesuffix('_30')

def apply_period(value,ident):
    value['title']=TYPES[ident]
    if ident!='admin':
        base='Your viewing round-up from {app_name}' if ident.startswith('viewing') else 'Recently added to {app_name}'
        if value['subject'] in (base,base+' (7 days)',base+' (30 days)'):value['subject']=base+(' (30 days)' if ident.endswith('_30') else ' (7 days)')
    for block in value['blocks']:
        if block['kind'] in DATA:
            block['days']=30 if ident.endswith('_30') else 7
            if block.get('title') in ('Your week in viewing','Your last 7 days in viewing','Your last 30 days in viewing'):block['title']='Your last '+str(block['days'])+' days in viewing'
    return value
BLOCKS={'heading':'Heading','text':'Text','image':'Image','logo':'Logo','button':'Button','divider':'Divider','spacer':'Spacing','summary':'Viewing Summary','movies':'Most Popular Movies','series':'Most Watched Shows','albums':'Recently Added Albums','artists':'Most Played Artists','recent_movies':'Recently Added Movies','recent_shows':'Recently Added Shows'}
VIEWING_DATA={'summary','series','movies','artists'}
RECENT_DATA={'albums','recent_movies','recent_shows'}
DATA=VIEWING_DATA|RECENT_DATA

def available_blocks(kind):
    allowed=VIEWING_DATA if kind=='viewing' else RECENT_DATA if kind=='recent' else set()
    return {key:label for key,label in BLOCKS.items() if key not in DATA or key in allowed}


def blank(ident):
    kind=template_kind(ident)
    blocks=[{'id':'heading','kind':'heading','title':'News from {app_name}' if kind=='admin' else 'Your viewing round-up'}, {'id':'welcome','kind':'text','body':'<p>Hello {username},</p><p>Here is the latest from your media network.</p>'}]
    if kind=='viewing':
        blocks += [{'id':'summary','kind':'summary','title':'Your week in viewing','scope':'user','days':7,'count':5},{'id':'movies','kind':'movies','title':'Most popular movies','scope':'overall','days':30,'count':5},{'id':'series','kind':'series','title':'Your most watched series','scope':'user','days':7,'count':5}]
    if kind=='recent':
        blocks[0]['title']='Recently added to {app_name}'
        blocks.append({'id':'albums','kind':'albums','title':'Recently Added Albums','scope':'overall','days':30,'count':5})
    return apply_period({'kind':kind,'title':TYPES[ident],'subject':'News from {app_name}' if kind=='admin' else 'Recently added to {app_name}' if kind=='recent' else 'Your viewing round-up from {app_name}','blocks':blocks,'version':0},ident)


def site_logo(db):
    """Resolve the same configured logo/default used by the email editor."""
    from .settings import settings
    from .themes import load,logo_url
    from .image_sources import require_image
    source=config(db,'logo_url') or config(db,'logo_url_light')
    if not source and config(db,'app_name',settings.app_name)=='Portello':source=logo_url(load(db)['preset'])
    return require_image(source or '',db,optional=True)


def validate(db,value,legacy_blocks=()):
    if not isinstance(value,dict) or not isinstance(value.get('kind'),str) or value['kind'] not in KINDS:raise ValueError('Invalid newsletter type')
    result={k:str(value.get(k,'')).strip() for k in ('title','subject')}
    if any(not result[k] or len(result[k])>200 or any(ord(c)<32 for c in result[k]) for k in result):raise ValueError('Enter a title and subject within 200 characters')
    result['kind']=value['kind'];items=value.get('blocks')
    if not isinstance(items,list) or len(items)>30:raise ValueError('A newsletter supports up to 30 blocks')
    blocks=[];ids=set();data_count=0
    for item in items:
        if not isinstance(item,dict):raise ValueError('Invalid newsletter block')
        ident=item.get('id');kind=item.get('kind')
        if not isinstance(ident,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,60}',ident) or ident in ids or not isinstance(kind,str) or kind not in BLOCKS:raise ValueError('Invalid newsletter block')
        if kind not in available_blocks(result['kind']) and (ident,kind) not in legacy_blocks:raise ValueError('This data block is not available for this newsletter template')
        ids.add(ident);b={'id':ident,'kind':kind,'title':str(item.get('title',''))[:200]}
        if kind in DATA:
            data_count+=1
            if result['kind']=='admin' or data_count>6:raise ValueError('Viewing round-ups support up to six data blocks')
            b.update(scope=item.get('scope','user'),days=item.get('days',7),count=item.get('count',5))
            if b['scope'] not in ('user','overall') or type(b['days']) is not int or b['days'] not in (7,30) or type(b['count']) is not int or b['count'] not in (5,10):raise ValueError('Invalid data-block settings')
        if kind=='artists':
            from .music_activity import validate_exclusions,DEFAULT_EXCLUSIONS
            b['exclude_compilations']=item.get('exclude_compilations',True)
            if type(b['exclude_compilations']) is not bool:raise ValueError('Invalid compilation exclusion')
            b['excluded_artists']=validate_exclusions(item.get('excluded_artists',DEFAULT_EXCLUSIONS))
        if kind in ('text','heading'):
            b['body']=clean(str(item.get('body',escape(b['title']) if kind=='heading' else ''))[:10000])
        if kind in ('text','heading','button'):
            b['text_color']=str(item.get('text_color','#ffffff' if kind=='button' else '#222222'))
            if not re.fullmatch(r'#[0-9a-fA-F]{6}',b['text_color']):raise ValueError('Invalid text color')
        if kind in ('text','heading','button'):
            b['background_color']=str(item.get('background_color','#167cdb' if kind=='button' else 'transparent'))
            if not (kind!='button' and b['background_color']=='transparent') and not re.fullmatch(r'#[0-9a-fA-F]{6}',b['background_color']):raise ValueError('Invalid background color')
        if kind in ('text','heading'):
            b['align']=item.get('align','left')
            if b['align'] not in ('left','center','right'):raise ValueError('Invalid alignment')
        if kind in ('image','logo','button'):
            b['align']=item.get('align','center')
            if b['align'] not in ('left','center','right'):raise ValueError('Invalid alignment')
            if kind in ('image','logo'):
                from .image_sources import require_image
                b['url']=site_logo(db) if kind=='logo' else require_image(str(item.get('url','')),db,optional=True)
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


def edit_language(db,value=None):
    locale=value or i18n.default_language(db)
    if locale not in i18n.languages(db):raise ValueError('Invalid language')
    return locale


def storage_key(ident,locale='en'):
    return PREFIX+ident+(':'+locale if locale!='en' else '')


def load(db,ident,locale='en'):
    if ident not in TYPES:raise HTTPException(404,'Newsletter not found')
    row=db.get(Config,storage_key(ident,locale))
    if row:return row,apply_period(json.loads(row.value),ident)
    source=template_kind(ident)
    base=db.get(Config,storage_key(source,locale)) if source!=ident else None
    if base is None and locale!='en':base=db.get(Config,PREFIX+ident) or db.get(Config,PREFIX+source)
    value=json.loads(base.value) if base else blank(ident)
    # An unsaved language starts from English but has its own revision history.
    value['version']=0
    return None,apply_period(value,ident)


@router.get('/admin/newsletters')
def index(request:Request):
    require_admin(request)
    kind=request.query_params.get('kind','')
    if kind:
        from urllib.parse import urlencode
        locale=edit_language(request.state.db,request.query_params.get('mail_locale'))
        if kind=='new_season':return redirect('/admin/mail-editor?'+urlencode({'purpose':'new_season','mail_locale':locale}))
        if kind not in TYPES:raise HTTPException(400,'Invalid newsletter type')
        suffix='?'+urlencode({'mail_locale':locale}) if request.query_params.get('mail_locale') else ''
        return redirect('/admin/newsletters/'+kind+suffix)
    from .newsletter_delivery import recent_runs
    return render(request,'newsletters.html',newsletter_types=TYPES,newsletter_runs=recent_runs(request.state.db))


@router.post('/admin/newsletters/create')
def create(request:Request,data=Depends(form)):
    require_admin(request)
    raise HTTPException(410,'Newsletters use fixed templates; additional templates cannot be created')


@router.get('/admin/newsletters/{ident}')
def editor(request:Request,ident:str):
    require_admin(request);locale=edit_language(request.state.db,request.query_params.get('mail_locale'));row,value=load(request.state.db,ident,locale)
    users=list(request.state.db.scalars(select(User).where(User.active.is_(True),User.emby_id.is_not(None)).order_by(User.name)))
    from .newsletter_delivery import editor_state
    publication,schedule=editor_state(request.state.db,ident,locale)
    return render(request,'newsletter_editor.html',newsletter=dict(value,id=ident,title=TYPES[ident]),newsletter_blocks=available_blocks(value['kind']),newsletter_users=users,newsletter_kind=value['kind'],newsletter_types={**TYPES,'new_season':'New Season Notification'},mail_languages=i18n.languages(request.state.db),edit_locale=locale,newsletter_fallback=locale!='en' and row is None,publication=publication,newsletter_schedule=schedule,published_value=json.loads(publication.content) if publication else None,newsletter_timezone=__import__('app.maintenance_notices',fromlist=['current_zone']).current_zone())


def decode(data):
    try:return json.loads(data.get('payload','{}'))
    except (TypeError,ValueError):raise ValueError('Invalid newsletter content')


@router.post('/admin/newsletters/{ident}/save')
def save(request:Request,ident:str,data=Depends(form)):
    require_admin(request);db=request.state.db;locale=edit_language(db,data.get('mail_locale'));row,old=load(db,ident,locale);value=validate(db,decode(data),legacy_blocks={(b['id'],b['kind']) for b in old['blocks']})
    if value['kind']!=old['kind']:raise ValueError('Newsletter type cannot change')
    if str(old['version'])!=data.get('version'):raise HTTPException(409,'This newsletter changed. Reload before saving.')
    apply_period(value,ident);value['version']=old['version']+1
    if row is None:
        changed=db.execute(insert(Config).values(key=storage_key(ident,locale),value=json.dumps(value)).on_conflict_do_nothing(index_elements=['key']))
    else:
        changed=db.execute(update(Config).where(Config.key==row.key,Config.value==row.value).values(value=json.dumps(value)))
    if changed.rowcount!=1:db.rollback();raise HTTPException(409,'This newsletter changed. Reload before saving.')
    db.commit();request.state.audit_action='newsletter.save';request.state.audit_detail='Newsletter template: '+value['title']+'; language: '+locale+'; '+str(len(value['blocks']))+' blocks'
    return {'version':value['version']}



@router.post('/admin/newsletters/{ident}/delete')
def delete_template(request:Request,ident:str,data=Depends(form)):
    require_admin(request);load(request.state.db,ident)
    raise HTTPException(405,'Fixed newsletter templates cannot be deleted')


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
    params={'server_id':server,'media_type':kind,'days':days,'sort':'plays','pageSize':100}
    result=[];seen=set();deadline=time.monotonic()+20
    for _ in range(20):
        if time.monotonic()>deadline:raise SyncError('Ranking request timed out')
        page=api_request(client,'GET','api/v2/public/top-media',params=params,timeout=15)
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
        seen.add(cursor);params['cursor']=cursor;params['pageSize']=1000
    raise SyncError('Ranking tie exceeds preview limit')


def sample(block):
    if block['kind']=='summary':return {'metrics':[('Watch time','12 h 45 min'),('Plays','18'),('Active days','5')]}
    sample_kind={'recent_movies':'movies','recent_shows':'series'}.get(block['kind'],block['kind'])
    titles={'movies':['The Grand Budapest Hotel','Arrival','The Martian','Spirited Away','The Truman Show','Dune','WALL·E','Interstellar','Paddington','The Iron Giant'],'series':['Severance','The Expanse','Slow Horses','The Bear','Only Murders in the Building','Frasier','Silo','Dark','Ted Lasso','Foundation'],'artists':['Various Artists','Miles Davis','Fleetwood Mac','The Beatles','Daft Punk','Joni Mitchell','Talking Heads','Pink Floyd','Massive Attack','Kate Bush','Steely Dan','David Bowie'],'albums':['Kind of Blue','Rumours','Abbey Road','Discovery','Blue','Remain in Light','The Wall','Mezzanine','Hounds of Love','Aja']}[sample_kind]
    from .newsletter_artwork import sample_cover
    items=[{'title':title,'detail':('Added '+str(i//2+1)+' days ago') if block['kind'] in RECENT_DATA else str(40-i*2)+(' track plays · Album artist' if block['kind']=='artists' else ' plays'),'cover':sample_cover(sample_kind,i)} for i,title in enumerate(titles)]
    if block['kind']=='artists':
        from .music_activity import filter_artists
        items=filter_artists(items,block.get('exclude_compilations',True),block.get('excluded_artists'))
    return {'items':items[:block['count']]}




def statistics_allowed(db,user):
    # Previewing must not create preference rows or hold a write lock while
    # waiting for Tracearr. Absence retains the established enabled default.
    preference=db.get(LibraryPreference,user.id)
    return preference is None or preference.statistics


def cached_live_data(db,user,block,cache):
    """Cache small live aggregates, scoped to current connections and permissions."""
    if not tracearr.configured(db):raise SyncError('configuration')
    policy=None;personal=user if block['scope']=='user' else None
    if block['scope']=='user':
        if not personal:raise SyncError('Choose a preview recipient for personal activity')
        if block['kind'] not in RECENT_DATA and not statistics_allowed(db,personal):raise SyncError('statistics_disabled')
        from .main import emby
        policy_key=('native-policy',personal.id)
        if policy_key not in cache:
            remote=emby.user(personal.emby_id)
            if not isinstance(remote,dict) or not isinstance(remote.get('Policy',{}),dict):raise SyncError('api_contract')
            cache[policy_key]=remote.get('Policy',{})
        policy=cache[policy_key]
        if policy.get('IsDisabled'):raise SyncError('identity_mismatch')
    settings={key:block.get(key) for key in ('kind','scope','days','count','exclude_compilations','excluded_artists')}
    key=digest(json.dumps(['newsletter-live-v1',tracearr.fingerprint(db),config(db,'media_server'),config(db,'emby_url'),config(db,'emby_api_key'),(personal.id,personal.emby_id,personal.version,personal.preferences_version) if personal else None,policy,settings],sort_keys=True))
    now=int(time.time());stored=db.get(PortalCache,key);previous=None
    if stored:
        try:previous=json.loads(stored.data)
        except (ValueError,TypeError):previous=None
        if not isinstance(previous,dict):previous=None
        if previous is not None and 0<=now-stored.checked_at<60:return previous
    try:result=live_data(db,user,block,cache)
    except SyncError as exc:
        # Never fall back after authentication, identity, consent or API-contract
        # failures. Older real data is allowed only for a brief transport outage.
        if previous is None or not 0<=now-stored.checked_at<600 or exc.code not in ('unavailable','remote_error','pagination_timeout','Ranking request timed out'):raise
        stamp=datetime.fromtimestamp(stored.checked_at,timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
        return {**previous,'warning':'Tracearr is temporarily unavailable. Showing the last successful live data from '+stamp+'.'}
    if not isinstance(result,dict):raise SyncError('api_contract')
    from sqlalchemy.dialects.sqlite import insert
    db.execute(insert(PortalCache).values(key=key,data=json.dumps(result),checked_at=now).on_conflict_do_update(index_elements=[PortalCache.key],set_={'data':json.dumps(result),'checked_at':now}))
    db.commit()
    if stored is not None:db.expire(stored)
    return result


def live_data(db,user,block,cache):
    if not tracearr.configured(db):raise SyncError('Configure Tracearr in Applications to load live activity')
    if block['kind'] in RECENT_DATA or block['kind']=='artists':
        from .music_activity import recently_added_albums,recently_added_library_items,artist_history,filter_artists
        if block['scope']=='user' and not user:raise SyncError('Choose a preview recipient')
        personal=user if block['scope']=='user' else None
        if personal and block['kind']=='artists':
            if block['kind'] not in RECENT_DATA and not statistics_allowed(db,personal):raise SyncError('statistics_disabled')
        key=('music',block['kind'],personal.id if personal else 'overall',block['days'])
        if key not in cache:
            with tracearr.connection(db) as client:
                since=datetime.now(timezone.utc)-timedelta(days=block['days'])
                if block['kind']=='artists':cache[key]=artist_history(db,personal,client,since)
                elif block['kind']=='albums':cache[key]={'items':recently_added_albums(db,personal,client,since,10)}
                else:cache[key]={'items':recently_added_library_items(db,personal,client,since,'movie' if block['kind']=='recent_movies' else 'show',10)}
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
        if not statistics_allowed(db,user):raise SyncError('This user has disabled activity statistics')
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
    require_admin(request);db=request.state.db;locale=edit_language(db,data.get('mail_locale'));_,old=load(db,ident,locale);value=validate(db,decode(data),legacy_blocks={(b['id'],b['kind']) for b in old['blocks']})
    if value['kind']!=old['kind']:raise ValueError('Invalid newsletter type')
    apply_period(value,ident)
    mode=data.get('mode','sample') if ident!='admin' else 'sample'
    if mode not in ('sample','live'):raise ValueError('Invalid preview mode')
    uid=data.get('user_id','')
    user=db.get(User,int(uid)) if str(uid).isdigit() else None
    if uid and (not user or not user.active or not user.emby_id):raise ValueError('Choose an active media user')
    result=render_message(db,value,mode,user,locale=locale)
    request.state.audit_action='newsletter.preview'
    request.state.audit_detail='Newsletter template: '+old['title']+'; language: '+locale+'; data: '+mode+'; '+str(len(value['blocks']))+' blocks'+('; warnings: '+' '.join(result['warnings']) if result['warnings'] else '')
    return result


@router.post('/admin/newsletters/{ident}/canvas')
def canvas(request:Request,ident:str,data=Depends(form)):
    require_admin(request);db=request.state.db;locale=edit_language(db,data.get('mail_locale'));_,old=load(db,ident,locale);payload=decode(data)
    if isinstance(payload,dict):payload={**payload,'title':payload.get('title') or 'Newsletter','subject':payload.get('subject') or 'Newsletter'}
    value=validate(db,payload,legacy_blocks={(b['id'],b['kind']) for b in old['blocks']})
    if value['kind']!=old['kind']:raise ValueError('Invalid newsletter type')
    apply_period(value,ident)
    # Editing never requests live statistics or substitutes recipient variables.
    result=render_message(db,value,'sample',editor=True,locale=locale)
    request.state.audit_transient_preview=True
    return result


def render_message(db,value,mode,user=None,editor=False,locale='en',delivery=False):
    name=user.name if user else 'Alex';app_name=config(db,'app_name','Portello');blocks=[];cache={};warnings=[];data_errors=[]
    from .newsletter_artwork import Artwork
    artwork=Artwork(db)
    from .variables import substitute as render_variables
    def substitute(text):return text if editor else render_variables(text,{'username':name,'app_name':app_name},strict=False)
    for block in value['blocks']:
        item=dict(block);item['title']=substitute(item['title'])
        if item['kind'] in ('text','heading') and not editor:item['body']=clean(render_variables(item['body'],{'username':escape(name),'app_name':escape(app_name)},strict=False))
        if item['kind'] in DATA:
            item['caption']=('Personal activity' if item['scope']=='user' else 'Overall server activity')+' · Last '+str(item['days'])+' days'
            if item['kind'] in RECENT_DATA:item['caption']=('Recipient’s accessible library' if item['scope']=='user' else 'Overall server library')+' · Added in the last '+str(item['days'])+' days'
            elif item['kind']=='artists':item['caption']+=' · Album artist · Derived from track history'
            if item['scope']=='overall' and item['kind'] in ('movies','series'):item['caption']+=' · Tracearr plays, then viewers and watch time'
            elif item['scope']=='user' and item['kind']=='series':item['caption']+=' · Ranked by watch time'
            try:
                item.update(sample(item) if mode=='sample' else cached_live_data(db,user,item,cache))
                if delivery and user and item.get('items'):
                    item['items']=[entry for entry in item['items'] if artwork.resolve(entry,item['kind'],user)]
                if item.get('warning'):warnings.append(item['warning'])
                if item.get('mapping_missing'):warnings.append('Some track plays lack an active album-artist mapping and were omitted.')
            except (EmbyError,SyncError,ValueError,TypeError,KeyError) as exc:
                code=exc.code if isinstance(exc,SyncError) else 'media_unavailable' if isinstance(exc,EmbyError) else 'api_contract'
                reason={'configuration':'Configure Tracearr in Applications.','authentication':'Tracearr rejected the configured API key.','identity_mismatch':'The selected recipient could not be matched to this Tracearr server.','statistics_disabled':'The selected user has disabled activity statistics.','unavailable':'Tracearr timed out or could not be reached.','remote_error':'Tracearr returned an error or rate limit. Try again shortly.','media_unavailable':'The media server could not verify the selected recipient.','api_contract':'The live API response was not supported.'}.get(code,str(code) if isinstance(code,str) else 'Check Tracearr configuration, API support and recipient mapping.')
                message=BLOCKS[item['kind']]+': Live data unavailable. '+reason
                item['error']=message;warnings.append(message);data_errors.append(message)
        blocks.append(item)
    if mode=='live' and (artwork.populate(blocks,user,force_personal=True) if delivery else artwork.populate(blocks,user)):warnings.append('Some covers are unavailable; those entries show an artwork placeholder.')
    html=templates.env.get_template('newsletter_document.html').render(blocks=blocks,subject=substitute(value['subject']),sample=mode=='sample' and any(block['kind'] in DATA for block in blocks),editor=editor,locale=locale)
    return {'html':html,'warnings':list(dict.fromkeys(warnings)),'mode':mode,'recipient':name,'data_errors':data_errors,'locale':locale}
