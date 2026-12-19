import json,time
from sqlalchemy import select
from app.db import SessionLocal
from app.models import AuditEvent,User
from test_portal import setup,logout,login_user


def test_activity_tabs_filter_before_pagination_and_preserve_filter_links(client):
    setup(client)
    with SessionLocal() as db:
        admin=db.scalar(select(User).where(User.admin.is_(True)))
        for category,marker,action in [('user','user-filter-marker','POST /account/preferences'),('admin','admin-filter-marker','POST /admin/settings'),('maintenance','maintenance-filter-marker','POST /admin/maintenance/save')]:
            db.add(AuditEvent(at=int(time.time()),actor_id=admin.id,subject_id=None,action=action,outcome=200,detail=json.dumps({'category':category,'actor':'Example','changes':marker})))
        db.add(AuditEvent(at=int(time.time()),actor_id=None,subject_id=None,action='POST /admin/maintenance/save',outcome=200,detail='legacy-maintenance-marker'))
        db.commit()
    general=client.get('/admin/activity').text
    for marker in ['user-filter-marker','admin-filter-marker','maintenance-filter-marker','legacy-maintenance-marker']:assert marker in general
    user=client.get('/admin/activity?filter=user').text
    assert 'user-filter-marker' in user and 'admin-filter-marker' not in user and 'maintenance-filter-marker' not in user
    admin=client.get('/admin/activity?filter=admin').text
    assert 'admin-filter-marker' in admin and 'maintenance-filter-marker' in admin and 'user-filter-marker' not in admin
    maintenance=client.get('/admin/activity?filter=maintenance').text
    assert 'maintenance-filter-marker' in maintenance and 'legacy-maintenance-marker' in maintenance
    assert 'admin-filter-marker' not in maintenance and 'user-filter-marker' not in maintenance
    assert '<th>Initiating account</th>' in maintenance
    assert 'filter=maintenance&amp;all=' in maintenance
    assert 'filter=maintenance' in maintenance.split('Older')[0]
    assert 'General' in maintenance and 'User' in maintenance and 'Admin' in maintenance and 'Email' in maintenance and 'Maintenance' in maintenance
    assert client.get('/admin/activity?filter=invalid').status_code==400
    assert client.get('/admin/activity?before=invalid').status_code==422
    logout(client);login_user(client)
    assert client.get('/admin/activity?filter=maintenance').status_code==403


def test_log_period_and_literal_search_are_applied_before_pagination(client):
    import time
    from app.models import MailDelivery
    setup(client)
    now=int(time.time())
    with SessionLocal() as db:
        for days in [2,15,45,75]:
            db.add(AuditEvent(at=now-days*86400,actor_id=None,subject_id=None,action='POST /account/preferences',outcome=200,detail=json.dumps({'category':'user','changes':f'period-marker-{days} literal%needle'})))
        for index in range(55):
            db.add(MailDelivery(at=now,recipient='sample@example.com',subject='matching%subject',purpose='invite',context='transactional',state='accepted',error=''))
        db.add(MailDelivery(at=now-45*86400,recipient='older@example.com',subject='older marker',purpose='invite',context='transactional',state='accepted',error=''));db.commit()
    for period,shown in [(7,[2]),(30,[2,15]),(60,[2,15,45]),(90,[2,15,45,75])]:
        page=client.get('/admin/activity',params={'filter':'user','days':period,'q':'literal%needle'}).text
        for days in [2,15,45,75]:assert (f'period-marker-{days}' in page)==(days in shown)
        assert f'days={period}' in page and 'q=literal%25needle' in page
    assert 'period-marker-' not in client.get('/admin/activity',params={'q':'literal_needle'}).text
    email=client.get('/admin/activity/mail',params={'days':7,'q':'matching%subject'}).text
    assert 'matching%subject' in email and 'older marker' not in email
    assert 'q=matching%25subject' in email and 'before=' in email
    assert 'older marker' in client.get('/admin/activity/mail',params={'days':60,'q':'older marker'}).text
    assert client.get('/admin/activity?days=10').status_code==400
    assert client.get('/admin/activity/mail?days=10').status_code==400
    assert client.get('/admin/activity',params={'q':'x'*201}).status_code==400
