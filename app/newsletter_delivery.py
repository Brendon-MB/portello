"""Published-only newsletter delivery. Stable run/recipient identities prevent duplicate queues."""
import calendar,json,re,time,logging,smtplib
from datetime import datetime,timedelta,timezone
from email.message import EmailMessage
from zoneinfo import ZoneInfo
from sqlalchemy import select,update,delete
from sqlalchemy.dialects.sqlite import insert
from fastapi import APIRouter,Request,Depends,HTTPException
from .db import SessionLocal
from .models import Config,User,LibraryPreference,NewsletterPublication,NewsletterSchedule,NewsletterRun,NewsletterDelivery
from .mailer import config
from .security import digest,email_ok
from .main import require_admin,form,admin_mail_limit,limit
from . import i18n

router=APIRouter()
log=logging.getLogger('portello.newsletters')
PREFS={'viewing':'newsletter_viewing','viewing_30':'newsletter_viewing_30','recent':'newsletter_recent','recent_30':'newsletter_recent_30'}


def user_eligible(db,user,ident):
    if not user or not user.active or user.portal_disabled or user.emby_missing or not user.email_verified or not user.email:return False
    try:email_ok(user.email)
    except ValueError:return False
    if ident!='admin':
        pref=db.get(LibraryPreference,user.id)
        if not user.emby_id or not pref or not getattr(pref,PREFS[ident]):return False
        if ident.startswith('viewing') and not pref.statistics:return False
    return True


def eligible(db,ident):
    result=[];seen=set()
    for user in db.scalars(select(User).where(User.active.is_(True),User.email_verified.is_(True)).order_by(User.id)):
        if not user_eligible(db,user,ident):continue
        key=digest(user.email.strip().casefold())
        if key not in seen:seen.add(key);result.append(user)
    return result


def still_eligible(db,user,ident,recipient_hash):
    return bool(user_eligible(db,user,ident) and digest(user.email.strip().casefold())==recipient_hash)


def next_occurrence(ident,weekday,monthday,send_time,zone,after):
    tz=ZoneInfo(zone);local=datetime.fromtimestamp(after,tz);hour,minute=map(int,send_time.split(':'))
    for offset in range(371):
        date=local.date()+timedelta(days=offset)
        match=date.day==min(monthday,calendar.monthrange(date.year,date.month)[1]) if ident.endswith('_30') else date.weekday()==weekday
        if not match:continue
        candidate=datetime(date.year,date.month,date.day,hour,minute,tzinfo=tz)
        # First occurrence of an autumn fold; spring gaps move forward by the gap.
        stamp=int(candidate.timestamp())
        if stamp>after:return stamp
    raise ValueError('Unable to calculate the next newsletter date')


def schedule_values(data):
    from .maintenance_notices import current_zone
    try:weekday=int(data.get('weekday','0'));monthday=int(data.get('monthday','1'))
    except (TypeError,ValueError):raise ValueError('Invalid newsletter schedule') from None
    clock=str(data.get('send_time','09:00'))
    if not 0<=weekday<=6 or not 1<=monthday<=31 or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',clock):raise ValueError('Invalid newsletter schedule')
    return dict(enabled=data.get('schedule_enabled')=='on',weekday=weekday,monthday=monthday,send_time=clock,timezone=current_zone())


def content_identity(value):
    return json.dumps({key:value[key] for key in ('kind','title','subject','blocks')},sort_keys=True)

def set_schedule(db,ident,data,stamp):
    values=schedule_values(data);schedule=db.get(NewsletterSchedule,ident)
    expected=int(data.get('schedule_version','0'))
    if expected!=(schedule.version if schedule else 0):raise HTTPException(409,'Schedule changed. Reload before saving.')
    same=schedule and all(getattr(schedule,key)==value for key,value in values.items())
    if same:return schedule.version,schedule.next_run_at
    values['next_run_at']=next_occurrence(ident,values['weekday'],values['monthday'],values['send_time'],values['timezone'],stamp) if values['enabled'] else None
    values['version']=expected+1
    if schedule:
        changed=db.execute(update(NewsletterSchedule).where(NewsletterSchedule.template_id==ident,NewsletterSchedule.version==expected).values(**values)).rowcount
    else:changed=db.execute(insert(NewsletterSchedule).values(template_id=ident,**values).on_conflict_do_nothing()).rowcount
    if changed!=1:raise HTTPException(409,'Schedule changed. Reload before saving.')
    return values['version'],values['next_run_at']

