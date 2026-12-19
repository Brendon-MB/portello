// Exercise the real shared toolbar without depending on an installed browser.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class Element{
 constructor(tag){this.tagName=tag.toUpperCase();this.nodeType=1;this.children=[];this.childNodes=this.children;this.style={setProperty(){}};this.dataset={};this.attrs={};this.listeners={};this.isConnected=true;this.classList={add(){},contains(){return false;}};}
 append(...nodes){for(const n of nodes){n.parentElement=this;this.children.push(n);}}
 contains(n){return n===this||this.children.some(x=>x===n||x.contains?.(n));}
 setAttribute(k,v){this.attrs[k]=v;}getAttribute(k){return this.attrs[k];}
 addEventListener(k,v){this.listeners[k]=v;}get options(){return this.children;}
 focus(){document.activeElement=this;}querySelectorAll(){return [];}
}
const box=new Element('div'),tools=new Element('div'),bold=new Element('b'),plain=new Element('span');
bold.style.color='#cc3377';bold.style.fontSize='24px';
const a={nodeType:3,textContent:'Bold text',parentElement:bold},b={nodeType:3,textContent:'Plain text',parentElement:plain};bold.append(a);plain.append(b);box.append(bold,plain);
let selected=[a],changes=0,refreshes=0,commands=0;
const range={collapsed:false,startContainer:a,endContainer:a,startOffset:0,endOffset:9,commonAncestorContainer:box,cloneRange(){return {...this};},intersectsNode(n){return selected.includes(n);}};
const selection={rangeCount:1,anchorNode:a,focusNode:a,getRangeAt(){return range;}};
global.window={PortelloColor:{toHex:x=>x,refresh(){refreshes++;}},PortelloSelect:{refresh(){refreshes++;}}};global.Node={TEXT_NODE:3};global.NodeFilter={SHOW_TEXT:4};global.getSelection=()=>selection;
global.getComputedStyle=n=>({fontWeight:n===bold?'700':'400',fontStyle:n===bold?'italic':'normal',textDecorationLine:n===bold?'underline':'none',color:n.style.color||'#222222',textAlign:'left',direction:'ltr'});
global.document={createElement:t=>new Element(t),addEventListener(){},removeEventListener(){},execCommand(){commands++;},createTreeWalker(){let i=0;const nodes=[a,b];return{nextNode(){this.currentNode=nodes[i++];return !!this.currentNode;}};}};
vm.runInThisContext(fs.readFileSync('app/static/formatting-tools.js','utf8'));
const editor=window.PortelloFormatting.mount(box,tools,x=>x,()=>changes++,{defaultColor:()=>'#222222'});
editor.refresh();
const button=name=>tools.children.find(x=>x.attrs['aria-label']===name),color=tools.children.find(x=>x.type==='color'),size=tools.children.find(x=>x.tagName==='SELECT');
assert.equal(button('Bold').attrs['aria-pressed'],'true');assert.equal(button('Italic').attrs['aria-pressed'],'true');assert.equal(button('Underline').attrs['aria-pressed'],'true');assert.equal(color.value,'#cc3377');assert.equal(size.value,'24');
selected=[a,b];range.endContainer=b;range.endOffset=10;selection.focusNode=b;editor.refresh();assert.equal(button('Bold').attrs['aria-pressed'],'mixed');assert.equal(color.dataset.selectionMixed,'true');assert.equal(size.value,'mixed');
selected=[b];range.startContainer=b;range.startOffset=0;selection.anchorNode=b;editor.refresh();assert.equal(button('Bold').attrs['aria-pressed'],'false');assert.equal(color.value,'#222222');assert.equal(size.value,'default');assert.equal(color.dataset.selectionMixed,'false');
assert.equal(changes,0);assert.equal(commands,0);assert(refreshes>=6);
console.log('PASS selection formatting, mixed states, colour/default, size and non-mutating refresh');
