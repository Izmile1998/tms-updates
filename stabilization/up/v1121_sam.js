/* v1121: Samsara belongs to ONE company. Before any Samsara request the app asks the PCS server whether the open company has
   its own Samsara key. No key -> nothing is requested and "Samsara isn't connected for this company" is shown.
   The decision is the server's (samsara-mileage version 8); this code only follows it. No key is ever kept or shown here. */
const SAMC={st:{},at:{},wait:{},TEXT:"Samsara isn't connected for this company"};
const samcCo=()=>{try{return (typeof cloud!=='undefined'&&cloud.on&&cloud.sb&&cloud.company)?String(cloud.company):'';}catch(e){return '';}};
async function samcInvoke(body,ms){
 try{if(typeof cloud==='undefined'||!cloud.on||!cloud.sb||!cloud.sb.functions)return null;
  const r=await Promise.race([cloud.sb.functions.invoke('samsara-mileage',{body}),new Promise(res=>setTimeout(()=>res(null),ms||20000))]);
  if(!r)return null;if(r.data&&typeof r.data==='object')return r.data;
  if(r.error&&r.error.context&&typeof r.error.context.json==='function'){try{return await r.error.context.json();}catch(e){}}
  return null;}catch(e){return null;}}
const samcKey=co=>'pcs.samconn.'+co;
/* {connected, via} for the open company, or null when the server could not be asked and nothing is known yet */
async function samcStatus(co,force){
 if(!co)return null;
 if(!force&&SAMC.st[co]&&Date.now()-(SAMC.at[co]||0)<60000)return SAMC.st[co];
 if(SAMC.wait[co])return SAMC.wait[co];
 SAMC.wait[co]=(async()=>{
  const r=await samcInvoke({op:'status',company:co});let st=null;
  if(r&&r.ok&&r.op==='status')st={connected:r.connected===true,via:r.via||''};
  else if(r&&r.reason==='forbidden')st={connected:false,via:''};
  if(st){SAMC.st[co]=st;SAMC.at[co]=Date.now();try{localStorage.setItem(samcKey(co),st.connected?'1:'+st.via:'0');}catch(e){}}
  else if(!SAMC.st[co]){let m='';try{m=localStorage.getItem(samcKey(co))||'';}catch(e){}
   if(m){SAMC.st[co]={connected:m[0]==='1',via:m.slice(2)};SAMC.at[co]=Date.now()-45000;}}
  delete SAMC.wait[co];return SAMC.st[co]||null;})();
 return SAMC.wait[co];}
function samcForget(co){if(co){delete SAMC.st[co];delete SAMC.at[co];}else{SAMC.st={};SAMC.at={};}}
/* live vehicles of the open company: {none:true} = not connected; otherwise {r:{ok,status}, j:{vehicles,...}} */
async function samcLive(co){
 const st=await samcStatus(co),bad=why=>({r:{ok:false,status:0},j:{why}});
 if(co!==samcCo())return bad('the company was switched');
 if(!st)return bad('could not be checked right now');
 if(!st.connected)return {none:true};
 if(st.via==='function'){const j=await samcInvoke({op:'live',company:co},45000);
  if(co!==samcCo())return bad('the company was switched');
  if(j&&j.reason==='not-connected'){samcForget(co);return {none:true};}
  if(j&&j.reason==='forbidden'){samcForget(co);return {none:true};}
  return {r:{ok:!!(j&&j.ok),status:200},j:j||{why:'the server did not answer'}};}
 const r=await v63Fetch('/samsara/'+encodeURIComponent(co)+'/live');let j={};try{j=await r.json();}catch(e){}
 if(co!==samcCo())return bad('the company was switched');
 return {r,j};}
/* Fleet Map without a key: the empty state. "Connect Samsara" is offered to the Master only. */
function samcEmptyHtml(){let m=false;try{m=v9IsMaster();}catch(e){}
 return '<div class="samc-none"><svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-6.5-5.6-6.5-10.5a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.3"/><path d="M4 4l16 16"/></svg>'+
  '<b>'+esc(SAMC.TEXT)+'</b><span>No vehicles, odometers or miles are shown here.</span>'+
  (m?'<button type="button" class="samc-go" onclick="TMSV9.management(\'samsara\')">Connect Samsara</button>':'<span class="samc-ask">Ask the Master account to connect it.</span>')+'</div>';}
function samcFleetNone(on){fm.noConn=!!on;const root=document.getElementById('fmRoot');if(root)root.classList.toggle('fm-nc',!!on);
 if(on){fm.data=[];fm.msg='';fm.warn='';fm.sel=null;try{fm.cand.clear();}catch(e){}const sh=document.getElementById('fmAddShade');if(sh)sh.remove();}}

