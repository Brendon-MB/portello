// Execute shared feedback transitions without a browser or a network request.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Element{
 constructor(tag){this.tagName=tag;this.childNodes=[];this.dataset={};this.attrs={};this.classes=new Set();this.classList={add:(...x)=>x.forEach(v=>this.classes.add(v)),remove:(...x)=>x.forEach(v=>this.classes.delete(v)),toggle:(x,on)=>on?this.classes.add(x):this.classes.delete(x)};}
 append(...nodes){for(const n of nodes){n.remove();n.parentNode=this;this.childNodes.push(n);}}
 prepend(n){n.remove();n.parentNode=this;this.childNodes.unshift(n);}
 insertBefore(n,before){n.remove();n.parentNode=this;this.childNodes.splice(this.childNodes.indexOf(before),0,n);}
 remove(){if(this.parentNode){const a=this.parentNode.childNodes;a.splice(a.indexOf(this),1);this.parentNode=null;}}
 replaceWith(...nodes){const p=this.parentNode,i=p.childNodes.indexOf(this);this.remove();for(const n of nodes)n.remove();p.childNodes.splice(i,0,...nodes);for(const n of nodes)n.parentNode=p;}
 setAttribute(k,v){this.attrs[k]=v;}removeAttribute(k){delete this.attrs[k];}
 set className(v){this.classes=new Set(v.split(' '));}get className(){return [...this.classes].join(' ');}
}
global.window={addEventListener(){}};global.document={body:{dataset:{}},createElement:t=>new Element(t),addEventListener(){}};
global.setTimeout=fn=>{fn();return 0;};
const source=fs.readFileSync('app/static/save-feedback.js','utf8').replace(" document.addEventListener('submit'", " window.feedbackTest={start,finish};document.addEventListener('submit'");
vm.runInThisContext(source);
(async()=>{
 for(const [deleting,success] of [[true,true],[true,false],[false,true]]){
  const b=new Element('button'),original=new Element('span');original.textContent=deleting?'Delete Template':'Save';b.append(original);if(deleting)b.classList.add('danger');
  window.feedbackTest.start(b,false,deleting);
  assert.equal(b.childNodes.find(n=>n.textContent=== (deleting?'Deleting…':'Saving…'))?.textContent,deleting?'Deleting…':'Saving…');
  assert.equal(b.classes.has('is-deleting'),deleting);
  const work=window.feedbackTest.finish(b,success);await Promise.resolve();
  assert.equal(b.classes.has('is-saved'),success&&!deleting);
  assert(b.childNodes.some(n=>n.textContent===(success?(deleting?'Deleted':'Saved'):'Failed')));
  if(deleting)assert(b.classes.has('danger'));
  await work;assert.deepEqual(b.childNodes,[original]);assert(!b.classes.has('is-deleting'));assert(!b.attrs['aria-busy']);
 }
 console.log('PASS delete/save progress, success, failure and original-button restoration');
})().catch(e=>{console.error(e);process.exitCode=1;});
