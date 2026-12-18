"""CI smoke verifies actual remote email state rather than translated UI copy."""
import httpx
import pytest
from scripts import smoke


def test_seerr_smoke_waits_for_persisted_email(monkeypatch):
    original=httpx.Client;seen=[]
    def handler(request):
        assert request.url.path=='/seerr/api/v1/user/2/settings/main'
        assert request.headers['X-Api-Key']=='demo-seerr-key'
        seen.append(request)
        return httpx.Response(200,json={'email':'initial@example.com' if len(seen)==1 else 'demo@example.com'})
    monkeypatch.setattr(smoke.httpx,'Client',lambda **kwargs:original(transport=httpx.MockTransport(handler),**kwargs))
    monkeypatch.setattr(smoke.time,'sleep',lambda seconds:None)
    smoke.wait_seerr_email('http://mock-services.test','demo@example.com')
    assert len(seen)==2


def test_seerr_smoke_does_not_accept_an_unpropagated_email(monkeypatch):
    original=httpx.Client
    monkeypatch.setattr(smoke.httpx,'Client',lambda **kwargs:original(transport=httpx.MockTransport(lambda request:httpx.Response(200,json={'email':'wrong@example.com'})),**kwargs))
    clock=iter([0,0,2]);monkeypatch.setattr(smoke.time,'monotonic',lambda:next(clock))
    monkeypatch.setattr(smoke.time,'sleep',lambda seconds:None)
    with pytest.raises(AssertionError,match='not persisted'):smoke.wait_seerr_email('http://mock-services.test','demo@example.com',timeout=1)