/* Management > Samsara (Master only): every company, whether it has a key, and Add key / Replace key / Disconnect. */
headings.mgmt_samsara='Samsara';customModules.add('mgmt_samsara');
const samcName=id=>{try{const p=v9CompanyProfileValues(id);return (p&&p.name)||companies[id]||id;}catch(e){return id;}};
const samcWhen=t=>{try{return t?new Date(t).toLocaleDateString([], {month:'short',day:'numeric',year:'numeric'}):'';}catch(e){return '';}};
const samcArg=id=>"decodeURIComponent('"+encodeURIComponent(String(id))+"')";
async function samcMgmtLoad(){
 const host=document.getElementById('samcMgmt');if(!host)return;
 const r=await samcInvoke({op:'keys'},30000);if(!document.getElementById('samcMgmt'))return;
 if(!r||!r.ok){host.innerHTML='<div class="samc-empty">The list could not be loaded'+(r&&r.why?': '+esc(r.why):'. Try again in a moment.')+' <button type="button" onclick="samcMgmtLoad()">Try again</button></div>';return;}
 const L=(r.companies||[]).slice().sort((a,b)=>samcName(a.company).localeCompare(samcName(b.company)));
 host.innerHTML='<table><thead><tr><th>Company</th><th>Samsara</th><th>Last change</th><th></th></tr></thead><tbody>'+
  L.map(c=>'<tr data-co="'+esc(c.company)+'"><td><b>'+esc(samcName(c.company))+'</b></td><td>'+(c.connected?'<span class="samc-pill on"><i></i>Connected</span>':'<span class="samc-pill"><i></i>Not connected</span>')+'</td><td class="samc-mut">'+(c.at&&c.by&&c.by!=='setup'?esc(c.by)+' · '+esc(samcWhen(c.at)):'')+'</td><td class="samc-act">'+
   (c.connected?'<button type="button" data-a="replace" onclick="samcKeyAsk('+samcArg(c.company)+',true)">Replace key</button><button type="button" class="samc-danger" data-a="disconnect" onclick="samcDisconnectAsk('+samcArg(c.company)+')">Disconnect</button>'
              :'<button type="button" class="samc-primary" data-a="add" onclick="samcKeyAsk('+samcArg(c.company)+',false)">Add key</button>')+'</td></tr>').join('')+
  '</tbody></table><p class="samc-note">Each company uses only its own Samsara account. A company without a key shows no vehicles, no odometers and no miles. A key is kept on the PCS server only: it is never shown again after saving and is never sent to a browser.</p>';}
window.samcMgmtLoad=samcMgmtLoad;
function samcBox(html){const old=document.getElementById('samcShade');if(old)old.remove();
 const sh=document.createElement('div');sh.id='samcShade';sh.innerHTML='<div class="samc-box" role="dialog" aria-modal="true">'+html+'</div>';document.body.appendChild(sh);
 sh.addEventListener('mousedown',e=>{if(e.target===sh&&!sh.dataset.busy)sh.remove();});
 sh.addEventListener('keydown',e=>{if(e.key==='Escape'&&!sh.dataset.busy){e.stopPropagation();sh.remove();}});return sh;}
function samcAfter(co){samcForget(co);samcMgmtLoad();try{if(co===samcCo()){if(document.getElementById('fmList'))fmPoll(false);}}catch(e){}}
window.samcKeyAsk=(co,replace)=>{let m=false;try{m=v9IsMaster();}catch(e){}if(!m)return;
 const sh=samcBox('<h4>'+(replace?'Replace Samsara key':'Add Samsara key')+'</h4><div class="samc-sub">'+esc(samcName(co))+'</div>'+
  '<label for="samcKeyIn">Samsara API key</label><input id="samcKeyIn" type="password" autocomplete="off" spellcheck="false" placeholder="Paste the API key of this company\'s Samsara account">'+
  '<p class="samc-note">The key is checked with Samsara, then stored on the PCS server only. It is not shown again after saving.'+(replace?' The key in use now is replaced.':'')+'</p>'+
  '<div class="samc-err" id="samcErr" hidden></div><div class="samc-btns"><button type="button" data-a="cancel">Cancel</button><button type="button" class="samc-primary" data-a="save">Save key</button></div>');
 const inp=sh.querySelector('#samcKeyIn'),err=sh.querySelector('#samcErr'),sv=sh.querySelector('[data-a="save"]');setTimeout(()=>inp.focus(),30);
 sh.querySelector('[data-a="cancel"]').onclick=()=>{if(!sh.dataset.busy)sh.remove();};
 const go=async()=>{if(sh.dataset.busy)return;const key=inp.value.trim();err.hidden=true;
  if(key.length<20||/\s/.test(key)){err.textContent='That does not look like a Samsara API key.';err.hidden=false;return;}
  sh.dataset.busy='1';sv.disabled=true;sv.textContent='Checking with Samsara…';let by='';try{by=(v9User()||{}).username||activeUser||'';}catch(e){}
  const r=await samcInvoke({op:'key-set',company:co,key,by},45000);inp.value='';delete sh.dataset.busy;
  if(r&&r.ok){sh.remove();samcAfter(co);return;}
  sv.disabled=false;sv.textContent='Save key';err.textContent=(r&&r.why)||'The key could not be saved. Nothing was changed. Try again.';err.hidden=false;inp.focus();};
 sv.onclick=go;inp.addEventListener('keydown',e=>{if(e.key==='Enter')go();});};
