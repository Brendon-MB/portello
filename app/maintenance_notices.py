"""Administrator-authored maintenance and incident announcements."""
import json
import os
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select, update, delete
from sqlalchemy.dialects.sqlite import insert
from .models import MaintenanceNotice, MaintenanceMail, MailJob, User
from .mailer import config
from .security import digest, encrypt
from . import server_time, i18n

router=APIRouter()
STATUSES={'scheduled':'Scheduled','in_progress':'In progress','resolved':'Completed / resolved','cancelled':'Cancelled'}


def current_zone():
    return server_time.selected_timezone or os.getenv('TZ','').strip() or 'UTC'


def parse_local(value, zone):
    if not value:return None
    try:
        local=datetime.strptime(value,'%Y-%m-%dT%H:%M')
        tz=ZoneInfo(zone)
    except (ValueError,ZoneInfoNotFoundError):raise ValueError('Enter a valid date, time and timezone') from None
    candidates=set()
    for fold in (0,1):
        aware=local.replace(tzinfo=tz,fold=fold)
        if aware.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None)==local:
            candidates.add(int(aware.timestamp()))
    if not candidates:raise ValueError('This local time does not exist because of a daylight-saving change')
    if len(candidates)>1:raise ValueError('This local time is ambiguous because of a daylight-saving change; choose a different time')
    return candidates.pop()


def input_time(value, zone):
    return datetime.fromtimestamp(value,ZoneInfo(zone)).strftime('%Y-%m-%dT%H:%M') if value else ''


def state(notice, now=None):
    now=int(time.time()) if now is None else now
    return 'in_progress' if notice.status=='scheduled' and notice.starts<=now else notice.status


def published(db):
    rows=list(db.scalars(select(MaintenanceNotice).where(MaintenanceNotice.published.is_(True))))
    return sorted(rows,key=lambda row:(0 if row.status in ('scheduled','in_progress') else 1,0 if row.kind=='incident' and row.status=='in_progress' else 1,row.starts if row.status in ('scheduled','in_progress') else -row.updated_at,row.id))


def overview(db):
    rows=published(db)
    active=[row for row in rows if row.status in ('scheduled','in_progress')]
    active.sort(key=lambda row:(0 if row.kind=='incident' or state(row)=='in_progress' else 1,row.starts,row.id))
    if not active:return {'state':'clear','message':'There is currently no scheduled maintenance.','notice':None}
    item=active[0];status=state(item)
    message='A service issue is being investigated.' if item.kind=='incident' else 'Maintenance is in progress.' if status=='in_progress' else 'Maintenance is scheduled.'
    return {'state':'incident' if item.kind=='incident' else status,'message':message,'notice':item}


def eligible(db):
    return list(db.scalars(select(User).where(User.active.is_(True),User.portal_disabled.is_(False),User.emby_missing.is_(False),User.email.is_not(None),User.email!='').order_by(User.id)))


def notify(db, notice):
    if not notice.published:raise ValueError('Publish the notice before emailing users')
    if not config(db,'smtp_host'):raise ValueError('Configure outgoing email before notifying users')
    count=0
    # One queue entry per notice revision and normalized address, across administrators.
    for user in eligible(db):
        key=digest(user.email.strip().casefold())
        added=db.execute(insert(MaintenanceMail).values(notice_id=notice.id,revision=notice.revision,recipient_hash=key).on_conflict_do_nothing()).rowcount
        if not added:continue
        details='\n'.join(part for part in [STATUSES[state(notice)],notice.reason,('Affected services: '+notice.services) if notice.services else '', 'Starts: '+server_time.portal_datetime(notice.starts,config(db,'date_format','yyyy-mm-dd')),('Expected end: '+server_time.portal_datetime(notice.ends,config(db,'date_format','yyyy-mm-dd'))) if notice.ends else '',notice.update_text] if part)
        values={'app_name':config(db,'app_name','Portello'),'username':user.name,'title':notice.title,'details':details,'link':config(db,'public_url').rstrip('/')+'/maintenance','minutes':'30','season':'','_locale':i18n.user_language(db,user)}
        payload={'notification':True,'maintenance_notice':notice.id,'revision':notice.revision,'user_id':user.id,'recipient':user.email,'purpose':'maintenance','values':values}
        db.add(MailJob(payload=encrypt(json.dumps(payload)),attempts=0,next_attempt=int(time.time()),expires=int(time.time())+86400))
        count+=1
    db.commit()
    return count


@router.get('/maintenance')
def public_page(request:Request):
    from .main import require_user,render
    require_user(request)
    return render(request,'maintenance.html',notices=published(request.state.db),notice_state=state)


@router.get('/admin/maintenance/schedule')
def admin_schedule(request:Request):
    from .main import require_admin,render
    require_admin(request)
    return render(request,'maintenance_admin_schedule.html',notices=published(request.state.db),notice_state=state)


