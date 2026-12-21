const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class Element{
 constructor(data={},rect={}){this.dataset=data;this.rect=rect;this.listeners={};this.classes=new Set();this.classList={add:(...x)=>x.forEach(v=>this.classes.add(v)),remove:(...x)=>x.forEach(v=>this.classes.delete(v))};this.capture=null;}
 addEventListener(k,f){(this.listeners[k]??=new Set()).add(f);}removeEventListener(k,f){this.listeners[k]?.delete(f);}
 emit(k,e){e.target??=this;for(const f of [...this.listeners[k]||[]])f(e);}
 closest(s){return s.includes('newsletter-add')?this.dataset.newsletterAdd?this:null:this.dataset.newsletterBlock?this:null;}
 getBoundingClientRect(){return this.rect;}setPointerCapture(id){this.capture=id;}hasPointerCapture(id){return this.capture===id;}releasePointerCapture(){this.capture=null;}
}
global.window={};vm.runInThisContext(fs.readFileSync('app/static/newsletter-drag.js','utf8'));
let now=10000;Date.now=()=>now;
const frame=new Element({}, {left:200,top:100,right:840,bottom:900,width:640,height:800});frame.clientWidth=640;frame.clientHeight=800;
const surface=new Element(),palette=new Element(),logo=new Element({newsletterAdd:'logo'}),doc=new Element();
const blocks=['a','b','c'].map((id,i)=>new Element({newsletterBlock:id},{top:10+i*120,height:100}));doc.querySelectorAll=()=>blocks;
const dropped=[],selected=[];let ended=0;
const control=window.PortelloNewsletterDrag.mount({frame,palette,surface,onDrop:(p,before)=>dropped.push({p,before}),onSelect:id=>selected.push(id),onEnd:()=>ended++});control.bindDocument(doc);
const e=(x,y,id=1)=>({clientX:x,clientY:y,pointerId:id,button:0,isPrimary:true,preventDefault(){this.prevented=true;},stopImmediatePropagation(){this.stopped=true;}});
function start(owner,local,x,y){now+=500;const ev=e(x,y);ev.target=owner;(local?surface:palette).emit('pointerdown',ev);assert.equal(owner.capture,1);}
// Palette -> a position within the framed document.
start(logo,false,20,40);logo.emit('pointermove',e(300,250));assert(blocks[1].classes.has('is-drop-before'));logo.emit('pointerup',e(300,250));assert.deepEqual(dropped.pop(),{p:{kind:'logo'},before:'b'});assert.equal(logo.capture,null);
const click=e(0,0);palette.emit('click',click);assert(click.prevented&&click.stopped);
// Frame-local coordinates -> reorder at the beginning and end.
start(blocks[2],true,250,370);blocks[2].emit('pointermove',e(250,120));blocks[2].emit('pointerup',e(250,120));assert.deepEqual(dropped.pop(),{p:{id:'c'},before:'a'});assert.equal(selected.at(-1),'c');
start(blocks[0],true,250,120);blocks[0].emit('pointermove',e(250,800));assert(blocks[2].classes.has('is-drop-after'));blocks[0].emit('pointerup',e(250,800));assert.deepEqual(dropped.pop(),{p:{id:'a'},before:null});
// Clicks, outside drops and cancelled/lost gestures cannot change the template.
start(logo,false,20,40);logo.emit('pointerup',e(20,40));assert.equal(dropped.length,0);
start(logo,false,20,40);logo.emit('pointermove',e(300,250));logo.emit('pointercancel',e(300,250));assert.equal(dropped.length,0);
start(logo,false,20,40);logo.emit('pointermove',e(300,250));logo.emit('pointerup',e(900,250));assert.equal(dropped.length,0);
// Scaled phone canvas uses document coordinates for insertion markers.
Object.assign(frame.rect,{right:520,bottom:500,width:320,height:400});start(logo,false,20,40);logo.emit('pointermove',e(240,175));logo.emit('pointerup',e(240,175));assert.equal(dropped.pop().before,'b');
const native=e(0,0);surface.emit('dragstart',native);assert(native.prevented);
assert(!control.isDragging());assert(blocks.every(b=>b.classes.size===0));assert(ended>=7);control.dispose();assert([...palette.listeners.pointerdown].length===0);
console.log('PASS palette insertion, framed reordering, end drops, scaled geometry, click/cancel/outside safety and cleanup');
