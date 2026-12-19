from pathlib import Path
import subprocess


def test_delegated_confirmation_covers_custom_applications_and_maintenance_once():
    script=Path('app/static/admin-shell.js').read_text()
    script=script[script.rindex("document.addEventListener('submit'"):]
    program="""
const assert=require('node:assert/strict');let listener,answer=false,asked=0,cancelled=0,stopped=0;
const document={addEventListener:(name,fn,capture)=>{assert.equal(name,'submit');assert(capture);listener=fn;}};
const window={confirm:()=>{asked++;return answer;}};
"""+script+"""
for(const action of ['/admin/menu/delete','/admin/maintenance/1/delete']){
 const event={target:{closest:()=>({action,dataset:{confirmDelete:'Delete item?'}})},preventDefault:()=>cancelled++,stopImmediatePropagation:()=>stopped++};
 answer=false;listener(event);answer=true;listener(event);
}
assert.equal(asked,4);assert.equal(cancelled,2);assert.equal(stopped,2);
listener({target:{closest:()=>null}});assert.equal(asked,4);
"""
    subprocess.run(['node','-e',program],check=True)
    assert "window.confirm" not in Path('app/static/applications.js').read_text()


def test_both_custom_application_forms_declare_confirmation():
    for name in ('applications.html','application_settings.html'):
        text=(Path('app/templates')/name).read_text()
        import re
        forms=re.findall(r'<form\b[^>]*action="/admin/menu/delete"[^>]*>',text)
        assert forms and all('data-confirm-delete=' in form for form in forms)


def test_group_confirmation_warns_about_permissions_or_permanent_user_deletion():
    script=Path('app/static/admin-shell.js').read_text()
    script=script[script.rindex("document.addEventListener('submit'"):]
    program="""
const assert=require('node:assert/strict');let listener,mode='group',message,stopped=0;
const document={addEventListener:(type,fn)=>listener=fn};
const window={confirm:value=>{message=value;return false;}};
const form={dataset:{confirmDelete:'Inherited permissions may change',confirmDeleteUsers:'Users will be permanently deleted'},querySelector:()=>({value:mode})};
"""+script+"""
const event={target:{closest:()=>form},preventDefault:()=>{},stopImmediatePropagation:()=>stopped++};
listener(event);assert.equal(message,'Inherited permissions may change');
mode='users';listener(event);assert.equal(message,'Users will be permanently deleted');
assert.equal(stopped,2);
"""
    subprocess.run(['node','-e',program],check=True)
    template=Path('app/templates/group_editor.html').read_text()
    assert 'data-confirm-delete-users=' in template
    assert 'Review inherited permissions' in template
    assert 'name="confirmation" pattern="DELETE" required' in template