@router.get('/admin/maintenance')
def admin_page(request:Request):
    from .main import require_admin,render
    require_admin(request)
    db=request.state.db
    return render(request,'maintenance_admin.html',notices=list(db.scalars(select(MaintenanceNotice).order_by(MaintenanceNotice.updated_at.desc()).limit(100))),deletable_notice_ids=set(db.scalars(select(MaintenanceNotice.id).where(MaintenanceNotice.published.is_(False),~select(MaintenanceMail.notice_id).where(MaintenanceMail.notice_id==MaintenanceNotice.id).exists()))),notice_statuses=STATUSES,notice_state=state,notice_input=input_time,notice_zone=current_zone(),recipient_count=len({u.email.strip().casefold() for u in eligible(db)}),queued_count=min(1000000,max(0,int(request.query_params.get("queued","0")))) if request.query_params.get("queued","").isdigit() else None)


# Imported here after main has initialized its form dependency.
from .main import form

@router.post('/admin/maintenance/save')
def save(request:Request,data=Depends(form)):
    from .main import require_admin,redirect
    require_admin(request);db=request.state.db
    ident=int(data.get('id','0'));old=db.get(MaintenanceNotice,ident) if ident else None
    if ident and not old:raise HTTPException(404,'Notice not found')
    revision=int(data.get('revision','0'))
    if old and revision!=old.revision:raise HTTPException(409,'This notice has changed. Refresh before editing it.')
    title=str(data.get('title','')).strip();reason=str(data.get('reason','')).strip()
    services=str(data.get('services','')).strip();updates=str(data.get('update_text','')).strip()
    if not title or len(title)>160 or '\n' in title or '\r' in title or not reason or len(reason)>5000 or len(updates)>5000 or len(services)>500:raise ValueError('Enter a title and reason within the field limits')
    kind=str(data.get('kind','maintenance'));status=str(data.get('status','scheduled'));zone=current_zone()
    if data.get('notice_timezone',zone)!=zone:raise HTTPException(409,'The portal timezone changed. Reload this page before saving.')
    if kind not in ('maintenance','incident') or status not in STATUSES:raise ValueError('Invalid notice type or status')
    if zone not in server_time.timezone_choices():raise ValueError('Choose a valid timezone')
    starts=parse_local(data.get('starts',''),zone)
    if starts is None:
        if kind=='maintenance':raise ValueError('Enter the scheduled start date and time')
        starts=int(time.time())
    ends=parse_local(data.get('ends',''),zone)
    if ends is not None and ends<=starts:raise ValueError('Expected end must be after the start')
    if kind=='incident' and status=='scheduled':status='in_progress'
    values=dict(title=title,reason=reason,services=services,kind=kind,status=status,starts=starts,ends=ends,timezone=zone,update_text=updates,published=data.get('published')=='on',revision=revision+1 if old else 1,updated_at=int(time.time()))
    if old:
        result=db.execute(update(MaintenanceNotice).where(MaintenanceNotice.id==ident,MaintenanceNotice.revision==revision).values(**values))
        if result.rowcount!=1:raise HTTPException(409,'This notice has changed. Refresh before editing it.')
    else:db.add(MaintenanceNotice(**values))
    db.commit()
    return redirect('/admin/maintenance')


@router.post('/admin/maintenance/{ident}/notify')
def email_notice(request:Request,ident:int,data=Depends(form)):
    from .main import require_admin,redirect
    require_admin(request);db=request.state.db;notice=db.get(MaintenanceNotice,ident)
    if not notice:raise HTTPException(404,'Notice not found')
    if int(data.get('revision','0'))!=notice.revision:raise HTTPException(409,'The notice changed. Refresh before notifying users.')
    if data.get('confirm')!='on':raise ValueError('Confirm sending this notice to users')
    return redirect('/admin/maintenance?queued='+str(notify(db,notice)))


@router.post('/admin/maintenance/{ident}/delete')
def delete_notice(request:Request,ident:int,data=Depends(form)):
    from .main import require_admin,redirect
    require_admin(request);db=request.state.db
    if not db.get(MaintenanceNotice,ident):raise HTTPException(404,'Notice not found')
    result=db.execute(delete(MaintenanceNotice).where(MaintenanceNotice.id==ident,MaintenanceNotice.revision==int(data.get('revision','0')),MaintenanceNotice.published.is_(False),~select(MaintenanceMail.notice_id).where(MaintenanceMail.notice_id==MaintenanceNotice.id).exists()).execution_options(synchronize_session=False))
    if result.rowcount!=1:raise HTTPException(409,'Only an unchanged draft with no queued or sent advisory emails can be deleted. Refresh this page.')
    db.commit()
    return redirect('/admin/maintenance')
