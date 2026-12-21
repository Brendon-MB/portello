from fastapi import APIRouter,Request,Depends,HTTPException
from .main import form,require_user,redirect,limit
from .mailer import config
from .integrations import queue_user,enabled

router=APIRouter()

@router.post('/account/preferences')
def preferences(request: Request,data=Depends(form)):
    user=require_user(request)
    if not user.emby_id:raise HTTPException(403,'Emby account required')
    if not user.email:raise HTTPException(400,'Verify your email address before changing your preferences')
    db=request.state.db
    limit(request,'preferences',str(user.id),maximum=20)
    service=data.get('service')
    if config(db,'smtp_host') and service=='seerr' and __import__('app.seerr_permissions',fromlist=['configured']).configured(db) and __import__('app.group_access',fromlist=['seerr_allowed']).seerr_allowed(db,user) and config(db,'seerr_notification_mode','unmanaged')=='optional':
        user.seerr_notifications=data.get('enabled')=='on'
    else:raise HTTPException(403,'This preference is managed by the administrator')
    user.preferences_version+=1
    db.commit()
    queue_user(db,user,force=True)
    return redirect('/account')

@router.post('/account/notifications')
def notifications(request:Request,data=Depends(form)):
    user=require_user(request);db=request.state.db
    limit(request,'notification_preferences',str(user.id),maximum=20)
    if not user.email or not config(db,'smtp_host'):raise HTTPException(409,'Verify your email address before changing your preferences')
    if (data.get('newsletter_viewing')=='on' or data.get('newsletter_recent')=='on' or data.get('newsletter_viewing_30')=='on' or data.get('newsletter_recent_30')=='on') and not user.email_verified:raise HTTPException(409,'Verify your email address before changing your preferences')
    from .tracearr import configured as tracearr_ready
    from .seerr_permissions import configured as seerr_ready
    from .group_access import seerr_allowed
    from .widgets import preference
    manage_requests=seerr_ready(db) and seerr_allowed(db,user) and config(db,'seerr_notification_mode')=='optional'
    has_seasons=tracearr_ready(db)
    row=preference(db,user)
    before=(user.seerr_notifications,row.email,bool(row.newsletter_viewing),bool(row.newsletter_recent),bool(row.newsletter_viewing_30),bool(row.newsletter_recent_30))
    if manage_requests:user.seerr_notifications=data.get('requests')=='on'
    if has_seasons:row.seasons=True;row.email=data.get('seasons_email')=='on'
    row.newsletter_viewing=data.get('newsletter_viewing')=='on'
    row.newsletter_recent=data.get('newsletter_recent')=='on'
    row.newsletter_viewing_30=data.get('newsletter_viewing_30')=='on'
    row.newsletter_recent_30=data.get('newsletter_recent_30')=='on'
    after=(user.seerr_notifications,row.email,row.newsletter_viewing,row.newsletter_recent,row.newsletter_viewing_30,row.newsletter_recent_30)
    if before!=after:user.preferences_version+=1
    details=['Viewing Roundup: '+('On' if row.newsletter_viewing else 'Off'),'Recently Added: '+('On' if row.newsletter_recent else 'Off')]
    details.extend(['Viewing Roundup (30 days): '+('On' if row.newsletter_viewing_30 else 'Off'),'Recently Added (30 days): '+('On' if row.newsletter_recent_30 else 'Off')])
    if has_seasons:details.append('New seasons: '+('On' if row.email else 'Off'))
    if manage_requests:details.append('Requests: '+('On' if user.seerr_notifications else 'Off'))
    request.state.audit_detail='; '.join(details)
    db.commit()
    if manage_requests:queue_user(db,user,force=True)
    return redirect('/account?tab=notifications')



def available_notifications(db,user):
    from .seerr_permissions import configured as seerr_ready
    from .tracearr import configured as tracearr_ready
    from .group_access import seerr_allowed
    if not user or not user.emby_id or not config(db,'smtp_host'):return {}
    return {'requests':seerr_ready(db) and seerr_allowed(db,user) and config(db,'seerr_notification_mode')=='optional','seasons':tracearr_ready(db),'newsletter_viewing':True,'newsletter_recent':True,'newsletter_viewing_30':True,'newsletter_recent_30':True}
