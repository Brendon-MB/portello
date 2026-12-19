"""Exercise preview sizing and hit testing without a browser dependency."""
import subprocess
from pathlib import Path


def test_preview_breakpoints_and_hit_coordinates_survive_panel_resizes():
    script=Path('app/static/studio.js').read_text()
    helpers=script[script.index(' let previewWidth='):script.index(' const canvasObserver=')]
    program="""
const assert=require('node:assert/strict');
const frame={style:{},getBoundingClientRect:()=>({left:25,top:80})},frameWrap={style:{}};
const canvas={clientWidth:600};
const getComputedStyle=()=>({paddingLeft:'10px',paddingRight:'10px'});
"""+helpers+"""
for(const available of [280,580,1000,1600]){
 canvas.clientWidth=available+20;
 for(const viewport of [1200,768,390,1200,390,768]){
  previewWidth=viewport;previewHeight=1300;sizePreview();
  assert.equal(frame.style.width,viewport+'px');
  assert(parseFloat(frameWrap.style.width)<=available);
  assert.equal(parseFloat(frameWrap.style.height),1300*previewScale);
  const point=framePoint(25+viewport*.4*previewScale,80+450*previewScale);
  assert(Math.abs(point.x-viewport*.4)<1e-8);assert(Math.abs(point.y-450)<1e-8);
 }
}
previewHeight=300;sizePreview();assert.equal(parseFloat(frameWrap.style.height),300*previewScale);
"""
    subprocess.run(['node','-e',program],check=True)


def test_notice_confirmation_cancels_submission_and_leaves_other_forms_alone():
    script=Path('app/static/admin-shell.js').read_text()
    script=script[script.rindex("document.addEventListener('submit'"):]
    program="""
const assert=require('node:assert/strict');let listener,asked=0,cancelled=0,stopped=0,answer=false;
const document={addEventListener:(type,fn,capture)=>{assert.equal(type,'submit');assert.equal(capture,true);listener=fn;}};
const window={confirm:message=>{assert.equal(message,'Delete notice?');asked++;return answer;}};
"""+script+"""
const event={target:{closest:()=>({action:'http://localhost/admin/maintenance/1/delete',dataset:{confirmDelete:'Delete notice?'}})},preventDefault:()=>cancelled++,stopImmediatePropagation:()=>stopped++};
listener(event);assert.equal(asked,1);assert.equal(cancelled,1);assert.equal(stopped,1);
answer=true;listener(event);assert.equal(asked,2);assert.equal(cancelled,1);
event.target.closest=()=>null;listener(event);assert.equal(asked,2);
event.target.closest=()=>({action:'http://localhost/admin/menu/delete'});listener(event);assert.equal(asked,2);
"""
    subprocess.run(['node','-e',program],check=True)
