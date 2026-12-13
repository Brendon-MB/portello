"use strict";
(() => {
 const ribbon=document.querySelector('.mail-test-ribbon');if(!ribbon)return;
 const timers=[];let interval;
 function dismiss(){ribbon.classList.add('is-fading');timers.push(setTimeout(()=>{ribbon.hidden=true;},450));}
 const seconds=Number(ribbon.dataset.retrySeconds)||0;
 if(seconds>0){
  const deadline=Date.now()+seconds*1000,button=document.querySelector('#mail-editor-form button[value=test]');
  if(button)button.disabled=true;
  function tick(){
   const remaining=Math.max(0,Math.ceil((deadline-Date.now())/1000));
   if(!remaining){clearInterval(interval);if(button)button.disabled=false;dismiss();return;}
   ribbon.querySelector('[data-mail-test-message]').textContent=ribbon.dataset.retryMessage.replace('{seconds}',String(remaining));
  }
  tick();interval=setInterval(tick,1000);
 }else if(ribbon.dataset.kind==='success')timers.push(setTimeout(dismiss,6000));
 window.addEventListener('pagehide',()=>{clearInterval(interval);timers.forEach(clearTimeout);},{once:true});
})();
