"""Bounded audit metadata: never request bodies, query strings, headers or credentials."""
import time,json,logging
from fastapi import APIRouter,Request,Query,HTTPException
from sqlalchemy import select,delete,func,case,or_
from .models import AuditEvent,User
from .db import SessionLocal
from .mailer import config
log=logging.getLogger('portello.audit')
router=APIRouter()
ADMIN_PREFIXES=('settings.','newsletter.','mail.template.','permissions.','seerr.quotas','content.reset','assistance.','setup.','tool.')
ADMIN_ACCOUNT_ACTIONS=('account.username','account.email','account.password','account.invite','account.reset','account.deactivate','account.reactivate','account.email.confirmation','account.email.unchanged')

def event_category(action,route=None):
    # A person's administrator role does not make their sign-in an admin action.
    path=(route or action).partition(' ')[2]
    if path.startswith('/admin/maintenance'):return 'maintenance'
    if path=='/admin' or path.startswith('/admin/') or path in ('/setup','/setup/admin'):return 'admin'
    if route:return 'user'
    if action.startswith(ADMIN_PREFIXES) or action in ADMIN_ACCOUNT_ACTIONS:return 'admin'
    return 'user'

def category_expression():
    # Reclassify old role-based records at read time, without rewriting history.
    metadata=case((func.json_valid(AuditEvent.detail)==1,AuditEvent.detail),else_='{}')
    route=func.json_extract(metadata,'$.route')
    reference=func.coalesce(route,AuditEvent.action)
    methods=('GET','HEAD','POST','PUT','PATCH','DELETE','OPTIONS','TRACE','CONNECT')
    maintenance=or_(*(reference.like(method+' /admin/maintenance%') for method in methods))
    administrative=or_(*(reference.like(method+' /admin/%') for method in methods),reference.in_([method+' '+path for method in methods for path in ('/admin','/setup')]))
    semantic_admin=or_(AuditEvent.action.in_(ADMIN_ACCOUNT_ACTIONS),*(AuditEvent.action.like(prefix+'%') for prefix in ADMIN_PREFIXES))
    return case((maintenance,'maintenance'),(administrative,'admin'),(route.is_not(None),'user'),(semantic_admin,'admin'),else_='user')

def record(actor,subject,action,outcome,detail='',client_ip=None,route=None,system=False):
    client_ip=normalise_ip(client_ip)
    with SessionLocal() as db:
        actor_name='System' if system and not actor else actor_label(actor,db.get(User,actor).name if actor and db.get(User,actor) else None)
        subject_name=db.get(User,subject).name if subject and db.get(User,subject) else ''
        category=event_category(action,route)
        payload=json.dumps({'category':category,'actor':actor_name,'user':subject_name,'changes':detail[:8000],'ip':client_ip,**({'route':route[:200]} if route else {})},ensure_ascii=False)
        db.add(AuditEvent(at=int(time.time()),actor_id=actor,subject_id=subject,action=action.replace('\n',' ').replace('\r',' ')[:200],outcome=outcome,detail=payload))
        db.execute(delete(AuditEvent).where(AuditEvent.at<int(time.time())-90*86400))
        cutoff=db.scalar(select(AuditEvent.id).order_by(AuditEvent.id.desc()).offset(99999).limit(1))
        if cutoff:db.execute(delete(AuditEvent).where(AuditEvent.id<cutoff))
        db.commit()
    log.info('action=%s actor=%s user=%s status=%s ip=%s changes=%s',action.replace('\n',' ').replace('\r',' '),actor_name.replace('\n',' ').replace('\r',' '),subject_name.replace('\n',' ').replace('\r',' '),outcome,client_ip or '—',detail.replace('\n',' ').replace('\r',' ')[:1000])

