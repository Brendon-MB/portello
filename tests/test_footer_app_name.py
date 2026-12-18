import re
from app import main,visual_builder
from app.db import SessionLocal
from test_portal import setup
from test_visual_studio import design


def footer_html(response):
    return re.search(r'<footer class="global-footer.*?</footer>',response.text,re.S)[0]


def test_footer_app_name_survives_rich_edits_preview_publication_and_name_changes(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db,'app_name','Example Portal');db.commit()
        value=visual_builder.load(db,'footer',True);revision=visual_builder.version(db,'footer')
    block=next(b for b in value['blocks'] if b['kind']=='text')
    block.update(body='<p>Edited <strong>{app_name}</strong> footer.</p>',rich=True,title='')
    draft=design(client,'footer','save',value,revision)
    assert draft.status_code==200,draft.text
    preview=design(client,'footer','preview',value,draft.json()['version'])
    assert '<strong>Example Portal</strong>' in footer_html(preview)
    assert '{app_name}' not in footer_html(preview)
    published=design(client,'footer','publish',value,draft.json()['version'])
    assert published.status_code==200,published.text
    assert '<strong>Example Portal</strong>' in footer_html(client.get('/home'))
    with SessionLocal() as db:
        stored=visual_builder.load(db,'footer',True)
        assert '{app_name}' in next(b for b in stored['blocks'] if b['kind']=='text')['body']
        main.set_config(db,'app_name','Renamed Portal');db.commit()
    assert '<strong>Renamed Portal</strong>' in footer_html(client.get('/home'))


def test_footer_app_name_is_escaped_as_text_inside_rich_content(client):
    setup(client)
    with SessionLocal() as db:
        main.set_config(db,'app_name','Portal <img src=x onerror=bad()> & Example');db.commit()
        value=visual_builder.load(db,'footer',True);revision=visual_builder.version(db,'footer')
    next(b for b in value['blocks'] if b['kind']=='text').update(title='',body='<p>{app_name}</p>',rich=True)
    preview=design(client,'footer','preview',value,revision)
    html=footer_html(preview)
    assert '&lt;img src=x onerror=bad()&gt;' in html and '&amp; Example' in html
    assert '<img src=x onerror' not in html