window.samcDisconnectAsk=co=>{let m=false;try{m=v9IsMaster();}catch(e){}if(!m)return;
 const sh=samcBox('<h4>Disconnect Samsara</h4><div class="samc-sub">'+esc(samcName(co))+'</div>'+
  '<p>Fleet Map, truck odometer updates and automatic miles stop for this company. Its key is deleted from the PCS server.</p><p class="samc-note">Miles and odometers that are already stored are not changed.</p>'+
  '<div class="samc-err" id="samcErr" hidden></div><div class="samc-btns"><button type="button" data-a="cancel">Cancel</button><button type="button" class="samc-danger" data-a="go">Disconnect</button></div>');
 const err=sh.querySelector('#samcErr'),b=sh.querySelector('[data-a="go"]');setTimeout(()=>sh.querySelector('[data-a="cancel"]').focus(),30);
 sh.querySelector('[data-a="cancel"]').onclick=()=>{if(!sh.dataset.busy)sh.remove();};
 b.onclick=async()=>{if(sh.dataset.busy)return;sh.dataset.busy='1';b.disabled=true;let by='';try{by=(v9User()||{}).username||activeUser||'';}catch(e){}
  const r=await samcInvoke({op:'key-clear',company:co,by},30000);delete sh.dataset.busy;
  if(r&&r.ok){sh.remove();samcAfter(co);return;}
  b.disabled=false;err.textContent=(r&&r.why)||'Samsara could not be disconnected. Nothing was changed. Try again.';err.hidden=false;};};
{const o=v9ManageRender;
 v9ManageRender=function(){
  let h=o.apply(this,arguments);
  if(!v9IsMaster()||typeof h!=='string')return h;
  let tabs='';const a=h.indexOf('<div class="v9-admin-tabs">'),b=a<0?-1:h.indexOf('</div>',a);
  if(b>=0){const tab='<button class="t-samsara '+(v9AdminView==='samsara'?'current':'')+'" onclick="TMSV9.management(\'samsara\')"><span class="v64-ti"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 21s-6-5.2-6-10a6 6 0 0 1 12 0c0 4.8-6 10-6 10z"/><circle cx="12" cy="11" r="2"/></svg></span>Samsara</button>';
   h=h.slice(0,b)+tab+h.slice(b);tabs=h.slice(a,h.indexOf('</div>',a)+6);}
  if(v9AdminView!=='samsara')return h;
  setTimeout(()=>{try{samcMgmtLoad();}catch(e){}},30);
  return '<div class="v9-manage">'+tabs+'<div class="v9-management-title">Samsara – one account per company</div><div id="samcMgmt" class="samc-mgmt"><div class="samc-empty">Loading…</div></div></div>';
 };}
