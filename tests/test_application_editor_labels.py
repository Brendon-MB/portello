from app.applications import catalog
from app.db import SessionLocal
from app.models import MenuItem
from test_portal import setup


def test_editor_distinguishes_builtin_and_custom_sonarr_without_renaming_tiles(client):
    setup(client)
    with SessionLocal() as db:
        item=MenuItem(label='Sonarr',url='http://sonarr.test',position=10)
        db.add(item);db.commit()
        custom='menu:'+str(item.id)
        entries={app['key']:app for app in catalog(db,editor=True)}
        assert entries['sonarr']['editor_label']=='Sonarr · Built-in'
        assert entries[custom]['editor_label']=='Sonarr · Custom link'
        assert entries['sonarr']['name']==entries[custom]['name']=='Sonarr'
        assert all('editor_label' not in app for app in catalog(db))
