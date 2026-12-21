"""Portello's independent version history and upgrades from retired beta labels."""
import json
from app import main, versioning
from app.db import SessionLocal
from app.release import VERSION, CHANGELOG
from app.release_history import grouped
from test_portal import setup


def test_retired_beta_cache_does_not_offer_a_downgrade(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db, 'release_check', json.dumps({'state':'success','version':'0.8.8','available':True}))
        db.commit()
        assert not versioning.status(db)['available']
        main.set_config(db, 'release_check', json.dumps({'state':'success','version':'0.2.5','available':False}))
        db.commit()
        assert versioning.status(db)['available']


def test_retired_versions_compare_to_their_corrected_portello_history():
    assert versioning.number(VERSION) >= (0, 2, 2)
    assert versioning.release_number('v0.8.0') == (0, 1, 0)
    assert versioning.release_number('0.8.6') == (0, 1, 6)
    assert versioning.release_number('v0.8.7') == (0, 2, 0)
    assert versioning.release_number('0.8.8') == (0, 2, 1)
    assert versioning.release_number('0.7.6') < versioning.number(VERSION)
    assert versioning.release_number('0.3.0') > versioning.number(VERSION)


def test_history_is_portello_only_and_does_not_link_invented_tags(client):
    setup(client)
    assert [e['version'] for e in CHANGELOG] == ['0.2.4','0.2.3','0.2.2','0.2.1','0.2.0',*[f'0.1.{n}' for n in range(6,-1,-1)]]
    assert [g['version'] for g in grouped(CHANGELOG, VERSION)] == ['0.2','0.1']
    page=client.get('/admin/updates').text
    assert '/portello/releases/tag/v0.2.2' in page
    assert '/portello/releases/tag/v0.2.0' not in page
    assert '/gatearr/releases/' not in page
