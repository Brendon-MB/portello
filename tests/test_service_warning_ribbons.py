import json
import time
from app import custom_link_health
from app.application_status import ribbon_colour
from app.db import SessionLocal
from app.models import MenuItem, PortalCache
from test_portal import setup
from test_application_behavior import state, write


def test_page_ribbon_toggle_preserves_tile_warnings(client):
    setup(client)
    with SessionLocal() as db:
        item=MenuItem(label='Wizarr',url='http://wizarr.test',monitor_status=True,position=1)
        db.add(item);db.commit();key='menu:'+str(item.id)
        db.add(PortalCache(key=custom_link_health.cache_key(item),data=json.dumps({'state':'offline'}),checked_at=int(time.time())));db.commit()
    layout,revision=state()
    layout['blocks']=[dict(id='apps',kind='applications',region='main',span=12,order=10,columns=1,applications=[key],show_status=True,warn_on_problem=True)]
    assert write(client,layout,revision).status_code==200
    html=client.get('/home').text
    assert 'service-warning-ribbon' in html and '--service-colour:#dc3545' in html
    layout,revision=state();layout['show_service_notices']=False
    assert write(client,layout,revision).status_code==200
    html=client.get('/home').text
    assert 'service-warning-ribbon' not in html
    assert 'data-application-warning="'+key+'"' in html
    assert 'data-application-health="'+key+'"' in html


def test_service_colours_have_safe_brand_and_custom_fallbacks():
    assert ribbon_colour(dict(key='access:emby',name='Media'))=='#52b54b'
    assert ribbon_colour(dict(key='access:seerr',name='Requests'))=='#8b5cf6'
    assert ribbon_colour(dict(key='menu:1',name='Prowlarr'))=='#f58235'
    assert ribbon_colour(dict(key='menu:2',name='Unknown application'))=='#64748b'
