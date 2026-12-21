 'use strict';
// One shared toolbar for email, newsletters, pages and guides.
window.PortelloFormatting={mount(box,tools,t,onchange,{basic=false,defaultColor=null,defaultAlign=null}={}){
 let range;
 const commands=new Map(),option=value=>typeof value==='function'?value():value;
 const hex=value=>window.PortelloColor?window.PortelloColor.toHex(value):value||'#000000';
 const remember=()=>{const selection=getSelection();if(selection.rangeCount&&box.contains(selection.anchorNode)&&box.contains(selection.focusNode))range=selection.getRangeAt(0).cloneRange();};
 function restore(){if(!range||!box.contains(range.commonAncestorContainer))return false;box.focus();const selection=getSelection();selection.removeAllRanges();selection.addRange(range);return true;}
 function apply(command,value=null){
  const focused=document.activeElement,preserve=focused?.classList.contains('portello-color-hex')?focused:null,start=preserve?.selectionStart,end=preserve?.selectionEnd;
  if(!restore())return;
  if(command==='foreColor')document.execCommand('styleWithCSS',false,true);
  document.execCommand(command,false,value);
  if(command==='foreColor')document.execCommand('styleWithCSS',false,false);
  remember();sync();onchange(box.innerHTML);
  if(preserve?.isConnected){preserve.focus({preventScroll:true});if(start!==null&&end!==null)preserve.setSelectionRange(start,end);}
 }
 function command(name,action,icon,key=null){const button=document.createElement('button'),glyph=document.createElement('i');button.type='button';button.className='secondary rich-tool-button';button.title=t(name);button.setAttribute('aria-label',t(name));glyph.className='fa-solid fa-'+icon;glyph.setAttribute('aria-hidden','true');button.append(glyph);button.onmousedown=event=>{remember();event.preventDefault();};button.onclick=action;if(key){commands.set(key,button);button.setAttribute('aria-pressed','false');}tools.append(button);return button;}
 for(const [name,action,icon]of [['Bold','bold','bold'],['Italic','italic','italic'],['Underline','underline','underline']])command(name,()=>apply(action),icon,action);
 const size=document.createElement('select');size.className='rich-text-size';size.setAttribute('aria-label',t('Font size'));
 for(const [value,label]of [['mixed',t('Mixed sizes')],['default',t('Default size')],...[12,14,16,18,20,24,32].map(n=>[String(n),n+' px'])]){const item=document.createElement('option');item.value=value;item.textContent=label;item.disabled=value==='mixed';size.append(item);}size.value='default';size.disabled=true;size.onpointerdown=remember;tools.append(size);
 function element(node){return node?.nodeType===Node.TEXT_NODE?node.parentElement:node;}
 function selectionNodes(){
  if(!range||!box.contains(range.commonAncestorContainer))return [];
  if(range.collapsed){const node=range.startContainer;if(node.nodeType===Node.TEXT_NODE)return [node];return [node.childNodes[range.startOffset]||node.childNodes[range.startOffset-1]||node];}
  const nodes=[],walker=document.createTreeWalker(box,NodeFilter.SHOW_TEXT);
  while(walker.nextNode()){const node=walker.currentNode;if(!node.textContent.trim()||!range.intersectsNode(node)||(node===range.startContainer&&range.startOffset>=node.textContent.length)||(node===range.endContainer&&range.endOffset===0))continue;nodes.push(node);}return nodes.length?nodes:[range.startContainer];
 }
 function state(node){
  const target=element(node)||box,computed=getComputedStyle(target);let font='default',fontFound=false,color=null,alignment=null,list=null,underline=false;
  for(let parent=target;parent&&box.contains(parent);parent=parent.parentElement){
   const style=getComputedStyle(parent);
   underline||=style.textDecorationLine?.split(' ').includes('underline')||['U','INS'].includes(parent.tagName);
   if(parent!==box){if(!fontFound&&parent.style.fontSize){font=parent.style.fontSize==='1rem'?'default':String(parseFloat(parent.style.fontSize));fontFound=true;}if(color===null&&parent.style.color&&!['inherit','unset'].includes(parent.style.color))color=style.color;if(color===null&&parent.tagName==='FONT'&&parent.getAttribute('color'))color=parent.getAttribute('color');if(alignment===null&&parent.style.textAlign)alignment=style.textAlign;}
   if(list===null&&['UL','OL'].includes(parent.tagName))list=parent.tagName;
   if(parent===box)break;
  }
  alignment=alignment||option(defaultAlign)||getComputedStyle(box).textAlign||'left';if(alignment==='start')alignment=computed.direction==='rtl'?'right':'left';if(alignment==='end')alignment=computed.direction==='rtl'?'left':'right';
  return {bold:computed.fontWeight==='bold'||parseFloat(computed.fontWeight)>=600,italic:['italic','oblique'].includes(computed.fontStyle),underline,insertUnorderedList:list==='UL',insertOrderedList:list==='OL',justifyLeft:alignment==='left',justifyCenter:alignment==='center',justifyRight:alignment==='right',font,color:hex(color||option(defaultColor)||getComputedStyle(box).color)};
 }
 function sync(){
  const alignment=option(defaultAlign);if(alignment)box.style.textAlign=alignment;
  const nodes=selectionNodes(),states=nodes.map(state),valid=states.length>0;
  size.disabled=!valid||range.collapsed;
  const fonts=new Set(states.map(value=>value.font)),font=fonts.size>1?'mixed':[...fonts][0]||'default';size.value=[...size.options].some(item=>item.value===font)?font:'mixed';window.PortelloSelect?.refresh(size);
  const typing=valid&&range.collapsed&&(document.activeElement===box||box.contains(document.activeElement));
  for(const [key,button]of commands){let values=states.map(value=>value[key]);if(typing&&document.queryCommandState){try{values=[document.queryCommandState(key)];}catch{}}const pressed=values.length&&values.every(Boolean)?'true':values.some(Boolean)?'mixed':'false';button.setAttribute('aria-pressed',pressed);}
  const colors=new Set(states.map(value=>value.color));color.dataset.selectionMixed=String(colors.size>1);paint.dataset.mixed=String(colors.size>1);
  if(colors.size===1)color.value=[...colors][0];else if(!valid)color.value=hex(option(defaultColor)||getComputedStyle(box).color||'#000000');
  paint.style.setProperty('--format-color',color.value);window.PortelloColor?.refresh(color);
 }
 size.onchange=()=>{
  const value=size.value;if(value==='mixed'||!restore()||range.collapsed)return;
  const before=range.cloneRange();before.selectNodeContents(box);before.setEnd(range.startContainer,range.startOffset);const start=before.toString().length,end=start+range.toString().length;
  document.execCommand('styleWithCSS',false,false);document.execCommand('fontSize',false,'7');
  box.querySelectorAll('font[size="7"]').forEach(n=>{const span=document.createElement('span');span.style.fontSize=value==='default'?'1rem':value+'px';while(n.firstChild)span.append(n.firstChild);n.replaceWith(span);});
  const walker=document.createTreeWalker(box,NodeFilter.SHOW_TEXT),selected=document.createRange();let offset=0,started=false;
  while(walker.nextNode()){const n=walker.currentNode,length=n.textContent.length;if(!started&&start<=offset+length){selected.setStart(n,Math.max(0,start-offset));started=true;}if(started&&end<=offset+length){selected.setEnd(n,Math.max(0,end-offset));break;}offset+=length;}
  const s=getSelection();s.removeAllRanges();s.addRange(selected);remember();sync();onchange(box.innerHTML);
 };
for(const [name,action,icon]of [['Bulleted list','insertUnorderedList','list-ul'],['Numbered list','insertOrderedList','list-ol'],...(!basic?[['Align left','justifyLeft','align-left'],['Align center','justifyCenter','align-center'],['Align right','justifyRight','align-right']]:[])])command(name,()=>apply(action),icon,action);
 const color=document.createElement('input');color.type='color';color.value='#159eff';color.setAttribute('aria-label',t('Choose text color'));color.dataset.mixedLabel=t('Mixed colors');color.onpointerdown=remember;
 const paint=command('Apply text color',()=>apply('foreColor',color.value),'font');paint.classList.add('rich-apply-color');
 color.oninput=()=>{color.dataset.selectionMixed='false';paint.dataset.mixed='false';paint.style.setProperty('--format-color',color.value);apply('foreColor',color.value);};tools.append(color,paint);
 const update=()=>{remember();sync();};box.addEventListener('keyup',update);box.addEventListener('mouseup',update);box.addEventListener('focus',update);box.addEventListener('input',()=>{update();onchange(box.innerHTML);});
 const onSelection=()=>{if(!box.isConnected){document.removeEventListener('selectionchange',onSelection);return;}if(box.contains(getSelection().anchorNode))update();};document.addEventListener('selectionchange',onSelection);
 box.addEventListener('paste',event=>{event.preventDefault();document.execCommand('insertText',false,event.clipboardData.getData('text/plain'));});box.addEventListener('drop',event=>event.preventDefault());
 sync();
 return {refresh:update,insertText(text){
  if(!restore()){box.focus();const selection=getSelection(),end=document.createRange();end.selectNodeContents(box);end.collapse(false);selection.removeAllRanges();selection.addRange(end);}
  document.execCommand('insertText',false,text);remember();sync();onchange(box.innerHTML);
 }};
}};
