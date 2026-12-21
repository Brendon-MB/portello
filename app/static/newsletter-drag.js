'use strict';
// Pointer capture keeps newsletter dragging in one gesture across the iframe boundary.
window.PortelloNewsletterDrag={mount({frame,palette,surface,onDrop,onSelect,onStart,onEnd}){
 let gesture=null,doc=null,suppressUntil=0;
 const selector='[data-newsletter-block]';
 function clearMarker(){if(doc)for(const b of doc.querySelectorAll(selector))b.classList.remove('is-drop-before','is-drop-after');}
 const point=event=>({x:event.clientX,y:event.clientY});
 function destination(p){
  const rect=frame.getBoundingClientRect();if(frame.hidden||p.x<rect.left||p.x>rect.right||p.y<rect.top||p.y>rect.bottom)return null;
  const y=(p.y-rect.top)/(rect.height/frame.clientHeight||1),blocks=[...doc.querySelectorAll(selector)].filter(b=>b.dataset.newsletterBlock!==gesture.payload.id);
  const before=blocks.find(b=>{const r=b.getBoundingClientRect();return y<r.top+r.height/2;});
  return {before:before?.dataset.newsletterBlock||null,marker:before||blocks.at(-1),after:!before};
 }
 function finish(event,cancel=false){
  if(!gesture)return;const g=gesture,p=event?point(event):null,target=g.moved&&!cancel&&p?destination(p):null;
  gesture=null;clearMarker();g.owner.classList.remove('is-dragging');g.canvasSource?.classList.remove('is-dragging');
  g.owner.removeEventListener('pointermove',move);g.owner.removeEventListener('pointerup',up);g.owner.removeEventListener('pointercancel',cancelled);g.owner.removeEventListener('lostpointercapture',cancelled);
  if(g.owner.hasPointerCapture?.(g.id))g.owner.releasePointerCapture(g.id);
  if(g.moved){suppressUntil=Date.now()+250;event?.preventDefault();}
  if(target)onDrop(g.payload,target.before);
  onEnd?.();
 }
 function move(event){
  if(!gesture||event.pointerId!==gesture.id)return;const p=point(event);
  if(!gesture.moved&&Math.hypot(p.x-gesture.start.x,p.y-gesture.start.y)<7)return;
  if(!gesture.moved){gesture.moved=true;gesture.owner.classList.add('is-dragging');if(gesture.payload.id){gesture.canvasSource=[...doc.querySelectorAll(selector)].find(b=>b.dataset.newsletterBlock===gesture.payload.id);gesture.canvasSource?.classList.add('is-dragging');onSelect?.(gesture.payload.id);}}
  event.preventDefault();clearMarker();const target=destination(p);target?.marker?.classList.add(target.after?'is-drop-after':'is-drop-before');
 }
 const up=e=>{if(gesture&&e.pointerId===gesture.id)finish(e);},cancelled=e=>{if(gesture&&e.pointerId===gesture.id)finish(e,true);};
 function begin(event,owner,payload){
  if(event.button!==0||event.isPrimary===false||gesture||!doc)return;
  onStart?.();gesture={id:event.pointerId,owner,payload,start:point(event),moved:false};
  owner.addEventListener('pointermove',move);owner.addEventListener('pointerup',up);owner.addEventListener('pointercancel',cancelled);owner.addEventListener('lostpointercapture',cancelled);
  owner.setPointerCapture(event.pointerId);
 }
 function paletteDown(e){const b=e.target.closest?.('[data-newsletter-add]');if(b)begin(e,b,{kind:b.dataset.newsletterAdd});}
 function canvasDown(e){const b=e.target.closest?.(selector);if(b)begin(e,b,{id:b.dataset.newsletterBlock});}
 const cancelNative=e=>e.preventDefault();
 function suppressClick(e){if(Date.now()<suppressUntil){e.preventDefault();e.stopImmediatePropagation();}}
 surface.addEventListener('pointerdown',canvasDown);surface.addEventListener('click',suppressClick,true);surface.addEventListener('dragstart',cancelNative);palette.addEventListener('dragstart',cancelNative);palette.addEventListener('pointerdown',paletteDown);palette.addEventListener('click',suppressClick,true);
 return {isDragging:()=>!!gesture,bindDocument(next){finish(null,true);doc=next;},dispose(){finish(null,true);palette.removeEventListener('dragstart',cancelNative);palette.removeEventListener('pointerdown',paletteDown);palette.removeEventListener('click',suppressClick,true);surface.removeEventListener('pointerdown',canvasDown);surface.removeEventListener('click',suppressClick,true);surface.removeEventListener('dragstart',cancelNative);}};
}};
