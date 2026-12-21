const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class Element{
 constructor(data={}){this.dataset=data;this.style={};this.attrs={};this.children=[];this.listeners={};this.classes=new Set();this.classList={toggle:(k,on)=>on?this.classes.add(k):this.classes.delete(k)};}
 setAttribute(k,v){this.attrs[k]=v;}getAttribute(k){return this.attrs[k];}getBoundingClientRect(){return this.rect;}
 addEventListener(k,fn){this.listeners[k]=fn;}removeEventListener(k){delete this.listeners[k];}
 append(b){b.parent=this;this.children.push(b);}remove(){const a=this.parent.children;a.splice(a.indexOf(this),1);}
 contains(b){return this.children.includes(b);}closest(){return this.dataset.newsletterHit?this:null;}
}
global.window={};vm.runInThisContext(fs.readFileSync('app/static/newsletter-canvas-controls.js','utf8'));
const blocks=['first','middle','last'].map((id,i)=>{const b=new Element({newsletterBlock:id});b.rect={left:24,top:24+i*120,width:592,height:100};b.attrs['aria-label']=['heading','text','logo'][i];return b;});
// Deliberately no event APIs in the framed document: all selection must run in the parent.
const frame={contentDocument:{querySelectorAll:()=>blocks},offsetLeft:40,offsetTop:0,offsetWidth:640,offsetHeight:600};
const surface=new Element();surface.ownerDocument={createElement:()=>new Element()};const selected=[];
const control=window.PortelloNewsletterCanvas.mount({frame,surface,onSelect:id=>{selected.push(id);control.select(id);},label:k=>'Edit '+k});control.refresh();
assert.equal(surface.children.length,3);assert.equal(surface.style.left,'40px');
for(const b of surface.children){
 assert.equal(b.type,'button');const e={target:b,preventDefault(){this.prevented=true;}};surface.listeners.click(e);assert(e.prevented);assert.equal(selected.at(-1),b.dataset.newsletterHit);
 assert.equal(b.attrs['aria-pressed'],'true');assert.equal(blocks.filter(x=>x.classes.has('is-selected')).length,1);assert(blocks.find(x=>x.dataset.newsletterBlock===b.dataset.newsletterHit).classes.has('is-selected'));
}
assert.deepEqual(selected,['first','middle','last']);assert.equal(surface.children[0].attrs['aria-label'],'Edit heading');
const original=surface.children[0];blocks[0].rect.height=180;frame.offsetLeft=70;control.refresh();assert.equal(surface.children[0],original);assert.equal(original.style.height,'180px');assert.equal(surface.style.left,'70px');
blocks.pop();control.refresh();assert.equal(surface.children.length,2);control.dispose();assert.equal(surface.children.length,0);assert(!surface.listeners.click);
console.log('PASS first/middle/last selection, accessible parent buttons, selected state, resize alignment, stable hit targets and cleanup');
