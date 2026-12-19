"""Mailbox ownership is required independently of the sign-in method."""
from .security import email_ok

PATH='/account/verify-required'


def enforced(db,user):
    from .mailer import config
    from .email_policy import verification_default
    return config(db,'force_email_verification',verification_default())=='true' and required(user)


def required(user):
    if not user:return False
    try:address=email_ok(user.email or '')
    except ValueError:return True
    return not user.email_verified or address!=user.email


def permitted(request):
    path=request.url.path
    if path in (PATH,'/account/email','/verify-email','/forgot','/reset','/logout','/language','/account/language','/account/theme','/theme.css','/support/stop') or path.startswith('/avatars/'):
        return True
    # Administrators must be able to repair mail delivery and finish initial setup.
    actor=request.state.actor
    if actor and actor.admin:
        if path in ('/admin/emails','/admin/email-settings','/admin/smtp','/admin/smtp-test','/admin/smtp-connection-test'):return True
        from .mailer import config
        if config(request.state.db,'onboarding_required')=='true' and (path=='/admin/setup' or path.startswith('/admin/setup/')):return True
    return False


def pending(db,user):
    from sqlalchemy import select
    from .models import Token
    from .main import now
    return db.scalar(select(Token.email).where(Token.user_id==user.id,Token.purpose=='verify',Token.used.is_(False),Token.expires>now(),Token.version==user.version).order_by(Token.expires.desc()).limit(1))