@router.post('/admin/newsletters/{ident}/schedule')
def save_schedule(request:Request,ident:str,data=Depends(form)):
    require_admin(request);db=request.state.db
    from .newsletters import TYPES
    if ident not in TYPES or ident=='admin':raise HTTPException(404,'Media newsletter not found')
    if data.get('schedule_enabled')=='on' and not snapshots(db,ident):raise ValueError('Publish the template before enabling its schedule')
    version,next_run=set_schedule(db,ident,data,int(time.time()));db.commit()
    request.state.audit_action='newsletter.schedule';request.state.audit_detail='Template: '+TYPES[ident]+'; '+describe_schedule(db.get(NewsletterSchedule,ident))
    return {'schedule_version':version,'next_run_at':next_run,'next_run_display':schedule_display(db,next_run),'message':'Schedule saved. Published content will be used.'}

def describe_schedule(schedule):
    if not schedule:return 'schedule: Off'
    return 'schedule: '+('On' if schedule.enabled else 'Off')+'; cadence: '+('monthly; day: '+str(schedule.monthday) if schedule.template_id.endswith('_30') else 'weekly; weekday: '+['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'][schedule.weekday])+'; time: '+schedule.send_time+'; timezone: '+schedule.timezone+'; settings revision: '+str(schedule.version)


def schedule_display(db,stamp):
    from .server_time import portal_datetime
    return portal_datetime(stamp,config(db,'date_format','yyyy-mm-dd')) if stamp else ''


def editor_state(db,ident,locale):
    publication=db.get(NewsletterPublication,(ident,locale));schedule=db.get(NewsletterSchedule,ident)
    return publication,schedule


def message(db,user,value,html,ident,message_id=None,locale='en'):
    from .variables import substitute
    from .rich_mail import plain
    from .newsletter_artwork import add_email_html
    msg=EmailMessage();msg['Subject']=substitute(value['subject'],{'app_name':config(db,'app_name','Portello'),'username':user.name},strict=False)
    msg['From']=config(db,'smtp_from');msg['To']=user.email
    if message_id:msg['Message-ID']=message_id
    if ident!='admin':
        from html import escape
        link=escape(config(db,'public_url').rstrip('/')+'/account?tab=notifications',quote=True)
        footer='<p style="font:12px Arial,sans-serif;text-align:center;color:#627086"><a href="'+link+'">'+escape(i18n.translate('Manage newsletter preferences',locale))+'</a></p>'
        html=html.replace('</body>',footer+'</body>')
    msg.set_content(plain(html));add_email_html(msg,html)
    return msg


def send_prepared(db,user,value,result,ident,*,test=False,message_id=None,prepared_message=None):
    from .mailer import send
    if result.get('data_errors'):raise ValueError('Live newsletter data is unavailable; no email sent')
    values={'app_name':config(db,'app_name','Portello'),'username':user.name,'_mail_context':'newsletter_test' if test else 'newsletter'}
    send(db,user.email,'newsletter_'+ident,values,message=prepared_message if prepared_message is not None else message(db,user,value,result['html'],ident,message_id,locale=result.get('locale','en')))


def request_value(request,ident,data):
    from .newsletters import edit_language,load,validate,decode,apply_period
    db=request.state.db;locale=edit_language(db,data.get('mail_locale'));row,old=load(db,ident,locale)
    value=validate(db,decode(data),legacy_blocks={(b['id'],b['kind']) for b in old['blocks']})
    if value['kind']!=old['kind']:raise ValueError('Invalid newsletter type')
    apply_period(value,ident)
    return locale,row,old,value


@router.post('/admin/newsletters/{ident}/test')
def test_email(request:Request,ident:str,data=Depends(form)):
    admin=require_admin(request);admin_mail_limit(request)
    if not admin.email or not admin.email_verified:raise ValueError('Confirm your email address before sending a newsletter test')
    locale,_,_,value=request_value(request,ident,data)
    mode='sample' if ident=='admin' else data.get('mode','sample')
    if mode not in ('sample','live'):raise ValueError('Invalid preview mode')
    from .newsletters import render_message
    result=render_message(request.state.db,value,mode,admin,locale=locale)
    request.state.audit_action='newsletter.test';request.state.audit_detail='Template: '+value['title']+'; language: '+locale+'; data: '+mode+'; recipient: initiating administrator only'
    try:send_prepared(request.state.db,admin,value,result,ident,test=True)
    except Exception as exc:
        log.warning('Newsletter test failed template=%s error_type=%s',ident,type(exc).__name__)
        raise HTTPException(502,'The newsletter test could not be sent. Check email logs and live-data availability.') from None
    return {'message':'Test email accepted by SMTP. Check your inbox and junk folder.','warnings':result['warnings']}


