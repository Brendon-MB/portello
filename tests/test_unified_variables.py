import importlib.util
import json
from pathlib import Path
import pytest
import sqlalchemy as sa
from app.variables import substitute
from app.rich_mail import interpolate,validate


def test_one_pass_substitution_preserves_css_json_currency_and_literal_values():
    text='Hi {username}; {app_name}. $5 $USD CSS: a{color:red} JSON: {"a":1}'
    result=substitute(text,{'username':'{app_name}','app_name':'Portello'})
    assert result=='Hi {app_name}; Portello. $5 $USD CSS: a{color:red} JSON: {"a":1}'
    assert substitute('{unknown}',{},strict=False)=='{unknown}'
    with pytest.raises(KeyError):substitute('{unknown}',{})
    with pytest.raises(ValueError):substitute('${username}',{'username':'Alex'})
    assert substitute('{username.__class__}',{'username':'Alex'})=='{username.__class__}'


def test_html_escaping_links_and_validation_use_only_canonical_variables():
    value=validate('<p>Hello {username}</p><a href="{link}">Confirm</a>',html=True,purpose='verify')
    rendered=interpolate(value,{'username':'<img src=x onerror=alert(1)>','link':'https://example.com/verify?a=1&b=2'})
    assert '<img' not in rendered and '&lt;img' in rendered
    assert 'href="https://example.com/verify?a=1&amp;b=2"' in rendered
    assert 'href=' not in interpolate(value,{'username':'Alex','link':'javascript:alert(1)'})
    for invalid in ('Hello ${username} {link}','Hello {secret} {link}','Hello without link'):
        with pytest.raises(ValueError):validate(invalid,purpose='verify')


