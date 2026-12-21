'use strict';
// Keep editor input in the parent document; the email iframe stays script-free.
window.PortelloNewsletterCanvas={mount({frame,surface,onSelect,label=kind=>kind}){
 const buttons=new Map();let selected=null;
 function select(id){selected=id;for(const [key,b]of buttons)b.setAttribute('aria-pressed',String(key===id));for(const b of frame.contentDocument?.querySelectorAll('[data-newsletter-block]')||[])b.classList.toggle('is-selected',b.dataset.newsletterBlock===id);}
 function refresh(){
  const doc=frame.contentDocument;if(!doc)return;
  Object.assign(surface.style,{left:frame.offsetLeft+'px',top:frame.offsetTop+'px',width:frame.offsetWidth+'px',height:frame.offsetHeight+'px'});
  const present=new Set();
  for(const block of doc.querySelectorAll('[data-newsletter-block]')){
   const id=block.dataset.newsletterBlock;present.add(id);let b=buttons.get(id);
   if(!b){b=surface.ownerDocument.createElement('button');b.type='button';b.className='newsletter-block-hit';b.dataset.newsletterBlock=id;b.dataset.newsletterHit=id;b.draggable=false;buttons.set(id,b);surface.append(b);}
   b.setAttribute('aria-label',label(block.getAttribute('aria-label')));const rect=block.getBoundingClientRect();
   Object.assign(b.style,{left:rect.left+'px',top:rect.top+'px',width:rect.width+'px',height:Math.max(20,rect.height)+'px'});
  }
  for(const [id,b]of buttons)if(!present.has(id)){b.remove();buttons.delete(id);}
  select(selected);
 }
 function click(e){const b=e.target.closest?.('[data-newsletter-hit]');if(b&&surface.contains(b)){e.preventDefault();onSelect(b.dataset.newsletterHit);}}
 surface.addEventListener('click',click);
 return {refresh,select,dispose(){surface.removeEventListener('click',click);for(const b of buttons.values())b.remove();buttons.clear();}};
}};
