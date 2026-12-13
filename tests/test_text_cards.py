import pytest
from app import portal
from test_portal import setup
from test_application_behavior import state, write


@pytest.mark.parametrize('action,url', [('none',''),('link','https://example.com/help'),('page','')])
def test_text_card_can_be_static_or_linked(client,action,url):
    setup(client)
    layout,revision=state()
    layout['blocks']=[dict(id='maintenance',kind='text_card',region='main',span=6,order=10,title='Scheduled Maintenance',body='No maintenance planned.',icon='wrench',card_action=action,url=url,page_key='home',new_tab=True)]
    assert write(client,layout,revision).status_code==200
    html=client.get('/home').text.split('data-block-id="maintenance"',1)[1].split('</section>',1)[0]
    assert 'portal-text-card' in html and 'service-symbol-watermark' in html
    assert 'Scheduled Maintenance' in html and 'No maintenance planned.' in html
    if action=='none':
        assert '<div class="service portal-service portal-text-card"' in html
        assert 'service-launch' not in html and 'href=' not in html
    else:
        assert 'href="'+(url if action=='link' else '/home')+'"' in html
        assert 'rel="noopener noreferrer"' in html


@pytest.mark.parametrize('changes',[dict(card_action='link',url='javascript:alert(1)'),dict(icon='bad<script>'),dict(card_action='page',page_key='../../admin'),dict(card_action='invalid')])
def test_text_card_rejects_invalid_options(client,changes):
    setup(client)
    layout,_=state()
    block=dict(id='card',kind='text_card',region='main',span=6,order=10,title='Title',body='Text',icon='wrench')
    block.update(changes);layout['blocks']=[block]
    with pytest.raises(ValueError):portal.validate(layout)


def test_text_card_formatting_is_preserved_and_unsafe_content_removed(client):
    setup(client)
    layout,revision=state()
    layout['blocks']=[dict(id='formatted',kind='text_card',region='main',span=6,order=10,title='Maintenance',rich=True,body='<p><b>Notice</b> <span style="color:#55aa33;font-size:24px">Green text</span></p><ul><li>Details</li></ul><script>bad()</script><a href="https://example.com">Nested link</a>',icon='wrench',card_action='link',url='https://example.com/maintenance')]
    assert write(client,layout,revision).status_code==200
    html=client.get('/home').text.split('data-block-id="formatted"',1)[1].split('</section>',1)[0]
    assert '<b>Notice</b>' in html and 'color:#55aa33' in html and 'font-size:24px' in html
    assert '<ul><li>Details</li></ul>' in html
    assert '<script>' not in html and html.count('<a ')==1
