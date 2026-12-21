const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Element{
 constructor(){this.value='';this.dataset={};this.children=[];this.isConnected=true;this.style={};}
 setAttribute(){}removeAttribute(){}append(...items){this.children.push(...items);}replaceChildren(...items){this.children=items;}
}
const nodes={};
for(const id of ['newsletter-blocks','newsletter-inspector','newsletter-status','newsletter-message','newsletter-preview-wrap','newsletter-canvas','newsletter-canvas-controls','newsletter-undo','newsletter-redo','newsletter-preview','newsletter-edit','newsletter-save','newsletter-test','newsletter-publish','newsletter-user','newsletter-subject','newsletter-frame','newsletter-data-label','newsletter-template-selector'])nodes[id]=new Element();
const root=new Element();root.dataset={csrf:'csrf',editLocale:'en',scheduleVersion:'0'};root.querySelector=selector=>nodes[selector.slice(1)]||null;root.querySelectorAll=()=>[];
const state={id:'admin',kind:'admin',title:'Administrator',subject:'Original announcement',version:0,blocks:[]};
const doc={getElementById:id=>id==='newsletter-builder'?root:id==='newsletter-data'?{textContent:JSON.stringify(state)}:id==='newsletter-published'?{textContent:'null'}:{textContent:'{}'},createElement:()=>new Element(),addEventListener(){},removeEventListener(){}};
let confirm=false,version=0;const requests=[];
const window={confirm:()=>confirm,PortelloNewsletterPreview:{mount:()=>({load:async()=>{},dispose(){}})},PortelloNewsletterCanvas:{mount:()=>({select(){},refresh(){},dispose(){}})},PortelloNewsletterDrag:{mount:()=>({isDragging:()=>false,dispose(){}})}};
const context={document:doc,window,JSON,Date,Error,Intl,setTimeout:()=>1,clearTimeout(){},setInterval:()=>1,clearInterval(){},FormData:class{constructor(){this.values={};}set(k,v){this.values[k]=v;}},fetch:async(url,{body})=>{
 requests.push({url,values:body.values});const action=url.split('/').pop();let result;
 if(action==='save')result={version:++version};
 else if(action==='publication-preview')result={recipients:1,template:'Administrator',locale:'en'};
 else if(action==='publish')result={version:++version,revision:1,queued:1,message:'Published'};
 else if(action==='test')result={message:'Accepted by SMTP',warnings:[]};
 else if(action==='preview')result={html:'<body>Preview</body>',mode:'sample',recipient:'Owner',warnings:[]};
 return {ok:true,json:async()=>result};
}};
vm.runInNewContext(fs.readFileSync('app/static/newsletters.js','utf8'),context);
(async()=>{
 assert.equal(nodes['newsletter-publish'].disabled,false);
 await nodes['newsletter-save'].onclick();assert.equal(nodes['newsletter-publish'].disabled,false,'Saving a draft must leave Publish available');
 await nodes['newsletter-publish'].onclick();assert.equal(requests.filter(r=>r.url.endsWith('/publish')).length,0,'Cancelling confirmation must not publish');
 confirm=true;await nodes['newsletter-publish'].onclick();assert.equal(nodes['newsletter-publish'].disabled,true,'Unchanged published content must not be broadcast again');
 const publication=requests.find(r=>r.url.endsWith('/publish'));assert.equal(publication.values.confirm,'on');assert.equal(publication.values.confirmed_count,'1');
 nodes['newsletter-subject'].onchange({target:{value:'Next announcement'}});assert.equal(nodes['newsletter-publish'].disabled,false);
 await nodes['newsletter-save'].onclick();assert.equal(nodes['newsletter-publish'].disabled,false);
 assert.equal(nodes['newsletter-status'].textContent,'Draft Saved');
 await nodes['newsletter-test'].onclick();assert.equal(nodes['newsletter-publish'].disabled,false);
 await nodes['newsletter-preview'].onclick();assert.equal(nodes['newsletter-publish'].disabled,false);
 assert(requests.every(r=>r.values.mail_locale==='en'));assert.equal(requests.at(-1).values.mode,'sample');
 console.log('Newsletter workflow: draft save, confirmation cancellation, publication, editing, test and preview checks passed.');
})().catch(error=>{console.error(error);process.exitCode=1;});