def snapshots(db,ident):
    return {p.locale:json.loads(p.content) for p in db.scalars(select(NewsletterPublication).where(NewsletterPublication.template_id==ident)) if p.locale in i18n.languages(db)}


def enqueue_run(db,key,ident,content,actor_id=None,now=None):
    now=now or int(time.time())
    added=db.execute(insert(NewsletterRun).values(key=key,template_id=ident,snapshots=json.dumps(content),created_at=now,actor_id=actor_id,recipient_count=0).on_conflict_do_nothing(index_elements=['key'])).rowcount
    if not added:return 0
    users=eligible(db,ident)
    for user in users:
        db.add(NewsletterDelivery(run_key=key,user_id=user.id,recipient_hash=digest(user.email.strip().casefold()),state='queued',created_at=now,updated_at=now,error_code=''))
    db.execute(update(NewsletterRun).where(NewsletterRun.key==key).values(recipient_count=len(users)))
    return len(users)


@router.post('/admin/newsletters/{ident}/publication-preview')
def publication_preview(request:Request,ident:str,data=Depends(form)):
    require_admin(request);locale,_,_,value=request_value(request,ident,data)
    request.state.audit_action='newsletter.publication.review'
    return {'recipients':len(eligible(request.state.db,ident)),'template':value['title'],'locale':locale}


@router.post('/admin/newsletters/{ident}/publish')
def publish(request:Request,ident:str,data=Depends(form)):
    admin=require_admin(request);db=request.state.db
    limit(request,'newsletter_publish',str(admin.id),maximum=5,window=3600,include_ip=False)
    if not config(db,'smtp_host'):raise ValueError('Configure SMTP before publishing newsletters')
    locale,row,old,value=request_value(request,ident,data)
    if str(old['version'])!=data.get('version'):raise HTTPException(409,'This newsletter changed. Reload before saving.')
    users=eligible(db,ident)
    if data.get('confirm')!='on' or data.get('confirmed_count')!=str(len(users)):raise HTTPException(409,'Confirm the current newsletter audience before publishing')
    publication=db.get(NewsletterPublication,(ident,locale))
    if publication and content_identity(json.loads(publication.content))==content_identity(value):raise HTTPException(409,'This content is already published. Edit the message before publishing it again.')
    from .newsletters import storage_key
    value['version']=old['version']+1
    if row is None:changed=db.execute(insert(Config).values(key=storage_key(ident,locale),value=json.dumps(value)).on_conflict_do_nothing()).rowcount
    else:changed=db.execute(update(Config).where(Config.key==row.key,Config.value==row.value).values(value=json.dumps(value))).rowcount
    if changed!=1:db.rollback();raise HTTPException(409,'This newsletter changed. Reload before saving.')
    stamp=int(time.time());revision=publication.revision+1 if publication else 1
    if publication:
        changed=db.execute(update(NewsletterPublication).where(NewsletterPublication.template_id==ident,NewsletterPublication.locale==locale,NewsletterPublication.revision==publication.revision).values(revision=revision,content=json.dumps(value),published_at=stamp,actor_id=admin.id)).rowcount
    else:changed=db.execute(insert(NewsletterPublication).values(template_id=ident,locale=locale,revision=revision,content=json.dumps(value),published_at=stamp,actor_id=admin.id).on_conflict_do_nothing()).rowcount
    if changed!=1:db.rollback();raise HTTPException(409,'Publication changed. Reload before publishing.')
    count=0
    if ident=='admin':count=enqueue_run(db,'admin:'+locale+':'+str(revision),ident,{locale:value},admin.id,stamp)
    else:schedule_version,next_run=set_schedule(db,ident,data,stamp)
    db.commit()
    request.state.audit_action='newsletter.publish';request.state.audit_detail='Template: '+value['title']+'; language: '+locale+'; published revision: '+str(revision)+'; immediate jobs queued: '+str(count)+('; '+describe_schedule(db.get(NewsletterSchedule,ident)) if ident!='admin' else '')
    return {'version':value['version'],'revision':revision,'queued':count,**({'schedule_version':schedule_version,'next_run_at':next_run,'next_run_display':schedule_display(db,next_run)} if ident!='admin' else {}),'message':'Published; '+str(count)+' email jobs queued.' if ident=='admin' else 'Published. The saved schedule controls delivery.'}


