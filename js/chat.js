/* Session-scoped messaging. No provider credentials; public default is disabled. */
(function () {
  'use strict';
  var panel=document.getElementById('chat-panel'), launcher=document.getElementById('chat-launch');
  if (!panel || !launcher) return;
  var form=document.getElementById('chat-form'), status=document.getElementById('chat-status');
  var transcript=document.getElementById('chat-messages'), input=document.getElementById('chat-message');
  var send=document.getElementById('chat-send'), retry=document.getElementById('chat-retry');
  var config=window.PORTFOLIO_CHAT || {}, enabled=config.enabled === true && /^https:\/\//.test(config.endpoint || '');
  // Loopback is permitted only when both the page and API are local development origins.
  if (config.enabled && ['localhost','127.0.0.1'].includes(location.hostname)) {
    try { enabled=['localhost','127.0.0.1'].includes(new URL(config.endpoint).hostname) || enabled; } catch (_) {}
  }
  var token='', polling=0, busy=false, pollBusy=false, open=false, lastRequest=null, controller=null, rendered='';
  try { token=localStorage.getItem('portfolio.chat.token') || ''; } catch (_) {}
  function remember(value) { token=value; try { if(value)localStorage.setItem('portfolio.chat.token',value);else localStorage.removeItem('portfolio.chat.token'); } catch (_) {} }
  function stop(){clearTimeout(polling);polling=0;}
  async function api(path,method,data) {
    var abort=new AbortController(),timer=setTimeout(function(){abort.abort();},10000);
    controller=abort;
    try {
      var headers={'Content-Type':'application/json'};
      if(token)headers.Authorization='Bearer '+token;
      var response=await fetch(config.endpoint.replace(/\/$/,'')+path,{method:method || 'GET',headers:headers,body:data?JSON.stringify(data):undefined,signal:abort.signal,credentials:'omit',cache:'no-store'});
      if(response.status===401)remember('');
      if(!response.ok)throw new Error('Request unavailable');
      return await response.json();
    } finally {clearTimeout(timer);if(controller===abort)controller=null;}
  }
  function showMessages(messages) {
    var signature=JSON.stringify(messages);
    if(signature===rendered)return;
    rendered=signature;transcript.replaceChildren();
    messages.forEach(function(m){
      var bubble=document.createElement('p'),text=document.createElement('span'),time=document.createElement('time');
      bubble.className='chat-bubble '+(m.sender==='owner'?'owner':'visitor');
      text.textContent=(m.sender==='owner'?'Ashutosh: ':'')+m.text;
      var date=new Date(m.created*1000);time.dateTime=date.toISOString();time.textContent=date.toLocaleTimeString(document.documentElement.lang,{hour:'2-digit',minute:'2-digit'});
      bubble.append(text,time);transcript.appendChild(bubble);
    });
    transcript.scrollTop=transcript.scrollHeight;
  }
  async function poll(){
    stop();if(!enabled || !token || !open || document.hidden || busy || pollBusy)return;
    pollBusy=true;
    try {var data=await api('/messages');showMessages(data.messages);retry.hidden=true;}
    catch(_){status.textContent=panel.dataset.error;retry.hidden=false;}
    finally{pollBusy=false;if(open && token && !document.hidden && !busy)polling=setTimeout(poll,3000);}
  }
  function setOpen(value){
    open=value;panel.hidden=!open;launcher.setAttribute('aria-expanded',String(open));
    if(open){document.getElementById('chat-close').focus();poll();}
    else{stop();launcher.focus();}
  }
  launcher.addEventListener('click',function(){setOpen(!open);});
  document.getElementById('chat-close').addEventListener('click',function(){setOpen(false);});
  panel.addEventListener('keydown',function(e){if(e.key==='Escape'){setOpen(false);}});
  document.addEventListener('visibilitychange',function(){if(document.hidden)stop();else poll();});
  window.addEventListener('pagehide',function(){stop();if(controller)controller.abort();});
  retry.addEventListener('click',function(){poll();});
  if(!enabled){form.hidden=true;retry.hidden=true;return;}
  status.textContent=panel.dataset.ready;
  form.hidden=false;
  form.addEventListener('submit',async function(e){
    e.preventDefault();if(busy)return;
    var message=input.value.trim();if(!message)return;
    busy=true;stop();send.disabled=true;status.textContent=panel.dataset.sending;
    if(!lastRequest || lastRequest.text!==message)lastRequest={text:message,requestId:crypto.randomUUID()};
    try {
      if(!token){var session=await api('/sessions','POST',{name:document.getElementById('chat-name').value.trim(),email:document.getElementById('chat-email').value.trim()});remember(session.token);}
      await api('/messages','POST',lastRequest);
      input.value='';lastRequest=null;status.textContent=panel.dataset.sent;retry.hidden=true;
    }catch(_){status.textContent=panel.dataset.error;retry.hidden=false;}
    finally{busy=false;send.disabled=false;poll();}
  });
  document.getElementById('chat-delete').addEventListener('click',async function(){
    if(busy || !token)return;busy=true;stop();
    try{await api('/session','DELETE');remember('');transcript.replaceChildren();rendered='';status.textContent=panel.dataset.ready;}
    catch(_){status.textContent=panel.dataset.error;}
    finally{busy=false;}
  });
}());
