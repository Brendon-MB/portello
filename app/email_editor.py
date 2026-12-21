"""Localized email editor and unified account language settings."""
from html import escape
from fastapi import APIRouter,Request,Depends,HTTPException
from .main import form,require_admin,require_user,render,redirect,set_config,admin_mail_limit
from .models import User
from .mailer import config,DEFAULTS,mail_template,html_source,send
from .settings import settings
from .rich_mail import clean,validate,interpolate,plain,document
from . import i18n
from .variables import EMAIL_TEMPLATE_VARIABLES

router=APIRouter()
ALL_PURPOSES={'new_season':'New Season Notification'}
PURPOSES={'maintenance':'Maintenance and Service Updates','verify':'Address Verification','reset':'Password Recovery','email_changed':'Email Changed Notification','password_changed':'Password Changed Notification'}

def system_purposes(db):
    return dict(PURPOSES)

def purposes(db):
    return {**PURPOSES,**ALL_PURPOSES}

def editor_purposes(db,purpose):
    if purpose not in ALL_PURPOSES:return system_purposes(db)
    from .newsletters import TYPES
    return {**{'newsletter:'+key:label for key,label in TYPES.items()},**ALL_PURPOSES}

def language(request,value,all=False):
    if value not in i18n.languages(request.state.db,all=all):raise ValueError('Invalid language')
    return value

def value(db,key,locale):
    purpose,part=key.rsplit('_',1)
    source=html_source(db,purpose) if part=='html' else config(db,key,DEFAULTS[key])
    return i18n.content(db,'mail:'+purpose+':'+part,source,locale)

def editor(request,purpose,locale,subject=None,html=None,notice='',notice_kind='success',retry_seconds=0):
    db=request.state.db
    saved_subject=value(db,purpose+'_subject',locale)
    saved_html=clean(value(db,purpose+'_html',locale))
    subject=saved_subject if subject is None else subject
    if html is None:
        html=saved_html
    html=clean(html)
    sample={'app_name':config(db,'app_name',settings.app_name),'username':'Alex','minutes':str(__import__('app.email_policy',fromlist=['link_minutes']).link_minutes(db)),'series_title':'Fargo','season':'5','maintenance_title':'Scheduled maintenance','maintenance_reason':'Example maintenance reason.','link':config(db,'public_url',settings.public_url)+('/reset?token=preview' if purpose=='reset' else '/library/open/preview' if purpose=='new_season' else '/maintenance' if purpose=='maintenance' else '/verify-email?token=preview')}
    try:preview=document(interpolate(html,sample))
    except (KeyError,ValueError):preview=document('<p>Update unsupported template variables before previewing or sending.</p>')
    dirty=subject!=saved_subject or html!=saved_html
    publication='error' if notice_kind=='error' else 'draft' if dirty else 'published'
    return render(request,'mail_editor.html',edit_locale=locale,mail_variables=EMAIL_TEMPLATE_VARIABLES[purpose],mail_languages=i18n.languages(db),purpose=purpose,purposes=editor_purposes(db,purpose),subject=subject,html=html,mail_preview=preview,mail_publication_state=publication,mail_draft_dirty=dirty,notice=notice,notice_kind=notice_kind,retry_seconds=retry_seconds,edit_language_name=i18n.languages(db)[locale],mail_link_required=__import__('app.rich_mail',fromlist=['requires_link']).requires_link(purpose),source_stamp=i18n.source_hash(config(db,purpose+'_subject',DEFAULTS[purpose+'_subject'])+'\n'+html_source(db,purpose)))

@router.get('/admin/mail-editor')
def page(request:Request):
    require_admin(request)
    purpose=request.query_params.get('purpose','verify')
    if purpose.startswith('newsletter:'):
        from .newsletters import TYPES
        from urllib.parse import urlencode
        ident=purpose.partition(':')[2]
        if ident not in TYPES:raise HTTPException(404,'Newsletter not found')
        locale=language(request,request.query_params.get('mail_locale',i18n.default_language(request.state.db)))
        return redirect('/admin/newsletters/'+ident+'?'+urlencode({'mail_locale':locale}))
    if purpose not in purposes(request.state.db):raise HTTPException(404,'Template not found')
    locale=request.query_params.get('mail_locale',i18n.default_language(request.state.db))
    if locale not in i18n.languages(request.state.db):return redirect('/admin/mail-editor?purpose='+purpose+'&mail_locale='+i18n.default_language(request.state.db))
    return editor(request,purpose,locale)

