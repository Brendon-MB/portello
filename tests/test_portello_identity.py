import importlib.util
from pathlib import Path
import sqlalchemy as sa


def test_identity_migration_preserves_custom_branding_and_accounts(monkeypatch):
    path = Path(__file__).parents[1] / 'migrations/versions/0036_portello_identity.py'
    spec = importlib.util.spec_from_file_location('identity_migration', path)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    engine = sa.create_engine('sqlite://')
    with engine.begin() as db:
        db.execute(sa.text('CREATE TABLE config (key TEXT PRIMARY KEY, value TEXT)'))
        db.execute(sa.text('CREATE TABLE users (id INTEGER, name TEXT)'))
        db.execute(sa.text('CREATE TABLE permission_groups (id INTEGER, access_policy TEXT)'))
        db.execute(sa.text('CREATE TABLE group_baselines (user_id INTEGER, "values" TEXT)'))
        db.execute(sa.text('INSERT INTO permission_groups VALUES (1, :policy)'), {'policy':'{"gatearr_admin":true,"tools":["sonarr"]}'})
        db.execute(sa.text('INSERT INTO group_baselines VALUES (1, :policy)'), {'policy':'{"gatearr_admin":false}'})
        db.execute(sa.text("INSERT INTO users VALUES (1, 'Example User')"))
        for key, value in [('app_name','Example Media Network'),('logo','/media/icons/custom.png'),('page','{"logo":"/static/gatearr-logo.png"}'),('release_check','old')]:
            db.execute(sa.text('INSERT INTO config VALUES (:key,:value)'), {'key':key,'value':value})
        monkeypatch.setattr(migration.op, 'get_bind', lambda:db)
        migration.upgrade()
        values=dict(db.execute(sa.text('SELECT key,value FROM config')).all())
        assert values['app_name']=='Example Media Network'
        import json
        assert json.loads(db.execute(sa.text('SELECT access_policy FROM permission_groups')).scalar()) == {'portello_admin':True,'tools':['sonarr']}
        assert json.loads(db.execute(sa.text('SELECT "values" FROM group_baselines')).scalar()) == {'portello_admin':False}
        assert values['logo']=='/media/icons/custom.png'
        assert '/static/portello-logo.png' in values['page']
        assert 'release_check' not in values
        assert db.execute(sa.text('SELECT name FROM users')).scalar()=='Example User'
        db.execute(sa.text("UPDATE config SET value='Gatearr' WHERE key='app_name'"))
        migration.upgrade()
        assert db.execute(sa.text("SELECT value FROM config WHERE key='app_name'")).scalar()=='Portello'