(()=>{const st=document.createElement('style');st.id='v1121css';st.textContent=
 '.samc-none{display:flex;flex-direction:column;align-items:center;gap:8px;padding:44px 22px;text-align:center;color:#5b6b7f;font:12px Tahoma,Arial,sans-serif}.samc-none svg{color:#94a3b8}.samc-none b{font-size:14px;color:#1f2d3d}.samc-none .samc-ask{color:#7a8797}'+
 '.samc-go,.samc-primary{background:#1f6fd1;border:1px solid #1a5fb4;color:#fff;border-radius:6px;padding:6px 14px;font:600 12px Tahoma,Arial,sans-serif;cursor:pointer}.samc-go{margin-top:8px}.samc-go:hover,.samc-primary:hover{background:#1a5fb4}'+
 '.fm-nc .fm-top,.fm-nc .fm-foot,.fm-nc .fm-ctl,.fm-nc .fm-zoom{display:none!important}.fm-nc .fm-stat{color:#5b6b7f}'+
 '.samc-mgmt{padding:4px 8px;font:12px Tahoma,Arial,sans-serif}.samc-mgmt table{border-collapse:collapse;width:100%;max-width:860px;margin:6px 0 10px}.samc-mgmt th,.samc-mgmt td{text-align:left;padding:8px 10px;border-bottom:1px solid #dde4ec}.samc-mgmt th{font-weight:600;color:#4a5a6c;background:#f3f6fa}'+
 '.samc-act{text-align:right!important;white-space:nowrap}.samc-act button,.samc-btns button,.samc-empty button{border:1px solid #b7c3d1;background:#fff;color:#1f2d3d;border-radius:6px;padding:5px 12px;font:12px Tahoma,Arial,sans-serif;cursor:pointer;margin-left:6px}.samc-act button:hover,.samc-btns button:hover{background:#eef3f9}'+
 '.samc-act button.samc-primary,.samc-btns button.samc-primary{background:#1f6fd1;border-color:#1a5fb4;color:#fff}.samc-act button.samc-primary:hover,.samc-btns button.samc-primary:hover{background:#1a5fb4}.samc-act button.samc-danger,.samc-btns button.samc-danger{color:#b3261e;border-color:#e0a9a5}.samc-act button.samc-danger:hover,.samc-btns button.samc-danger:hover{background:#fdecea}'+
 '.samc-pill{display:inline-flex;align-items:center;gap:6px;padding:2px 10px;border-radius:999px;background:#eef1f5;color:#4a5a6c;font-weight:600}.samc-pill i{width:7px;height:7px;border-radius:50%;background:#94a3b8}.samc-pill.on{background:#e6f5ea;color:#1b6b33}.samc-pill.on i{background:#2e9e4f}'+
 '.samc-mut{color:#66758a}.samc-note{color:#5b6b7f;max-width:860px;line-height:1.45;margin:6px 0}.samc-empty{padding:10px 2px;color:#5b6b7f}'+
 '#samcShade{position:fixed;inset:0;z-index:100000;background:rgba(15,23,42,.38);display:flex;align-items:center;justify-content:center}.samc-box{background:#fff;color:#1f2d3d;border-radius:10px;box-shadow:0 18px 50px rgba(15,23,42,.3);width:min(440px,calc(100vw - 32px));padding:18px 20px;font:12px Tahoma,Arial,sans-serif}.samc-box h4{margin:0;font-size:15px}.samc-sub{color:#5b6b7f;margin:2px 0 12px}.samc-box label{display:block;font-weight:600;margin-bottom:4px}.samc-box input{width:100%;box-sizing:border-box;border:1px solid #b7c3d1;border-radius:6px;padding:7px 9px;font:12px Consolas,monospace}.samc-box input:focus{outline:2px solid #8ab4ee;border-color:#1f6fd1}.samc-err{background:#fdecea;border:1px solid #f1b5b0;color:#8f1d16;border-radius:6px;padding:6px 9px;margin-top:8px}.samc-btns{display:flex;justify-content:flex-end;margin-top:14px}'+
 'body.v14-dark .samc-none{color:#a9b7c8}body.v14-dark .samc-none b{color:#e6edf5}body.v14-dark .samc-mgmt th{background:#1c2633;color:#b6c3d2}body.v14-dark .samc-mgmt th,body.v14-dark .samc-mgmt td{border-color:#2c3a4b}body.v14-dark .samc-act button,body.v14-dark .samc-btns button,body.v14-dark .samc-empty button{background:#1c2633;color:#e6edf5;border-color:#3a4a5e}body.v14-dark .samc-act button.samc-primary,body.v14-dark .samc-btns button.samc-primary{background:#1f6fd1;border-color:#1f6fd1;color:#fff}body.v14-dark .samc-act button.samc-danger,body.v14-dark .samc-btns button.samc-danger{color:#ff9d96;border-color:#7a3b37}body.v14-dark .samc-pill{background:#263241;color:#b6c3d2}body.v14-dark .samc-pill.on{background:#173524;color:#7fdc9c}body.v14-dark .samc-mut,body.v14-dark .samc-note,body.v14-dark .samc-empty,body.v14-dark .samc-sub{color:#a9b7c8}body.v14-dark .samc-box{background:#18212d;color:#e6edf5}body.v14-dark .samc-box input{background:#101822;color:#e6edf5;border-color:#3a4a5e}body.v14-dark .samc-err{background:#3a1a18;border-color:#7a3b37;color:#ffb4ae}';
 document.head.appendChild(st);})();
