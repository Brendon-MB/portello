from copy import deepcopy
from datetime import datetime,timezone
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch
import pytest
import sqlalchemy as sa
from app import main,portal,server_time
from app.db import SessionLocal
from app.models import Config,User,MailDelivery
from test_portal import setup,post
from test_maintenance_notices import create


@pytest.mark.parametrize('choice,expected',[('dd-mm-yyyy','03-02-2030'),('yyyy-mm-dd','2030-02-03'),('mm-dd-yyyy','02-03-2030'),('dd/mm/yyyy','03/02/2030'),('mm/dd/yyyy','02/03/2030')])
def test_global_format_handles_dates_and_timestamps_without_changing_logs(monkeypatch,choice,expected):
    monkeypatch.setenv('TZ','UTC')
    monkeypatch.setattr(server_time,'selected_timezone','')
    timestamp=datetime(2030,2,3,9,tzinfo=timezone.utc).timestamp()
    assert server_time.portal_date('2030-02-03',choice)==expected
    assert server_time.portal_datetime(timestamp,choice)==expected+' 09:00:00 UTC'
    assert server_time.local_timestamp(timestamp)=='2030-02-03 09:00:00 UTC'


def test_identity_setting_controls_maintenance_and_activity_labels(client):
    setup(client)
    result=post(client,'/admin/settings',{'app_name':'Portello','public_url':'http://testserver','server_timezone':'UTC','date_format':'dd/mm/yyyy'},'/admin/branding')
    assert result.status_code==303
    page=client.get('/admin/branding').text
    assert 'identity-locale-grid' in page and 'name="date_format"' in page
    assert '<option value="dd/mm/yyyy" selected>' in page
    create(client,starts='2030-02-03T09:00',ends='2030-02-03T11:00')
    assert '03/02/2030 09:00:00 UTC' in client.get('/maintenance').text
    with SessionLocal() as db:
        user=db.scalar(sa.select(User).where(User.admin.is_(True)))
        layout=deepcopy(portal.DEFAULT)
        layout['blocks']=[dict(id='activity-test',kind='widget_tracearr',region='main',span=6,order=10,metrics=['watch_time'],date_format='mm-dd-yyyy')]
        snapshot={'period_start':'2030-02-03','period_end':'2030-02-09','metrics':[]}
        with patch('app.widgets.choose',return_value={'activity-test'}),patch('app.widgets.display',return_value=snapshot):
            rendered=portal.for_display(layout,'en',user,db)
        block=rendered['main'][0]
        assert block['widget']['period_start_label']=='03/02/2030'
        assert block['widget']['period_start']=='2030-02-03'
        main.set_config(db,'portal_published',json.dumps({'nav_position':'top','sidebar_position':'left','theme':portal.DEFAULT['theme'],'blocks':[dict(id='maintenance-status',kind='maintenance_tile',region='main',span=6,order=10,title='',body='')]}));db.commit()
    assert '03/02/2030 09:00:00 UTC' in client.get('/home').text
    import re
    assert re.search(r'<td>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} UTC</td>',client.get('/admin/activity').text)
    with SessionLocal() as db:
        db.add(MailDelivery(at=int(datetime(2030,2,3,9,tzinfo=timezone.utc).timestamp()),recipient='sample@example.com',subject='Example notice',purpose='maintenance',context='notification',state='accepted',error=''));db.commit()
    assert '2030-02-03 09:00:00 UTC' in client.get('/admin/activity/mail').text
    assert post(client,'/admin/settings',{'app_name':'Portello','public_url':'http://testserver','date_format':'bad'},'/admin/branding').status_code==400
    with SessionLocal() as db:assert db.get(Config,'date_format').value=='dd/mm/yyyy'


@pytest.mark.parametrize('choices,expected',[(['dd-mm-yyyy'],'dd-mm-yyyy'),(['dd-mm-yyyy','mm/dd/yyyy'],'yyyy-mm-dd'),([], 'yyyy-mm-dd')])
def test_migration_inherits_only_a_consistent_legacy_preference(monkeypatch,choices,expected):
    path=Path(__file__).parents[1]/'migrations/versions/0038_global_date_format.py'
    spec=importlib.util.spec_from_file_location('date_migration',path);migration=importlib.util.module_from_spec(spec);spec.loader.exec_module(migration)
    with sa.create_engine('sqlite://').begin() as db:
        db.execute(sa.text('CREATE TABLE config (key TEXT PRIMARY KEY,value TEXT)'))
        db.execute(sa.text('CREATE TABLE content_pages (published TEXT,archived INTEGER)'))
        raw=json.dumps({'blocks':[{'kind':'widget_tracearr','date_format':choice} for choice in choices]})
        db.execute(sa.text("INSERT INTO config VALUES ('portal_published',:raw)"),{'raw':raw})
        monkeypatch.setattr(migration.op,'get_bind',lambda:db)
        migration.upgrade()
        assert db.execute(sa.text("SELECT value FROM config WHERE key='date_format'")).scalar()==expected
        assert db.execute(sa.text("SELECT value FROM config WHERE key='portal_published'")).scalar()==raw
        db.execute(sa.text("UPDATE config SET value='dd/mm/yyyy' WHERE key='date_format'"));migration.upgrade()
        assert db.execute(sa.text("SELECT value FROM config WHERE key='date_format'")).scalar()=='dd/mm/yyyy'
