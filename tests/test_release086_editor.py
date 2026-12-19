import re
import subprocess
from pathlib import Path
from test_portal import setup
from test_rich_mail import edit


def badge(response):
    return re.search(r'<span id="mail-editor-status"([^>]*)>([^<]+)</span>',response.text)


def test_email_badges_reflect_saved_draft_and_failed_test_states(client,monkeypatch):
    setup(client)
    page=client.get('/admin/mail-editor')
    assert 'sync-green' in badge(page)[1] and badge(page)[2]=='Published'
    draft=edit(client,action='preview')
    assert 'sync-orange' in badge(draft)[1] and badge(draft)[2]=='Unpublished Draft'
    def fail(*args,**kwargs):raise RuntimeError('test delivery failed')
    monkeypatch.setattr('app.email_editor.send',fail)
    failure=edit(client,action='test')
    assert failure.status_code==503
    assert 'sync-red' in badge(failure)[1] and badge(failure)[2]=='Editor Error'
    assert edit(client).status_code==303
    assert 'sync-green' in badge(client.get('/admin/mail-editor'))[1]


def test_email_status_switch_replaces_colour_and_label():
    source=Path('app/static/mail-editor.js').read_text()
    helper=source[source.index(' function setStatus('):source.index(' function serialize(')]
    program="""
const assert=require('node:assert/strict'),classes=new Set(['sync-indicator','sync-green']);
const badge={classList:{remove:(...items)=>items.forEach(x=>classes.delete(x)),add:x=>classes.add(x)},textContent:''};
const document={querySelector:()=>badge},t=x=>x;
"""+helper+"""
for(const [state,colour,label] of [['draft','sync-orange','Unpublished Draft'],['error','sync-red','Editor Error'],['published','sync-green','Published']]){
 setStatus(state);assert.equal(badge.textContent,label);assert(classes.has(colour));
 assert.equal([...classes].filter(x=>['sync-green','sync-orange','sync-red'].includes(x)).length,1);
}
"""
    subprocess.run(['node','-e',program],check=True)