def migration():
    path=Path('migrations/versions/0041_unified_variables.py')
    spec=importlib.util.spec_from_file_location('unified_variables_migration',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def test_upgrade_converts_saved_content_preserves_translations_and_is_idempotent():
    m=migration();engine=sa.create_engine('sqlite://')
    with engine.begin() as db:
        for sql in ('CREATE TABLE config (key TEXT PRIMARY KEY,value TEXT)',
                    'CREATE TABLE content_translations (locale TEXT,resource TEXT,source_hash TEXT,value TEXT,PRIMARY KEY(locale,resource,source_hash))',
                    'CREATE TABLE content_pages (id INTEGER PRIMARY KEY,draft TEXT,published TEXT)',
                    'CREATE TABLE guides (id INTEGER PRIMARY KEY,draft TEXT,published TEXT)',
                    'CREATE TABLE access_services (key TEXT PRIMARY KEY,access_draft TEXT,access_published TEXT)'):
            db.exec_driver_sql(sql)
        source='Welcome ${username} to ${app_name}'
        html='<p>Hello ${username}</p><a href="${link}">Confirm</a>'
        configs={'verify_subject':source,'verify_html':html,'browser_title':'${app_name} · Portal',
                 'newsletter:1234567890abcdef':json.dumps({'subject':'News ${app_name}','blocks':[{'body':'Hello ${username} — $5'}]}),
                 'header_draft':json.dumps({'browser_title':'${app_name} Preview'}),
                 'smtp_password':'encrypted:${username}','tracearr_key':'${app_name}'}
        db.execute(sa.text('INSERT INTO config VALUES (:key,:value)'),[{'key':k,'value':v} for k,v in configs.items()])
        rows=[('fr','mail:verify:subject',m.digest(source),'Bonjour ${username} — ${app_name}'),
              ('fr','mail:verify:html',m.digest(html),'<p>Bonjour ${username}</p><a href="${link}">Confirmer</a>'),
              ('fr','mail:reset:body',m.digest(m.OLD_DEFAULTS['reset_body']),'Bonjour ${username}: ${link}'),
              ('fr','mail:reset:html',m.digest('<p>'+m.escape(m.OLD_DEFAULTS['reset_body']).replace('\n','<br>')+'</p>'),'<a href="${link}">Reset</a>'),
              ('fr','branding:browser_title',m.digest(configs['browser_title']),'Portail ${app_name}'),
              ('fr','mail:verify:subject','stale-source','Ancien ${username}')]
        db.exec_driver_sql('INSERT INTO content_translations VALUES (?,?,?,?)',rows)
        db.exec_driver_sql('INSERT INTO guides VALUES (1,?,NULL)',(json.dumps({'title':'Hello ${username}'}),))
        m.migrate(db)
        saved=dict(db.exec_driver_sql('SELECT key,value FROM config').all())
        assert saved['verify_subject']=='Welcome {username} to {app_name}'
        assert saved['verify_html']==m.convert(html)
        assert saved['browser_title']=='{app_name} · Portal'
        assert json.loads(saved['newsletter:1234567890abcdef'])['blocks'][0]['body']=='Hello {username} — $5'
        assert saved['smtp_password']==configs['smtp_password'] and saved['tracearr_key']==configs['tracearr_key']
        translations=list(db.exec_driver_sql('SELECT * FROM content_translations ORDER BY resource,source_hash'))
        assert ('fr','mail:verify:subject',m.digest(m.convert(source)),'Bonjour {username} — {app_name}') in translations
        assert ('fr','mail:verify:subject','stale-source','Ancien {username}') in translations
        assert ('fr','mail:reset:body',m.digest(m.convert(m.OLD_DEFAULTS['reset_body'])),'Bonjour {username}: {link}') in translations
        fallback_html='<p>'+m.escape(m.OLD_DEFAULTS['reset_body']).replace('\n','<br>')+'</p>'
        assert ('fr','mail:reset:html',m.digest(m.convert(fallback_html)),'<a href="{link}">Reset</a>') in translations
        assert json.loads(db.exec_driver_sql('SELECT draft FROM guides').scalar())['title']=='Hello {username}'
        m.migrate(db)
        assert dict(db.exec_driver_sql('SELECT key,value FROM config').all())==saved
        assert list(db.exec_driver_sql('SELECT * FROM content_translations ORDER BY resource,source_hash'))==translations


def test_upgrade_preserves_canonical_translation_on_hash_collision():
    m=migration();engine=sa.create_engine('sqlite://')
    with engine.begin() as db:
        for sql in ('CREATE TABLE config (key TEXT PRIMARY KEY,value TEXT)','CREATE TABLE content_translations (locale TEXT,resource TEXT,source_hash TEXT,value TEXT,PRIMARY KEY(locale,resource,source_hash))','CREATE TABLE content_pages (id INTEGER,draft TEXT,published TEXT)','CREATE TABLE guides (id INTEGER,draft TEXT,published TEXT)','CREATE TABLE access_services (key TEXT,access_draft TEXT,access_published TEXT)'):db.exec_driver_sql(sql)
        old=m.OLD_DEFAULTS['verify_subject'];new=m.convert(old)
        db.exec_driver_sql('INSERT INTO content_translations VALUES (?,?,?,?)',[('fr','mail:verify:subject',m.digest(old),'Old ${app_name}'),('fr','mail:verify:subject',m.digest(new),'Edited {app_name}')])
        m.migrate(db)
        assert dict(db.exec_driver_sql('SELECT source_hash,value FROM content_translations').all())=={m.digest(old):'Old {app_name}',m.digest(new):'Edited {app_name}'}


def test_legacy_conversion_does_not_rename_variables_or_change_currency():
    m=migration()
    assert m.convert('$username ${app_name} $5 $USD')=='{username} {app_name} $5 $USD'
    assert m.convert('${title} ${details}')=='${title} ${details}'


def test_migrated_translation_is_used_by_real_mail_composer(client):
    from test_portal import setup
    from app.db import SessionLocal
    from app.models import Config,ContentTranslation
    from app.mailer import compose
    setup(client);m=migration()
    sources={'verify_subject':'${app_name}: ${username}',
             'verify_body':'Hello ${username}: ${link}',
             'verify_html':'<p>Hello ${username}</p><a href="${link}">Confirm</a>'}
    with SessionLocal() as db:
        for key,value in sources.items():
            row=db.get(Config,key)
            if row:row.value=value
            else:db.add(Config(key=key,value=value))
        db.add(ContentTranslation(locale='fr',resource='mail:verify:subject',source_hash=m.digest(sources['verify_subject']),value='Bonjour ${username} — ${app_name}'))
        db.add(ContentTranslation(locale='fr',resource='mail:verify:html',source_hash=m.digest(sources['verify_html']),value='<p>Bonjour ${username}</p><a href="${link}">Confirmer</a>'))
        db.flush();m.migrate(db.connection());db.expire_all()
        message=compose(db,'alex@example.com','verify',{'username':'Alex','app_name':'Portello','link':'https://example.com/verify-email?token=test','minutes':'30','_locale':'fr','_allow_disabled':True})
        assert message['Subject']=='Bonjour Alex — Portello'
        html=message.get_body(preferencelist=('html',)).get_content()
        assert 'Bonjour Alex' in html and 'Confirmer' in html
        assert 'https://example.com/verify-email?token=test' in html
        assert '${' not in html and 'role="presentation"' in html
