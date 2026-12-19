import json
import pytest
from app import main,newsletters
from app.db import SessionLocal
from app.models import Config
from test_icon_uploads import png
from test_portal import setup,post,csrf
from test_newsletters import create


@pytest.mark.parametrize('kind',['admin','viewing'])
def test_separate_logo_and_image_blocks_save_and_preview_configured_branding(client,kind):
    setup(client);path,value=create(client,kind)
    editor=client.get(path).text
    assert 'data-newsletter-add="image"' in editor and 'data-newsletter-add="logo"' in editor
    assert 'Image / Logo' not in editor
    upload=client.post('/admin/assets',data={'csrf':csrf(client,path)},files={'icon_file':('newsletter-image.png',png(),'image/png')},headers={'Accept':'application/json'})
    assert upload.status_code==200
    uploaded=upload.json()['url']
    with SessionLocal() as db:
        main.set_config(db,'logo_url','/static/services/emby.png');db.commit()
    value['blocks']=[{'id':'image','kind':'image','title':'Uploaded picture','url':uploaded,'width':320,'align':'left'},
                     {'id':'logo','kind':'logo','title':'Site logo','url':'https://untrusted.example/logo.png','width':160,'align':'center'}]
    response=post(client,path+'/save',{'payload':json.dumps(value),'version':0},path)
    assert response.status_code==200
    with SessionLocal() as db:
        saved=json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)
    assert saved['blocks'][0]['url']==uploaded
    assert saved['blocks'][1]['kind']=='logo' and saved['blocks'][1]['url']=='/static/services/emby.png'
    assert saved['blocks'][1]['width']==160 and saved['blocks'][1]['align']=='center'
    preview=post(client,path+'/preview',{'payload':json.dumps(saved),'mode':'sample'},path)
    assert preview.status_code==200
    html=preview.json()['html']
    assert 'src="'+uploaded+'" width="320"' in html
    assert '<td align="center"><img src="/static/services/emby.png" width="160"' in html
    assert 'untrusted.example' not in html
    # Existing uploaded images retain their URL; automatic Logo uses new branding.
    with SessionLocal() as db:
        main.set_config(db,'logo_url','/static/services/tracearr.png');db.commit()
    html=post(client,path+'/preview',{'payload':json.dumps(saved),'mode':'sample'},path).json()['html']
    assert 'src="/static/services/tracearr.png" width="160"' in html and 'src="'+uploaded+'" width="320"' in html


def test_logo_matches_email_editor_defaults_light_fallback_and_missing_branding(client):
    setup(client);path,value=create(client,'admin')
    with SessionLocal() as db:
        default=newsletters.site_logo(db)
        assert default and default in client.get(path).text
        main.set_config(db,'app_name','Custom portal');db.commit()
        assert newsletters.site_logo(db)==''
        main.set_config(db,'logo_url_light','/static/services/seerr.png');db.commit()
        assert newsletters.site_logo(db)=='/static/services/seerr.png'
        main.set_config(db,'logo_url','/static/services/emby.png');db.commit()
        assert newsletters.site_logo(db)=='/static/services/emby.png'


@pytest.mark.parametrize('settings',[{'width':39},{'width':601},{'width':True},{'align':'invalid'}])
def test_logo_dimensions_and_alignment_remain_validated(client,settings):
    setup(client)
    value=newsletters.blank('admin');value['blocks']=[dict(id='logo',kind='logo',title='Logo',**settings)]
    with SessionLocal() as db:
        with pytest.raises(ValueError):newsletters.validate(db,value)
