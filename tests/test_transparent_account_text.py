import json
from app import visual_builder
from app.db import SessionLocal
from test_portal import setup, post


def test_transparent_account_text_disables_glass_in_preview_and_live_page(client):
    setup(client)
    with SessionLocal() as db:
        layout=visual_builder.load(db,'account',True)
        revision=visual_builder.version(db,'account')
    layout['blocks'].append(dict(id='transparent-note',kind='text',title='Account help',body='Account instructions',region='main',span=12,order=200,style=dict(background_mode='transparent',border_mode='none')))
    preview=post(client,'/admin/design/account/preview',{'payload':json.dumps(layout)},'/admin')
    assert preview.status_code==200
    published=post(client,'/admin/design/account/publish',{'payload':json.dumps(layout),'version':revision},'/admin')
    assert published.status_code==200
    for html in (preview.text,client.get('/account').text):
        block=html.split('data-block-id="transparent-note"',1)[1].split('</section>',1)[0]
        assert 'background:transparent;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none;' in block
        assert 'border:0;' in block
