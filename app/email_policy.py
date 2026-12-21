"""Shared defaults and immutable per-token email link lifetimes."""
import os
from .mailer import config

def verification_default():
    return 'false' if os.getenv('PORTELLO_DEMO','').lower()=='true' else 'true'

def link_minutes(db):
    try:value=int(config(db,'email_link_minutes','30'))
    except ValueError:return 30
    return value if 5<=value<=1440 else 30

def pending_link(db,user):
    import time
    from sqlalchemy import select
    from .models import Token
    return db.scalar(select(Token).where(Token.user_id==user.id,Token.purpose=='verify',Token.used.is_(False),Token.expires>int(time.time()),Token.version==user.version).order_by(Token.expires.desc()).limit(1))


def link_state(user, pending=None):
    """Existing portal profiles use email confirmation, including first addresses."""
    return {'purpose':'verify',
            'ready_label':'Send Confirmation',
            'label':'Confirmation Pending' if pending else 'Send Confirmation',
            'expires':pending.expires if pending else None}