@router.get('/admin/activity')
def activity(request:Request,before:int=Query(default=2147483647,ge=1)):
    from .main import require_admin,render
    require_admin(request)
    from .log_filters import read_filters
    log_days,log_search,cutoff,log_link=read_filters(request)
    activity_filter=request.query_params.get('filter','general')
    if activity_filter not in ('general','user','admin','maintenance'):raise HTTPException(400,'Invalid activity filter')
    query=select(AuditEvent).where(AuditEvent.id<before,AuditEvent.at>=cutoff).order_by(AuditEvent.id.desc()).limit(100)
    if request.query_params.get('all')!='1':query=query.where(~AuditEvent.action.like('GET %'),~AuditEvent.action.like('HEAD %'))
    category=category_expression()
    if activity_filter=='user':query=query.where(category=='user')
    elif activity_filter=='admin':query=query.where(category.in_(('admin','maintenance')))
    elif activity_filter=='maintenance':query=query.where(category=='maintenance')
    if log_search:
        actors=select(User.id).where(User.name.contains(log_search,autoescape=True))
        query=query.where(or_(AuditEvent.action.contains(log_search,autoescape=True),AuditEvent.detail.contains(log_search,autoescape=True),AuditEvent.actor_id.in_(actors),AuditEvent.subject_id.in_(actors)))
    events=list(request.state.db.scalars(query))
    names={u.id:u.name for u in request.state.db.scalars(select(User))}
    from . import i18n
    overrides={}  # Audit labels always use the bundled administration translations.
    tr=lambda text:i18n.translate(text,request.state.locale,overrides=overrides)
    entries=[]
    for event in events:
        try:
            detail=json.loads(event.detail)
            if not isinstance(detail,dict):detail={'changes':event.detail}
        except (ValueError,TypeError):detail={'changes':event.detail}
        entries.append({'id':event.id,'at':event.at,'actor':(detail.get('actor') if detail.get('actor') not in (None,'','Guest') else actor_label(event.actor_id,names.get(event.actor_id))),'user':detail.get('user') or names.get(event.subject_id,'—'),'action':('Attempted · ' if event.outcome>=400 else '')+' · '.join(tr(part) for part in action_label(event.action).split(' · ')),'changes':friendly_changes(detail.get('changes',''),tr),'outcome':event.outcome,'ip':normalise_ip(detail.get('ip')) or '—'})
    return render(request,'activity.html',events=entries,activity_filter=activity_filter,log_days=log_days,log_search=log_search,log_link=log_link)


