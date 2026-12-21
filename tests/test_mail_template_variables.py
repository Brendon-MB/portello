import json
import re
from html.parser import HTMLParser
import pytest
from app import tracearr
from test_portal import setup


@pytest.mark.parametrize('purpose,expected',[
    ('invite',['app_name','username','link','minutes']),
    ('verify',['app_name','username','link','minutes']),
    ('reset',['app_name','username','link','minutes']),
    ('email_changed',['app_name','username','link']),
    ('password_changed',['app_name','username','link']),
    ('maintenance',['app_name','username','link','maintenance_title','maintenance_reason']),
    ('new_season',['app_name','username','link','series_title','season']),
])
def test_editor_offers_only_contextual_variables_in_controls_and_hint(client,monkeypatch,purpose,expected):
    setup(client);monkeypatch.setattr(tracearr,'configured',lambda db:True)
    response=client.get('/admin/mail-editor?purpose='+purpose)
    assert response.status_code==200
    class Form(HTMLParser):
        variables=None
        def handle_starttag(self,tag,attrs):
            data=dict(attrs)
            if data.get('id')=='mail-editor-form':self.variables=json.loads(data['data-template-variables'])
    form=Form();form.feed(response.text)
    assert form.variables==expected
    hint=re.search(r'<p class="hint mail-variable-hint">(.*?)</p>',response.text,re.S)[1]
    assert re.findall(r'\{([a-z_]+)\}',hint)==expected