def run_due(now=None):
    explicit_clock=now is not None
    now=now or int(time.time())
    from .maintenance_notices import current_zone
    with SessionLocal() as db:
        for schedule in db.scalars(select(NewsletterSchedule).where(NewsletterSchedule.enabled.is_(True))):
            if schedule.timezone!=current_zone():
                zone=current_zone();next_time=next_occurrence(schedule.template_id,schedule.weekday,schedule.monthday,schedule.send_time,zone,now)
                db.execute(update(NewsletterSchedule).where(NewsletterSchedule.template_id==schedule.template_id,NewsletterSchedule.enabled.is_(True),NewsletterSchedule.timezone==schedule.timezone,NewsletterSchedule.version==schedule.version).values(timezone=zone,next_run_at=next_time));db.commit();continue
            if not schedule.next_run_at or schedule.next_run_at>now:continue
            due=schedule.next_run_at
            next_time=next_occurrence(schedule.template_id,schedule.weekday,schedule.monthday,schedule.send_time,schedule.timezone,now)
            claimed=db.execute(update(NewsletterSchedule).where(NewsletterSchedule.template_id==schedule.template_id,NewsletterSchedule.next_run_at==due,NewsletterSchedule.enabled.is_(True)).values(next_run_at=next_time)).rowcount
            if not claimed:db.rollback();continue
            content=snapshots(db,schedule.template_id)
            if content and now-due<=86400:enqueue_run(db,schedule.template_id+':'+str(due),schedule.template_id,content,now=now)
            else:log.info('Newsletter occurrence skipped template=%s reason=%s',schedule.template_id,'outside_catchup_window' if now-due>86400 else 'no_published_content')
            db.commit()
    deliver_pending(now if explicit_clock else None)


def log_skipped(run,user,delivery):
    from .audit import record
    try:record(run.actor_id if run else None,user.id if user else None,'newsletter.delivery.skipped',204,'Template: '+(run.template_id if run else 'unknown')+'; delivery: '+str(delivery.id)+'; reason: '+delivery.error_code,system=not run or run.actor_id is None)
    except Exception as exc:log.error('Unable to persist newsletter skip metadata error_type=%s',type(exc).__name__)


