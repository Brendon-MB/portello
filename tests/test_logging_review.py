import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware
from app import main
from app.audit import action_label
from app.db import SessionLocal
from app.models import AuditEvent
from test_portal import setup,post,logout


@pytest.mark.parametrize('action,label',[
    ('POST /captcha/login/challenge','CAPTCHA challenge requested'),
    ('POST /captcha/forgot/redeem','CAPTCHA response checked'),
    ('POST /login','Sign-in requested'),
    ('POST /language','Display language selected'),
    ('POST /unknown','Request · POST /unknown'),
    ('PUT /admin/settings','Request · PUT /admin/settings'),
    ('captcha.rejected','CAPTCHA response rejected'),
    ('captcha.accepted','CAPTCHA response accepted'),
    ('account.email.unchanged','Account email unchanged'),
])
def test_labels_do_not_invent_settings_changes(action,label):
    assert action_label(action)==label


@pytest.mark.parametrize('peer,expected',[('172.22.0.1','203.0.113.17'),('198.51.100.10','198.51.100.10')])
def test_only_trusted_proxy_can_supply_forwarded_client_ip(client,peer,expected):
    app=ProxyHeadersMiddleware(main.app,trusted_hosts=['127.0.0.1','172.22.0.1'])
    with TestClient(app,client=(peer,50000)) as remote:
        setup(remote);logout(remote)
        remote.headers['X-Forwarded-For']='203.0.113.17'
        assert post(remote,'/login',{'name':'unknown','password':'wrong'}).status_code==401
        with SessionLocal() as db:
            event=db.scalar(select(AuditEvent).where(AuditEvent.action=='POST /login').order_by(AuditEvent.id.desc()))
            detail=json.loads(event.detail)
            assert detail['ip']==expected and event.actor_id is None
            assert 'wrong' not in event.detail


def test_unhandled_failure_is_audited_without_exception_text(client,caplog):
    path='/admin/logging-review-failure'
    async def failure():raise RuntimeError('private-token-and-password')
    main.app.add_api_route(path,failure,methods=['GET'])
    try:
        with TestClient(main.app,raise_server_exceptions=False) as remote:
            setup(remote)
            assert remote.get(path).status_code==500
        with SessionLocal() as db:
            event=db.scalar(select(AuditEvent).where(AuditEvent.action=='GET '+path).order_by(AuditEvent.id.desc()))
            assert event.outcome==500 and event.actor_id is not None
            assert 'RuntimeError' in event.detail and 'private-token-and-password' not in event.detail
        assert 'private-token-and-password' not in caplog.text
    finally:
        main.app.router.routes[:]=[route for route in main.app.router.routes if getattr(route,'path',None)!=path]


def test_audit_storage_failure_does_not_misreport_committed_action(client,monkeypatch,caplog):
    from app import audit
    from app.models import Config
    setup(client)
    def unavailable(*args,**kwargs):raise RuntimeError('private database exception text')
    monkeypatch.setattr(audit,'record',unavailable)
    assert post(client,'/admin/settings',{'app_name':'Committed name','public_url':'http://testserver'},'/admin/branding').status_code==303
    with SessionLocal() as db:assert db.get(Config,'app_name').value=='Committed name'
    assert 'Unable to persist activity metadata' in caplog.text
    assert 'private database exception text' not in caplog.text


@pytest.mark.parametrize('accepted',[True,False])
def test_captcha_audit_records_actual_challenge_result_without_secrets(client,monkeypatch,accepted):
    import time
    from app import captcha
    setup(client)
    monkeypatch.setattr(captcha,'enabled',lambda *a:True)
    monkeypatch.setattr(captcha,'call',lambda *a,**k:{'success':accepted,'nonce':'private-captcha-nonce','token':'private-captcha-token','expires':(int(time.time())+100)*1000})
    response=client.post('/captcha/login/redeem',json={},headers={'Origin':'http://testserver'})
    assert response.status_code==200
    action='captcha.accepted' if accepted else 'captcha.rejected'
    with SessionLocal() as db:
        event=db.scalar(select(AuditEvent).where(AuditEvent.action==action).order_by(AuditEvent.id.desc()))
        assert event is not None
        assert 'CAPTCHA purpose: login' in event.detail
        assert 'private-captcha-token' not in event.detail and 'private-captcha-nonce' not in event.detail