def action_label(action):
    direct={'newsletter.delivery.skipped':'Newsletter delivery skipped','newsletter.test':'Newsletter template test requested','newsletter.publish':'Newsletter published','newsletter.publication.review':'Newsletter publication reviewed','newsletter.schedule':'Newsletter schedule updated','newsletter.delivery':'Newsletter delivery','account.email.unchanged':'Account email unchanged','captcha.redeem':'CAPTCHA response checked','captcha.challenge':'CAPTCHA challenge requested','captcha.accepted':'CAPTCHA response accepted','captcha.rejected':'CAPTCHA response rejected','captcha.unavailable':'CAPTCHA unavailable','account.email.confirmation':'Email confirmation requested','newsletter.preview':'Newsletter template previewed','newsletter.delete':'Newsletter template deleted','newsletter.create':'Newsletter template created','newsletter.save':'Newsletter template saved','settings.email':'General email settings updated','auth.email_required':'Email verification required','permissions.review':'Group permission changes previewed','setup.admin':'Initial administrator verified','mail.template.save':'Email template saved','mail.template.preview':'Email template previewed','mail.template.test':'Email template test requested','account.username':'Username updated','account.deactivate':'Account deactivated and passwords rotated','account.reactivate':'Account reactivated; recovery allowed','permissions.seerr':'Seerr permissions updated','seerr.quotas':'Request quotas updated','content.reset':'Customized content reset','auth.login':'Signed in','assistance.start':'Started user assistance','assistance.stop':'Ended user assistance','account.email':'Updated account email','account.password':'Changed account password','account.invite':'Sent verification invitation','account.reset':'Sent password reset link'}
    if action in direct:return direct[action]
    if action.startswith('tool.'):return 'Tool request · '+action[5:].replace('.',' · ')
    method,_,path=action.partition(' ')
    labels={'/account/verify-required':'Email verification required','/account/subtitles/language':'Subtitle preferences saved.','/admin/bazarr/subtitles':'Subtitle languages','/admin/assets':'Uploaded portal image','/reset':'Password reset','/verify-email':'Email verified','/account/notifications':'Notification preferences updated','/account/preferences':'Notification preferences updated','/admin/groups':'User group created','/admin/import':'Media users imported','/admin/user-email':'User email updated','/admin/mail-editor':'Email template updated','/admin/mail-templates':'Email templates updated','/admin/updates/settings':'Update notification settings changed','/admin/updates/check':'Checked for updates','/admin/settings':'Portal identity updated','/admin/smtp':'SMTP settings updated','/admin/tools':'Tool connections updated','/admin/integrations':'API connection updated','/admin/menu':'Service saved','/admin/menu/delete':'Service deleted','/admin/footer':'Footer updated','/admin/branding/themes':'Theme updated','/admin/emby/libraries':'Library access updated','/admin/emby/clone':'Media account created/cloned','/admin/emby/copy':'User settings copied','/account/email':'Email confirmation requested','/account/password':'Password changed','/account/language':'Language updated','/logout':'Signed out','/forgot':'Account recovery requested'}
    if method in ('GET','HEAD') and path.startswith('/admin/'):
        return 'Viewed administration page · '+' · '.join(part.replace('-',' ').capitalize() for part in path.split('/')[2:] if part and not part.isdigit())
    if method=='POST':
        if path.startswith('/captcha/'):
            return {'challenge':'CAPTCHA challenge requested','redeem':'CAPTCHA response checked'}.get(path.rsplit('/',1)[-1],'CAPTCHA request')
        if path=='/login':return 'Sign-in requested'
        if path=='/language':return 'Display language selected'
        if path=='/admin/maintenance/save':return 'Maintenance notice saved'
        if path.startswith('/admin/maintenance/') and path.endswith('/notify'):return 'Maintenance advisory emails queued'
        if path.startswith('/admin/maintenance/') and path.endswith('/delete'):return 'Maintenance draft deleted'
        if path.startswith('/admin/design/'):
            page={'login':'Login screen','home':'Portal','footer':'Footer','header':'Header','account':'Account','forgot':'Forgot password','reset':'Reset password','verify':'Email verification'}.get(path.split('/')[3],'Content page')
            verb={'save':'Draft saved','publish':'Page published','restore':'Published page restored to draft','preview':'Page previewed'}.get(path.split('/')[-1],'Settings updated')
            return page+' · '+verb
        if path.startswith('/admin/visual-howto/') or path.startswith('/admin/visual-guide/'):
            return {'save':'Guide draft saved','publish':'Guide published','publish-all':'Device menu and linked guides published','restore':'Published guide restored to draft','unpublish':'Guide unpublished','new-guide':'Guide created','preview':'Guide previewed'}.get(path.rsplit('/',1)[-1],'Guide action')
        if path in labels:return labels[path]
        if path.endswith('/permission'):return 'User permission updated'
        if path.endswith('/role'):return 'User admin/tool permissions updated'
        if path.startswith('/admin/groups/'):
            return {'rename':'User group renamed','delete':'User group deleted','language':'Group language updated'}.get(path.rsplit('/',1)[-1],'User group updated')
        if path.startswith('/admin/pages/'):
            return {'archive':'Page archived','purge':'Page permanently deleted','restore':'Archived page restored','enable':'Page enabled','disable':'Page disabled','publish':'Page enabled','unpublish':'Page disabled'}.get(path.rsplit('/',1)[-1],'Page updated')
        if path.startswith('/admin/access/'):return 'Access guide choices updated'
        if path.startswith('/admin/guides/'):return 'Access guide tutorial updated'
        if path.startswith('/admin/portal/'):return 'Portal layout updated'
        if path.startswith('/admin/translations'):return 'Translations updated'
        if path.startswith('/admin/'):
            return 'Administration · '+' · '.join(part.replace('-',' ').capitalize() for part in path.split('/')[2:] if part and not part.isdigit())
    return 'Viewed a page' if method in ('GET','HEAD') else 'Request · '+method+' '+path

