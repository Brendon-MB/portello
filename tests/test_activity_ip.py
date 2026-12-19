import json
from types import SimpleNamespace
from fastapi.testclient import TestClient
from sqlalchemy import select
from app import main
from app.audit import normalise_ip,request_ip
from app.db import SessionLocal
from app.models import AuditEvent
from test_portal import setup,logout,post


def test_peer_ip_is_recorded_for_anonymous_requests_and_forwarded_header_is_not_trusted(client):
    with TestClient(main.app,client=('198.51.100.23',50000)) as remote:
        setup(remote);logout(remote)
        remote.headers['X-Forwarded-For']='203.0.113.99'
        remote.headers['Forwarded']='for=203.0.113.99'
        assert post(remote,'/login',{'name':'unknown','password':'wrong'}).status_code==401
        with SessionLocal() as db:
            event=db.scalar(select(AuditEvent).where(AuditEvent.action=='POST /login').order_by(AuditEvent.id.desc()))
            detail=json.loads(event.detail)
            assert event.actor_id is None and detail['ip']=='198.51.100.23'
        post(remote,'/login',{'name':'Owner','password':'AdminPassword123!'})
        for tab in ('general','user','admin'):
            page=remote.get('/admin/activity',params={'filter':tab}).text
            assert 'activity-table-centred' in page and 'class="activity-action"' in page
            assert '<th>IP address</th>' in page
        search=remote.get('/admin/activity',params={'filter':'user','q':'198.51.100.23'}).text
        assert '198.51.100.23' in search
        maintenance=remote.get('/admin/activity?filter=maintenance').text
        assert 'activity-table-centred' not in maintenance and '<th>IP address</th>' not in maintenance


def test_ip_normalization_and_historical_entries(client):
    assert normalise_ip('2001:0db8:0:0::1')=='2001:db8::1'
    assert normalise_ip('invalid\nforged') is None
    assert request_ip(SimpleNamespace(client=None)) is None
    setup(client)
    from app.audit import record
    record(None,None,'POST /forgot',200,'legacy-like entry without IP')
    page=client.get('/admin/activity?filter=user').text
    assert 'legacy-like entry without IP' in page
    assert '<td class="activity-ip">—</td>' in page