@router.post('/admin/mail-editor')
def save(request:Request,data=Depends(form)):
    admin=require_admin(request)
    purpose=str(data.get('purpose','verify'))
    if purpose not in purposes(request.state.db):raise ValueError('Template not found')
    locale=language(request,data.get('mail_locale',i18n.default_language(request.state.db)),all=False)
    stamp=i18n.source_hash(config(request.state.db,purpose+'_subject',DEFAULTS[purpose+'_subject'])+'\n'+html_source(request.state.db,purpose))
    if data.get('source_hash') and data['source_hash']!=stamp:raise HTTPException(409,'The source text has changed. Reload the translation page.')
    subject=validate(str(data.get('subject','')),subject=True)
    html=validate(str(data.get('html','')),html=True,purpose=purpose)
    if len(html)>50000:
        raise HTTPException(400,'Email template must contain at most 50,000 characters after formatting.')
    action=data.get('action','save')
    request.state.audit_action={'save':'mail.template.save','preview':'mail.template.preview','test':'mail.template.test'}.get(action,'mail.template.action')
    request.state.audit_detail='Template: '+purposes(request.state.db)[purpose]+' ('+purpose+')\nLanguage: '+locale+'\nAction: '+str(action)
    if action=='preview':return editor(request,purpose,locale,subject,html)
    if action=='test':
        try:
            admin_mail_limit(request)
        except HTTPException as exc:
            if exc.status_code != 429:
                raise
            seconds = int((exc.headers or {}).get('Retry-After', '900'))
            message = i18n.translate('No test email sent. Too many email test attempts. Try again in {seconds} seconds.', locale).format(seconds=seconds)
            response=editor(request,purpose,locale,subject,html,message,'error',seconds)
            response.status_code=429
            response.headers.update(exc.headers or {})
            return response
        # Render without saving the draft or producing a real verification token.
        # Use a nested transaction so the regular SMTP path can send this unsaved draft.
        db=request.state.db
        send_failed=False
        with db.begin_nested() as transaction:
            if locale=='en' and i18n.default_language(request.state.db)=='en':
                set_config(db,purpose+'_subject',subject);set_config(db,purpose+'_html',html)
            else:
                i18n.store_content(db,'mail:'+purpose+':subject',config(db,purpose+'_subject',DEFAULTS[purpose+'_subject']),locale,subject)
                i18n.store_content(db,'mail:'+purpose+':html',html_source(db,purpose),locale,html)
            db.flush()
            try:send(db,admin.email,purpose,{'app_name':config(db,'app_name',settings.app_name),'username':admin.name,'link':config(db,'public_url',settings.public_url)+('/reset?token=preview' if purpose=='reset' else '/library/open/preview' if purpose=='new_season' else '/maintenance' if purpose=='maintenance' else '/verify-email?token=preview'),'minutes':str(__import__('app.email_policy',fromlist=['link_minutes']).link_minutes(db)),'series_title':'Fargo','season':'5','maintenance_title':'Scheduled maintenance','maintenance_reason':'Example maintenance reason.','_locale':locale,'_allow_disabled':True,'_mail_context':'template_test'})
            except Exception:
                send_failed=True
            finally:
                if transaction.is_active:transaction.rollback()
        if send_failed:
            response=editor(request,purpose,locale,subject,html,'Test email failed. Check the Email log and SMTP settings.','error')
            response.status_code=503
            return response
        return editor(request,purpose,locale,subject,html,'Test email sent. The draft has not been saved.')
    if action!='save':raise ValueError('Invalid action')
    db=request.state.db
    if locale=='en' and i18n.default_language(request.state.db)=='en':
        for part,item in {'subject':subject,'html':html,'body':plain(html)}.items():set_config(db,purpose+'_'+part,item)
    else:
        for part,item in {'subject':subject,'html':html,'body':plain(html)}.items():
            source=html_source(db,purpose) if part=='html' else config(db,purpose+'_'+part,DEFAULTS[purpose+'_'+part])
            i18n.store_content(db,'mail:'+purpose+':'+part,source,locale,item)
    request.state.db.commit()
    return redirect('/admin/mail-editor?purpose='+purpose+'&mail_locale='+locale+'&saved=1')

@router.post('/account/language')
def account_language(request:Request,data=Depends(form)):
    user=require_user(request)
    i18n.require_personal_language(request.state.db)
    user.locale=language(request,data.get('locale',i18n.default_language(request.state.db)))
    user.preferences_version+=1
    request.state.db.commit()
    from .integrations import queue_user
    queue_user(request.state.db,user,force=True)
    return redirect('/account?saved=language')

@router.post('/admin/users/{local_id}/language')
def member_language(request:Request,local_id:int,data=Depends(form)):
    require_admin(request)
    user=request.state.db.get(User,local_id)
    if not user or not user.emby_id:raise HTTPException(404,'Emby account not found')
    i18n.require_personal_language(request.state.db)
    user.locale=language(request,data.get('locale',i18n.default_language(request.state.db)))
    user.preferences_version+=1
    request.state.db.commit()
    from .integrations import queue_user
    queue_user(request.state.db,user,force=True)
    return redirect('/admin/users/'+str(local_id)+'?saved=language')