def describe_form(request,data):
    """Explicit safe metadata only; never copy arbitrary request fields or secrets."""
    db=request.state.db;path=request.url.path
    uid=request.path_params.get('uid') or request.path_params.get('local_id') or (data.get('id') if path in ('/admin/emby/libraries','/admin/emby/copy','/admin/user-email') else None)
    if uid:
        try:request.state.audit_subject=int(uid)
        except (ValueError,TypeError):pass
    fields={'action','field','access_mode','library_mode','position','order','span','region','kind','nav_position','sidebar_position','mode','palette','angle','count','locale','language','notification_mode','service','admin','enabled','new_tab','include_emby','name','label','title','app_name','menu_key','edit_locale','purpose','mail_locale','preset','device','slug','step','scope','key','code','permission'}
    if path.endswith('/role'):fields.update({'tools'})
    if path.startswith('/admin/maintenance'):fields.update({'id','status','starts','ends','published','revision'})
    details=[]
    request.state.audit_context='\n'.join(target_details(request,data))
    for key in sorted(fields & set(data)):
        values=data.getlist(key);value=', '.join(values)
        previous=config(db,key) if key in ('app_name','login_text') else None
        details.append(key.replace('_',' ')+': '+((previous+' → ') if previous is not None else '')+value[:200])
    if path.endswith('/permission'):
        value=str(data.get('value',''))
        if value in ('true','false','null') or value.replace('.','',1).isdigit():details.append('new value: '+value[:30])
    if 'libraries' in data:details.append('libraries: '+', '.join(data.getlist('libraries'))[:300])
    if 'members' in data:
        ids=[int(x) for x in data.getlist('members') if x.isdigit()]
        details.append('members: '+', '.join(db.scalars(select(User.name).where(User.id.in_(ids))))[:500])
    if path.endswith('/role'):details.append('Portello administrator: '+str(data.get('admin')=='on')+'; tools: '+(', '.join(data.getlist('tools')) or 'none'))
    for key in ('smtp_password','api_key','password'):
        if data.get(key):details.append(key.replace('_',' ')+': [hidden]')
    for tool in ('radarr','sonarr','bazarr','tracearr','tdarr'):
        if tool+'_url' in data:
            details.append(tool+': '+('enabled' if data.get(tool+'_enabled')=='on' else 'disabled')+'; private connection edited')
    changed=[key.replace('_',' ') for key in data if key.endswith('_api_key') and data.get(key)]
    if changed:details.append('secrets updated: '+', '.join(changed))
    content=[key for key in data if key.startswith('column_') or key in ('body','html','login_text')]
    if content:details.append('content edited: '+', '.join(content))
    for key in ('email',):
        if data.get(key):
            previous=db.get(User,int(uid)).email if uid and str(uid).isdigit() and db.get(User,int(uid)) else None
            details.append('email: '+(previous or '—')+' → '+str(data[key])[:254])
    request.state.audit_detail='\n'.join(details)


def friendly_changes(value,translate=lambda text:text):
    import re
    match=re.fullmatch(r'(Saved draft|Published): (login|home|footer) page, (\d+) blocks',value)
    if match:return ' · '.join((translate({'login':'Login screen','home':'Portal','footer':'Footer'}[match[2]]),translate('Draft saved' if match[1]=='Saved draft' else 'Page published'),match[3]+' '+translate('blocks')))
    for page in ('Login screen','Portal','Footer'):
        if value.startswith(page+' · '):return translate(page)+' · '+value.split(' · ',1)[1]
    return value


def actor_label(actor_id,name=None):
    if name:return name
    return 'Unknown account (#'+str(actor_id)+')' if actor_id else 'Anonymous (not signed in)'


