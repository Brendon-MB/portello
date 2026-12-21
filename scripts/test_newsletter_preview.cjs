const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const context={window:{},Date,Error};let tick,clock=0;
context.Date={now:()=>clock};context.setInterval=fn=>(tick=fn,1);context.clearInterval=()=>{tick=null;};
vm.runInNewContext(fs.readFileSync('app/static/newsletter-preview.js','utf8'),context);
function frame(){const events={};return {style:{},isConnected:true,contentDocument:{body:null},setAttribute(){},removeAttribute(){},addEventListener(k,v){events[k]=v;},removeEventListener(k){delete events[k];},fire(){events.load?.();},events};}
function body(marker,text='Newsletter content'){return {getAttribute:()=>marker,textContent:text,querySelector:()=>null,scrollHeight:750};}
(async()=>{
 const f=frame(),loader=context.window.PortelloNewsletterPreview.mount(f);
 let done=false;const pending=loader.load('<html><body>Newsletter content</body></html>').then(()=>{done=true;});
 const marker=f.srcdoc.match(/data-preview-load="(\d+)"/)[1];
 f.contentDocument.body=body('old');f.fire();await Promise.resolve();assert.equal(done,false);assert.equal(f.style.visibility,'hidden');
 f.contentDocument.body=body(marker);f.fire();await pending;assert.equal(done,true);assert.equal(f.style.visibility,'visible');assert.equal(f.style.height,'782px');assert.equal(tick,null);
 const blank=loader.load('<body></body>');f.contentDocument.body=body(f.srcdoc.match(/data-preview-load="(\d+)"/)[1],'');f.fire();await assert.rejects(blank,/no email content/);
 await assert.rejects(loader.load(''),/no email content/);
 const timeout=loader.load('<body>Content</body>');clock=16001;tick();await assert.rejects(timeout,/did not load/);assert.equal(tick,null);
 const cancelled=loader.load('<body>Content</body>');loader.dispose();await assert.rejects(cancelled,/closed/);assert.equal(tick,null);
 const detached=loader.load('<body>Content</body>');f.isConnected=false;tick();await assert.rejects(detached,/closed/);
 console.log('Newsletter preview: load, stale document, empty content, timeout and cleanup checks passed.');
})().catch(error=>{console.error(error);process.exitCode=1;});
