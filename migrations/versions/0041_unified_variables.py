"""Convert authored placeholders once; keep current translation source associations."""
from alembic import op
import sqlalchemy as sa
import hashlib
import json
import re
from html import escape
revision='0041'
down_revision='0040'
branch_labels=depends_on=None

# Frozen 0.8.7 sources: importing changing application defaults would break upgrades.
OLD_DEFAULTS = {'email_changed_body': 'Hello ${username},\n'
                       '\n'
                       'An administrator changed the email address on your '
                       'account. If you did not expect this change, contact '
                       'your administrator.\n'
                       '${link}',
 'email_changed_subject': '${app_name} — email address changed',
 'invite_body': 'Hello ${username},\n'
                '\n'
                'Welcome to ${app_name}. Confirm your email to access your '
                'account:\n'
                '${link}\n'
                '\n'
                'This link expires in ${minutes} minutes.\n'
                '\n'
                'One portal, all your services.\n'
                'Use your existing Emby/Jellyfin password to sign in, change '
                'it yourself or recover access by email.\n'
                'Find guides to connect your media account on your phone, TV '
                'and other devices.\n'
                '\n'
                '${app_name}',
 'invite_subject': '${app_name} — welcome!',
 'maintenance_body': 'Hello ${username},\n'
                     '\n'
                     '${maintenance_title}\n'
                     '\n'
                     '${maintenance_reason}\n'
                     '\n'
                     'View the latest status:\n'
                     '${link}\n'
                     '\n'
                     '${app_name}',
 'maintenance_subject': '${app_name} — ${maintenance_title}',
 'new_season_body': 'Hello ${username},\n'
                    '\n'
                    'Season ${season} of ${series_title} is now available. '
                    'Some episodes may still be arriving.\n'
                    '${link}\n'
                    '\n'
                    '${app_name}',
 'new_season_subject': '${app_name} — ${series_title}: a new season is '
                       'available',
 'password_changed_body': 'Hello ${username},\n'
                          '\n'
                          'An administrator changed your account password. If '
                          'you did not expect this change, contact your '
                          'administrator.\n'
                          '${link}',
 'password_changed_subject': '${app_name} — password changed',
 'reset_body': 'Hello ${username},\n'
               '\n'
               'Choose a new password:\n'
               '${link}\n'
               '\n'
               'This link expires in ${minutes} minutes. If you did not '
               'request it, ignore this message.\n'
               '\n'
               '${app_name}',
 'reset_subject': '${app_name} — reset your password',
 'verify_body': 'Hello ${username},\n'
                '\n'
                'Confirm your email address:\n'
                '${link}\n'
                '\n'
                'This link expires in ${minutes} minutes.\n'
                '\n'
                '${app_name}',
 'verify_subject': '${app_name} — verify your email address'}
NAMES='app_name|username|link|minutes|series_title|season|maintenance_title|maintenance_reason|name|page_title|server_url|server_host|server_port'
OLD_TOKEN=re.compile(r'\$\{('+NAMES+r')\}|\$('+NAMES+r')(?![A-Za-z0-9_])')

def convert(value):
    return OLD_TOKEN.sub(lambda match:'{'+(match.group(1) or match.group(2))+'}',value)

def digest(value):return hashlib.sha256(value.encode()).hexdigest()

def migrate(connection):
    hashes={}
    def text(value):
        converted=convert(value)
        if converted!=value:hashes[digest(value)]=digest(converted)
        return converted
    def tree(value):
        if isinstance(value,str):return text(value)
        if isinstance(value,list):return [tree(item) for item in value]
        if isinstance(value,dict):return {key:tree(item) for key,item in value.items()}
        return value
    def authored(raw):
        try:value=json.loads(raw)
        except (ValueError,TypeError):return text(raw)
        converted=tree(value)
        return json.dumps(converted,ensure_ascii=False) if converted!=value else raw
    config=sa.table('config',sa.column('key'),sa.column('value'))
    stored=dict(connection.execute(sa.select(config.c.key,config.c.value)).all())
    for source in OLD_DEFAULTS.values():
        text(source)
        text('<p>'+escape(source).replace('\n','<br>')+'</p>')
    purposes={key.rsplit('_',1)[0] for key in OLD_DEFAULTS}
    mail_keys={purpose+'_'+part for purpose in purposes for part in ('subject','body','html')}
    for purpose in purposes:
        for part in ('subject','body'):
            text(stored.get(purpose+'_'+part,OLD_DEFAULTS[purpose+'_'+part]))
        # Rich translations can use the plain-body-derived HTML source.
        text(stored.get(purpose+'_html') or '<p>'+escape(stored.get(purpose+'_body',OLD_DEFAULTS[purpose+'_body'])).replace('\n','<br>')+'</p>')
    json_keys={page+'_'+state for page in ('portal','login','forgot','reset','account','footer','header') for state in ('draft','published')}
    for key,raw in stored.items():
        if key in mail_keys or key=='browser_title':value=text(raw)
        elif key in json_keys or key.startswith('newsletter:'):value=authored(raw)
        else:continue
        if value!=raw:connection.execute(config.update().where(config.c.key==key).values(value=value))
    for name,columns in (('content_pages',('draft','published')),('guides',('draft','published')),('access_services',('access_draft','access_published'))):
        primary='key' if name=='access_services' else 'id'
        table=sa.table(name,sa.column(primary),*(sa.column(column) for column in columns))
        for row in connection.execute(sa.select(table)).mappings():
            values={column:authored(row[column]) for column in columns if row[column]}
            values={column:value for column,value in values.items() if value!=row[column]}
            if values:connection.execute(table.update().where(table.c[primary]==row[primary]).values(**values))
    translations=sa.table('content_translations',sa.column('locale'),sa.column('resource'),sa.column('source_hash'),sa.column('value'))
    rows=list(connection.execute(sa.select(translations)).mappings())
    existing={(row['locale'],row['resource'],row['source_hash']) for row in rows}
    for row in rows:
        # Only a source whose exact original text is known can receive a new hash.
        new_hash=hashes.get(row['source_hash'],row['source_hash'])
        value=convert(row['value'])
        identity=(row['locale'],row['resource'],new_hash)
        where=sa.and_(*(translations.c[key]==row[key] for key in ('locale','resource','source_hash')))
        if new_hash!=row['source_hash'] and identity in existing:
            # Keep a pre-existing canonical translation and retain the older row
            # as stale history rather than overwrite either administrator edit.
            new_hash=row['source_hash']
        if new_hash!=row['source_hash'] or value!=row['value']:
            connection.execute(translations.update().where(where).values(source_hash=new_hash,value=value))
            existing.add((row['locale'],row['resource'],new_hash))

def upgrade():migrate(op.get_bind())

def downgrade():
    # Data remains in the documented canonical syntax. Do not rewrite authors'
    # subsequent edits or attempt to guess which braces predated this migration.
    pass