def target_details(request,data):
    """Resolve entity names before handlers can rename or delete them."""
    from .models import Guide,AccessService,ContentPage,MenuItem,PermissionGroup,MaintenanceNotice
    db=request.state.db;params=request.path_params;path=request.url.path;details=[]
    for param,model,label in [('guide_id',Guide,'Guide'),('item_id',MenuItem,'Application'),('gid',PermissionGroup,'Group'),('ident',MaintenanceNotice,'Notice')]:
        ident=params.get(param)
        if ident and str(ident).isdigit():
            row=db.get(model,int(ident))
            if row:
                name=json.loads(row.draft).get('title','') if model is Guide else row.label if model is MenuItem else row.title if model is MaintenanceNotice else row.name
                details.append(label+': '+name[:200]+' (#'+str(ident)+')')
    key=params.get('key') or params.get('service_key') or params.get('service') or data.get('service_key')
    if key and path.startswith(('/admin/access/','/admin/visual-howto/','/admin/guides/','/admin/design/','/admin/connections/','/admin/setup/')):
        row=db.get(AccessService,key)
        if row:details.append('Application: '+row.name+' ('+row.key+')')
    page=params.get('page')
    if page:
        name=page
        if page.startswith('p-') and page[2:].isdigit():
            row=db.get(ContentPage,int(page[2:]))
            if row:name=json.loads(row.draft).get('page_settings',{}).get('title','') or row.slug
        details.append('Page: '+name[:200]+' ('+page+')')
    if path=='/admin/mail-templates':
        from .mailer import DEFAULTS
        details.append('Template fields: '+', '.join(key.replace('_',' ') for key in DEFAULTS if key in data))
    if params.get('action'):details.append('Action: '+str(params['action'])[:80])
    if path in ('/admin/menu','/admin/menu/delete'):
        ident=data.get('id','')
        row=db.get(MenuItem,int(ident)) if str(ident).isdigit() else None
        if row:details.append('Application: '+row.label+' (#'+str(ident)+')')
    return details


def config_changes(db):
    """Only committed configuration differences; private values never enter logs."""
    from .models import Config
    public={'app_name','browser_title','brand_display','server_timezone','date_format','default_locale','force_email_verification'}
    changes=[]
    for key,old in sorted(db.info.pop('audit_config_before',{}).items()):
        row=db.get(Config,key);new=row.value if row else None
        if new==old:continue
        label=key.replace('_',' ')
        changes.append(label+(': '+str(old or '—')[:100]+' → '+str(new or '—')[:100] if key in public else ': updated'))
    return '\n'.join(changes)


def layout_changes(before,after):
    """Describe changed layout fields without recording block bodies or URLs."""
    changes=[]
    for section in sorted(set(before)|set(after)):
        if before.get(section)==after.get(section):continue
        if section=='blocks':
            old={b['id']:b for b in before.get(section,[])};new={b['id']:b for b in after.get(section,[])}
            for ident in sorted(set(old)|set(new)):
                block=new.get(ident,old.get(ident));kind=block.get('type',block.get('kind','block'))
                verb='added' if ident not in old else 'removed' if ident not in new else 'edited'
                if old.get(ident)!=new.get(ident):changes.append('Block '+str(kind)+' ('+str(ident)+'): '+verb)
            if list(old)!=list(new):changes.append('Block order changed')
        elif isinstance(before.get(section,{}),dict) and isinstance(after.get(section,{}),dict):
            old=before.get(section,{});new=after.get(section,{})
            for key in sorted(set(old)|set(new)):
                if old.get(key)!=new.get(key):changes.append(section.replace('_',' ')+': '+key.replace('_',' ')+' changed')
        else:changes.append(section.replace('_',' ')+' changed')
    return '\n'.join(changes) or 'No draft content changes'


def request_action(request):
    path=request.url.path
    if path.startswith('/library/open/'):path='/library/open/[hidden]'
    return request.method+' '+path


def normalise_ip(value):
    from ipaddress import ip_address
    try:return str(ip_address(str(value).split('%',1)[0]))
    except ValueError:return None


def request_ip(request):
    # Uvicorn resolves forwarded addresses only from TRUSTED_PROXY_IPS.
    # Never read Forwarded/X-Forwarded-For here: direct clients can forge them.
    peer=getattr(request,'client',None)
    return normalise_ip(peer.host) if peer else None
