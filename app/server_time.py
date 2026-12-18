"""Display stored UTC sync timestamps in the configured server timezone."""
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones, ZoneInfoNotFoundError


DATE_FORMATS={'yyyy-mm-dd':'%Y-%m-%d','dd-mm-yyyy':'%d-%m-%Y','mm-dd-yyyy':'%m-%d-%Y','dd/mm/yyyy':'%d/%m/%Y','mm/dd/yyyy':'%m/%d/%Y'}
DEFAULT_DATE_FORMAT='yyyy-mm-dd'


selected_timezone = ''


def configure(name):
    global selected_timezone
    name = str(name).strip()
    if name:
        try:
            ZoneInfo(name)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError('Choose a valid timezone') from None
    selected_timezone = name


def timezone_choices():
    return sorted(available_timezones())


def sync_time(value, date_format=DEFAULT_DATE_FORMAT):
    if not value:
        return ''
    try:
        instant = datetime.strptime(value, '%Y-%m-%d %H:%M UTC').replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return value
    name = selected_timezone or os.getenv('TZ', '').strip()
    local = instant.astimezone(ZoneInfo(name)) if name else instant.astimezone()
    return local.strftime(DATE_FORMATS.get(date_format,DATE_FORMATS[DEFAULT_DATE_FORMAT])+' %H:%M %Z')


def local_timestamp(value):
    instant = datetime.fromtimestamp(value, timezone.utc)
    name = selected_timezone or os.getenv('TZ', '').strip()
    local = instant.astimezone(ZoneInfo(name)) if name else instant.astimezone()
    return local.strftime('%Y-%m-%d %H:%M:%S %Z')


import logging


class ServerTimeFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        return local_timestamp(record.created)


def portal_date(value, date_format=DEFAULT_DATE_FORMAT):
    if not value:return ''
    try:return datetime.strptime(value,'%Y-%m-%d').strftime(DATE_FORMATS.get(date_format,DATE_FORMATS[DEFAULT_DATE_FORMAT]))
    except (TypeError,ValueError):return value


def portal_datetime(value, date_format=DEFAULT_DATE_FORMAT):
    instant=datetime.fromtimestamp(value,timezone.utc)
    name=selected_timezone or os.getenv('TZ','').strip()
    local=instant.astimezone(ZoneInfo(name)) if name else instant.astimezone()
    return local.strftime(DATE_FORMATS.get(date_format,DATE_FORMATS[DEFAULT_DATE_FORMAT])+' %H:%M:%S %Z')
