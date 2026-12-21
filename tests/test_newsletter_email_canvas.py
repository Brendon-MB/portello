import json
import os
import pytest
from sqlalchemy import select
from app import main
from app.db import SessionLocal
from app.models import Config,MailJob
from test_portal import setup,post,logout,login_user
from test_newsletters import create


def test_email_canvas_renders_actual_email_and_preserves_authoring_variables(client,monkeypatch):
    setup(client);path,value=create(client,'viewing')
    monkeypatch.setattr('app.newsletters.live_data',lambda *a:pytest.fail('Edit canvas must not request live data'))
    result=post(client,path+'/canvas',{'payload':json.dumps(value),'mode':'live'},path)
    assert result.status_code==200
    html=result.json()['html']
    assert 'data-newsletter-block="heading"' in html and 'data-newsletter-block="welcome"' in html
    assert 'Hello {username}' in html and 'News from' not in html  # viewing heading remains its title
    assert 'data:image/png;base64,' in html and 'SAMPLE DATA' in html
    assert 'newsletter-block-heading' not in html and 'class="card' not in html
    preview=post(client,path+'/preview',{'payload':json.dumps(value),'mode':'sample'},path).json()['html']
    assert 'Hello Alex' in preview and 'data-newsletter-block=' not in preview
    with SessionLocal() as db:assert db.scalar(select(MailJob)) is None


def test_rich_text_and_heading_styles_survive_save_canvas_and_message_preview(client):
    setup(client);path,value=create(client,'admin')
    value['blocks']=[dict(id='heading',kind='heading',title='Styled headline',body='<span style="font-size:24px;color:#123456"><strong>Styled {app_name}</strong></span>',text_color='#222222',align='center'),dict(id='copy',kind='text',title='Text',body='<p><strong>Bold</strong> <em>italic</em> <u>underline</u></p><ol><li>Hello {username}</li></ol><p style="text-align:right"><span style="font-size:18px;color:#654321">Colour and size</span></p>',align='left',text_color='#111111'),dict(id='button',kind='button',title='Read more',url='https://example.com/news',align='right',text_color='#ffffff',background_color='#123456')]
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    with SessionLocal() as db:saved=json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)
    assert '<strong>' in saved['blocks'][0]['body'] and '<ol>' in saved['blocks'][1]['body']
    for action in ('canvas','preview'):
        html=post(client,path+'/'+action,{'payload':json.dumps(saved),'mode':'sample'},path).json()['html']
        for fragment in ('font-size:24px','font-size:18px','color:#654321','<strong>Bold</strong>','<em>italic</em>','<u>underline</u>','<ol>','text-align:center','bgcolor="#123456"'):assert fragment in html
        assert ('Hello {username}' if action=='canvas' else 'Hello Alex') in html


def test_block_backgrounds_persist_render_clear_and_reject_css_injection(client):
    setup(client);path,value=create(client,'admin')
    value['blocks']=[dict(id='heading',kind='heading',title='Heading',body='News',text_color='#334455',background_color='#ddeeff'),dict(id='copy',kind='text',title='Text',body='<p style="color:#654321">Copy</p>',background_color='#112233')]
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==200
    with SessionLocal() as db:saved=json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)
    assert saved['blocks'][0]['text_color']=='#334455'
    assert saved['blocks'][1]['background_color']=='#112233'
    for action in ('canvas','preview'):
        html=post(client,path+'/'+action,{'payload':json.dumps(saved),'mode':'sample'},path).json()['html']
        for fragment in ('background-color:#ddeeff','background-color:#112233','color:#334455','color:#654321'):assert fragment in html
    saved['blocks'][0]['background_color']='transparent'
    assert 'background-color:transparent' in post(client,path+'/canvas',{'payload':json.dumps(saved)},path).json()['html']
    for invalid in ('url(https://example.com/image.png)','#fff','red;position:fixed'):
        saved['blocks'][0]['background_color']=invalid
        assert post(client,path+'/canvas',{'payload':json.dumps(saved)},path).status_code==400


def test_canvas_rejects_invalid_styles_and_sanitises_rich_html(client):
    setup(client);path,value=create(client,'admin')
    value['blocks']=[dict(id='heading',kind='heading',title='Heading',body='<b>Safe</b><script>bad()</script><img src=x onerror="bad()">')]
    html=post(client,path+'/canvas',{'payload':json.dumps(value)},path).json()['html']
    assert '<b>Safe</b>' in html and 'bad()' not in html and 'onerror=' not in html
    value['blocks'][0]['text_color']='red;position:fixed'
    assert post(client,path+'/canvas',{'payload':json.dumps(value)},path).status_code==400
    value['blocks'][0].pop('text_color');value['blocks'][0]['align']='invalid'
    assert post(client,path+'/canvas',{'payload':json.dumps(value)},path).status_code==400


def test_canvas_is_admin_only_csrf_protected_and_does_not_change_saved_template(client):
    setup(client);path,value=create(client,'admin')
    assert client.post(path+'/canvas',data={'payload':json.dumps(value)},follow_redirects=False).status_code==403
    assert post(client,path+'/canvas',{'payload':json.dumps(value)},path).status_code==200
    with SessionLocal() as db:
        from app.models import AuditEvent
        assert json.loads(db.get(Config,'newsletter:'+path.rsplit('/',1)[-1]).value)==value
        canvas_events=list(db.scalars(select(AuditEvent).where(AuditEvent.action.endswith('/canvas'))))
        assert len(canvas_events)==1 and canvas_events[0].outcome==403
    logout(client);login_user(client)
    assert post(client,path+'/canvas',{'payload':json.dumps(value)},'/account').status_code==403


