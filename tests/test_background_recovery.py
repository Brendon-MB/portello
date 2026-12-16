import asyncio
import logging
from app import main
from app.server_time import local_timestamp, ServerTimeFormatter

MAIL_WORKER = main.mail_worker
SCHEDULER = main.scheduled


def test_mail_worker_recovers_and_cancellation_still_exits(monkeypatch, caplog):
    attempts=[]
    async def sleep(_):
        if len(attempts)==2:
            raise asyncio.CancelledError()
    def deliver():
        attempts.append(1)
        if len(attempts)==1:
            raise RuntimeError('private SMTP credentials')
    async def thread(callback):
        callback()
    monkeypatch.setattr(main.asyncio,'sleep',sleep)
    monkeypatch.setattr(main,'run_in_threadpool',thread)
    monkeypatch.setattr(main,'deliver_mail',deliver)
    try:
        asyncio.run(MAIL_WORKER())
    except asyncio.CancelledError:
        pass
    assert len(attempts)==2
    assert 'retrying next cycle' in caplog.text
    assert 'private SMTP credentials' not in caplog.text


def test_scheduler_recovers_after_job_failure(monkeypatch, caplog):
    attempts=[]
    async def sleep(_):
        pass
    async def thread(callback):
        attempts.append(callback)
        if len(attempts)==1:
            raise RuntimeError('private upstream details')
        raise asyncio.CancelledError()
    monkeypatch.setattr(main.asyncio,'sleep',sleep)
    monkeypatch.setattr(main,'run_in_threadpool',thread)
    try:
        asyncio.run(SCHEDULER())
    except asyncio.CancelledError:
        pass
    assert attempts==[main.run_jobs,main.run_jobs]
    assert 'Background scheduler failed' in caplog.text
    assert 'private upstream details' not in caplog.text


def test_logs_use_configured_server_timezone(monkeypatch):
    from datetime import datetime, timezone
    monkeypatch.setenv('TZ','Australia/Sydney')
    summer=datetime(2026,12,14,6,57,tzinfo=timezone.utc).timestamp()
    winter=datetime(2026,7,14,6,57,tzinfo=timezone.utc).timestamp()
    assert local_timestamp(summer)=='2026-12-14 17:57:00 AEDT'
    assert local_timestamp(winter)=='2026-07-14 16:57:00 AEST'
    record=logging.LogRecord('test',logging.INFO,'',0,'Example',(),None)
    record.created=summer
    assert ServerTimeFormatter('%(asctime)s %(message)s').format(record)=='2026-12-14 17:57:00 AEDT Example'


def test_timezone_setting_is_saved_and_applied(client):
    from test_portal import setup, post
    from app.server_time import configure, local_timestamp
    from app.db import SessionLocal
    from app.models import Config
    setup(client)
    try:
        page=client.get('/admin/branding')
        assert 'name="server_timezone"' in page.text
        assert 'Australia/Melbourne' in page.text
        result=post(client,'/admin/settings',{'app_name':'Portello','public_url':'http://testserver','server_timezone':'Australia/Melbourne'},'/admin/branding')
        assert result.status_code==303
        with SessionLocal() as db:
            assert db.get(Config,'server_timezone').value=='Australia/Melbourne'
        from datetime import datetime,timezone
        assert local_timestamp(datetime(2026,12,14,6,57,tzinfo=timezone.utc).timestamp()).endswith('17:57:00 AEDT')
        result=post(client,'/admin/settings',{'app_name':'Portello','public_url':'http://testserver','server_timezone':'Invalid/Timezone'},'/admin/branding')
        assert result.status_code==400
        with SessionLocal() as db:
            assert db.get(Config,'server_timezone').value=='Australia/Melbourne'
    finally:
        configure('')
