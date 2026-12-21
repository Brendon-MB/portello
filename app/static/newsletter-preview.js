'use strict';
// Keep scripts disabled; same-origin access lets the parent verify the document.
window.PortelloNewsletterPreview=(()=>{
 let sequence=0;
 function mount(frame){
  let cancel=null;
  function load(html){
   cancel?.();
   return new Promise((resolve,reject)=>{
    if(typeof html!=='string'||!/<body\b/i.test(html)){reject(Error('The preview returned no email content.'));return;}
    const marker=String(++sequence);let timer=null,settled=false;
    frame.style.visibility='hidden';frame.setAttribute('aria-busy','true');
    function finish(error){if(settled)return;settled=true;clearInterval(timer);frame.removeEventListener('load',check);frame.removeAttribute('aria-busy');cancel=null;if(error){reject(error);return;}frame.style.visibility='visible';resolve();}
    function check(){
     if(!frame.isConnected){finish(Error('Preview closed.'));return;}
     try{
      const body=frame.contentDocument?.body;
      if(body?.getAttribute('data-preview-load')!==marker)return;
      if(!body.textContent.trim()&&!body.querySelector('img,hr')){finish(Error('The preview returned no email content.'));return;}
      frame.style.height=Math.max(600,body.scrollHeight+32)+'px';finish();
     }catch(error){finish(Error('Unable to display the newsletter preview.'));}
    }
    const started=Date.now();cancel=()=>finish(Error('Preview closed.'));
    frame.addEventListener('load',check);
    timer=setInterval(()=>{check();if(!settled&&Date.now()-started>15000)finish(Error('The newsletter preview did not load. Please try again.'));},100);
    frame.srcdoc=html.replace(/<body\b/i,'<body data-preview-load="'+marker+'"');
   });
  }
  return {load,dispose(){cancel?.();}};
 }
 return {mount};
})();