def test_canvas_keeps_editing_when_template_metadata_is_temporarily_blank(client):
    setup(client);path,value=create(client,'admin')
    value['title']='';value['subject']=''
    result=post(client,path+'/canvas',{'payload':json.dumps(value)},path)
    assert result.status_code==200 and 'data-newsletter-block="welcome"' in result.json()['html']
    assert post(client,path+'/save',{'payload':json.dumps(value),'version':0},path).status_code==400


@pytest.mark.skipif(not os.getenv('PORTELLO_NEWSLETTER_REVIEW'),reason='Optional real-browser newsletter review')
def test_newsletter_email_canvas_browser(client,tmp_path):
    import socket,threading,time
    import uvicorn
    from playwright.sync_api import sync_playwright,expect
    setup(client);path,value=create(client,'admin');media,_=create(client,'viewing')
    sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];base='http://127.0.0.1:'+str(port)
    with SessionLocal() as db:main.set_config(db,'public_url',base);db.commit()
    server=uvicorn.Server(uvicorn.Config(main.app,log_level='error',lifespan='off'))
    thread=threading.Thread(target=lambda:server.run(sockets=[sock]),daemon=True);thread.start()
    deadline=time.monotonic()+10
    while not server.started and time.monotonic()<deadline:time.sleep(.05)
    assert server.started
    output=__import__('pathlib').Path(os.getenv('PORTELLO_NEWSLETTER_REVIEW_DIR',str(tmp_path)));output.mkdir(parents=True,exist_ok=True)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(**({'executable_path':os.environ['PORTELLO_NEWSLETTER_CHROME']} if os.getenv('PORTELLO_NEWSLETTER_CHROME') else {}),headless=True,args=['--no-sandbox'])
            try:
                context=browser.new_context(viewport={'width':1600,'height':1100})
                context.add_cookies([{'name':key,'value':value,'url':base} for key,value in client.cookies.items()])
                page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto(base+path);frame=page.frame_locator('#newsletter-canvas')
                expect(frame.locator('[data-newsletter-block]')).to_have_count(2)
                expect(page.locator('[data-newsletter-hit]')).to_have_count(2)
                controls=page.locator('.newsletter-template-fields input,.newsletter-template-fields .guided-select-trigger')
                expect(controls).to_have_count(3)
                boxes=[item.bounding_box() for item in controls.all()]
                assert max(box['y'] for box in boxes)-min(box['y'] for box in boxes)<=1
                assert all(abs(box['height']-40)<=1 for box in boxes)
                assert frame.locator('body').evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(255, 255, 255)'
                page.locator('[data-newsletter-hit="welcome"]').click()
                box=page.locator('.newsletter-inspector .mail-text-edit');expect(box).to_be_visible()
                assert page.locator('.newsletter-inspector .preset-variables').evaluate('e=>e.parentElement.lastElementChild===e')
                box.fill('Rich newsletter text');box.press('Control+a')
                page.get_by_role('button',name='Bold',exact=True).click()
                expect(frame.locator('b,strong').filter(has_text='Rich newsletter text')).to_have_count(1)
                page.get_by_label('Font size',exact=True).select_option('18',force=True)
                expect(frame.locator('span[style*="18px"]')).to_have_count(1)
                box.focus();box.press('Control+End');page.get_by_role('button',name='{username}',exact=True).click()
                expect(frame.locator('[data-newsletter-block="welcome"]')).to_contain_text('{username}')
                source=page.locator('[data-newsletter-add="logo"]').bounding_box()
                target=frame.locator('[data-newsletter-block]').first.bounding_box()
                page.mouse.move(source['x']+source['width']/2,source['y']+source['height']/2)
                page.mouse.down();page.mouse.move(target['x']+30,target['y']+5,steps=12);page.mouse.up()
                expect(frame.locator('[data-newsletter-block]')).to_have_count(3)
                expect(frame.locator('[data-newsletter-block] img')).to_have_count(1)
                expect(frame.locator('[data-newsletter-block]').first.locator('img')).to_have_count(1)
                source=frame.locator('[data-newsletter-block]').first.bounding_box()
                target=frame.locator('[data-newsletter-block]').last.bounding_box()
                page.mouse.move(source['x']+30,source['y']+source['height']/2)
                page.mouse.down();page.mouse.move(target['x']+30,target['y']+target['height']-3,steps=12);page.mouse.up()
                expect(frame.locator('[data-newsletter-block]').last.locator('img')).to_have_count(1)
                page.locator('#newsletter-save').click();expect(page.locator('#newsletter-status')).to_have_text('Saved')
                page.screenshot(path=str(output/'newsletter-email-canvas-desktop.png'),full_page=True)
                page.locator('#newsletter-preview').click();expect(page.locator('#newsletter-preview-wrap')).to_be_visible()
                expect(page.frame_locator('#newsletter-frame').locator('body')).to_contain_text('Alex')
                page.goto(base+path);expect(frame.locator('span[style*="18px"]')).to_have_count(1)
                page.set_viewport_size({'width':390,'height':1000})
                expect(frame.locator('[data-newsletter-block]')).to_have_count(3)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
                assert frame.locator('body').evaluate('e=>e.scrollWidth<=innerWidth+2')
                page.screenshot(path=str(output/'newsletter-email-canvas-mobile.png'),full_page=True)
                page.set_viewport_size({'width':1600,'height':1100});page.goto(base+media)
                expect(frame.locator('[data-newsletter-block="movies"] img')).to_have_count(5)
                page.locator('[data-newsletter-hit="movies"]').click()
                expect(page.get_by_label('Results',exact=True)).to_have_value('5')
                page.screenshot(path=str(output/'newsletter-email-canvas-media.png'),full_page=True)
                assert not errors,errors
            finally:browser.close()
    finally:
        server.should_exit=True;thread.join(timeout=10);sock.close()