def deliver_pending(now=None):
    explicit_clock=now is not None
    now=now or int(time.time())
    from .newsletters import render_message
    from .audit import record
    with SessionLocal() as db:
        # Never automatically retry a process interrupted during an SMTP attempt.
        db.execute(update(NewsletterDelivery).where(NewsletterDelivery.state=='sending',NewsletterDelivery.updated_at<now-900).values(state='uncertain',error_code='interrupted_smtp_attempt',updated_at=now))
        db.execute(update(NewsletterDelivery).where(NewsletterDelivery.state=='rendering',NewsletterDelivery.updated_at<now-900).values(state='queued',updated_at=now));db.commit()
        ids=list(db.scalars(select(NewsletterDelivery.id).where(NewsletterDelivery.state=='queued').order_by(NewsletterDelivery.id).limit(5)))
    for ident in ids:
        with SessionLocal() as db:
            claim_time=now if explicit_clock else int(time.time())
            claimed=db.execute(update(NewsletterDelivery).where(NewsletterDelivery.id==ident,NewsletterDelivery.state=='queued').values(state='rendering',updated_at=claim_time)).rowcount;db.commit()
            if not claimed:continue
            delivery=db.get(NewsletterDelivery,ident);run=db.get(NewsletterRun,delivery.run_key);user=db.get(User,delivery.user_id) if delivery.user_id else None
            try:
                schedule=db.get(NewsletterSchedule,run.template_id) if run and run.template_id!='admin' else None
                if run and run.template_id!='admin' and (not schedule or not schedule.enabled):
                    delivery.state='skipped';delivery.error_code='schedule_paused';db.commit();log_skipped(run,user,delivery);continue
                if not run or now-run.created_at>86400 or not still_eligible(db,user,run.template_id,delivery.recipient_hash):
                    delivery.state='skipped';delivery.error_code='recipient_changed_or_run_expired';db.commit();log_skipped(run,user,delivery);continue
                if run.template_id!='admin':
                    from .main import emby
                    native=emby.user(user.emby_id)
                    if not isinstance(native,dict) or str(native.get('Id'))!=str(user.emby_id) or native.get('Policy',{}).get('IsDisabled') or native.get('HasPassword') is False:
                        delivery.state='skipped';delivery.error_code='native_account_unavailable';db.commit();log_skipped(run,user,delivery);continue
                content={key:value for key,value in json.loads(run.snapshots).items() if key in i18n.languages(db)}
                preferred=i18n.user_language(db,user)
                locale=next((key for key in (preferred,i18n.default_language(db),'en') if key in content),None)
                # Admin publications explicitly send the selected language to their confirmed audience.
                if locale is None and run.template_id=='admin':locale=next(iter(content),None)
                if locale is None:delivery.state='skipped';delivery.error_code='no_published_language';db.commit();log_skipped(run,user,delivery);continue
                value=content[locale]
                result=render_message(db,value,'live',user,locale=locale,delivery=True)
                if result.get('data_errors'):raise ValueError('Live data unavailable')
                db.expire_all();user=db.get(User,delivery.user_id)
                schedule=db.get(NewsletterSchedule,run.template_id) if run.template_id!='admin' else None
                if (run.template_id!='admin' and (not schedule or not schedule.enabled)) or not still_eligible(db,user,run.template_id,delivery.recipient_hash):delivery.state='skipped';delivery.error_code='recipient_changed';db.commit();log_skipped(run,user,delivery);continue
                from urllib.parse import urlsplit
                domain=(urlsplit(config(db,'public_url')).hostname or 'localhost').encode('idna').decode('ascii')
                message_id='<newsletter.'+str(ident)+'.'+str(run.created_at)+'.'+digest(run.key)[:20]+'@'+domain+'>'
                prepared=message(db,user,value,result['html'],run.template_id,message_id,locale=locale)
                sending_at=int(time.time())
                owns_claim=db.execute(update(NewsletterDelivery).where(NewsletterDelivery.id==ident,NewsletterDelivery.state=='rendering',NewsletterDelivery.updated_at==claim_time).values(state='sending',updated_at=sending_at)).rowcount;db.commit()
                if not owns_claim:continue
                try:send_prepared(db,user,value,result,run.template_id,prepared_message=prepared)
                except Exception as exc:
                    rejected=isinstance(exc,(smtplib.SMTPAuthenticationError,smtplib.SMTPRecipientsRefused,smtplib.SMTPSenderRefused,smtplib.SMTPDataError,ValueError,KeyError))
                    delivery.state='failed' if rejected else 'uncertain';delivery.error_code='smtp_rejected_or_configuration' if rejected else 'smtp_outcome_uncertain';delivery.updated_at=int(time.time());db.commit();raise
                delivery.state='accepted';delivery.error_code='';delivery.updated_at=int(time.time());db.commit()
                record(run.actor_id,user.id,'newsletter.delivery',200,'Template: '+run.template_id+'; run: '+run.key+'; draft version: '+str(value.get('version',0))+'; language: '+locale+'; accepted by SMTP',system=run.actor_id is None)
            except Exception as exc:
                db.rollback();delivery=db.get(NewsletterDelivery,ident)
                if delivery and delivery.state=='rendering':
                    db.execute(update(NewsletterDelivery).where(NewsletterDelivery.id==ident,NewsletterDelivery.state=='rendering',NewsletterDelivery.updated_at==claim_time).values(state='failed',error_code='data_or_render_unavailable',updated_at=int(time.time())));db.commit()
                if run:
                    try:record(run.actor_id,user.id if user else None,'newsletter.delivery',502,'Template: '+run.template_id+'; delivery: '+str(ident)+'; state: '+(delivery.state if delivery else 'unknown'),system=run.actor_id is None)
                    except Exception:log.error('Unable to persist newsletter failure audit delivery_id=%s',ident)
                log.warning('Newsletter delivery stopped delivery_id=%s error_type=%s',ident,type(exc).__name__)


def recent_runs(db):
    from sqlalchemy import func
    from .newsletters import TYPES
    runs=list(db.scalars(select(NewsletterRun).order_by(NewsletterRun.created_at.desc()).limit(20)))
    counts={(key,state):count for key,state,count in db.execute(select(NewsletterDelivery.run_key,NewsletterDelivery.state,func.count()).where(NewsletterDelivery.run_key.in_([run.key for run in runs])).group_by(NewsletterDelivery.run_key,NewsletterDelivery.state))} if runs else {}
    return [dict(key=run.key,title=TYPES.get(run.template_id,run.template_id),at=run.created_at,recipients=run.recipient_count,counts={state:counts.get((run.key,state),0) for state in ('queued','rendering','sending','accepted','failed','skipped','uncertain')}) for run in runs]
