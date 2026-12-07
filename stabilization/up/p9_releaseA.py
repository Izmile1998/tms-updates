"""Release A (1.0.963): synchronization stabilization.

Phase 2  explicit deletion intent: a shared list (db:/list:/fuel:) is never deleted because it is missing on this
         computer; attachment entries (media:) are deleted only when they were present earlier in this session and
         at most 3 at once. Invalid whole-list deletes (outbox, queue, server-refused) are quarantined, not retried,
         and the list is recovered from the server's latest version (not an older cached copy); if the server cannot
         be reached, the last received copy is shown, marked as such, and recovery is retried with backoff.
Phase 4  order-aware conflicts: the same field changed on two computers is resolved by WHEN each edit was made,
         using the server's commit time (from the live feed) and this computer's clock corrected against the server.
         Newer edit wins; older offline edits never overwrite newer saved data (they are kept for reference);
         unclear order keeps the saved value. Financial amounts with unclear order and user/company settings go to
         review. Mileage readings: higher reading of the same day wins unless the jump is 10,000+ (kept for review).
Phase 5  conflict choices are confirmed: an item stays "saving your choice" until the server confirms it; failures
         keep it open with the reason; restarts re-check pending choices; double clicks are ignored.
Phase 6  own-update detection uses exact version tokens and a key-order-independent content fingerprint.
Phase 8  failed saves retry with growing delay and jitter (up to 5 minutes) instead of every 5 s / stopping.
Phase 9  plain status texts and a rebuilt Sync details window."""
from p1_sync import rep


def between(s, start, end, new):
    i = s.index(start); assert s.count(start) == 1, start[:60]
    j = s.index(end, i); return s[:i] + new + s[j:]


CORE = r"""/* ===== V963 Release A: core helpers ===== */
const V963M={ctx:null};
cloud.skewS=[];
/* this computer's clock corrected against the server (from the commit times of our own saves) */
function v963Now(){const a=cloud.skewS;if(!a||!a.length)return Date.now();const b=a.slice().sort((x,y)=>x-y);return Date.now()+b[b.length>>1];}
function v963Canon(v){if(v===undefined)return 'null';if(v===null||typeof v!=='object')return JSON.stringify(v);if(Array.isArray(v))return '['+v.map(v963Canon).join(',')+']';return '{'+Object.keys(v).sort().filter(k=>v[k]!==undefined).map(k=>JSON.stringify(k)+':'+v963Canon(v[k])).join(',')+'}';}
function v963Fp(v){const t=v963Canon(v);let h=0x811c9dc5;for(let i=0;i<t.length;i++){h^=t.charCodeAt(i);h=Math.imul(h,0x01000193);}return t.length+':'+(h>>>0).toString(36);}
const V963_FIN=/^(total|amount|amt|rate|price|cost|tax|other|sub|subtotal|parts|labor|fees?|qty|credit|debit|balance|paid|due|charge|rental|deposit|net|gross)$/i;
const V963_MILE=/^(odom|odometer|miles|mileage|mi)$/i;
function v963Num(v){if(typeof v==='number')return v;if(typeof v==='string'&&/^\s*-?[\d,]+(\.\d+)?\s*$/.test(v))return parseFloat(v.replace(/,/g,''));return NaN;}
/* order of my edit vs the saved one: 1 mine newer, -1 saved newer, 0 unclear */
function v963Order(){const c=V963M.ctx;if(!c||!c.editAt||!c.remoteAt)return 0;const m=c.remoteConf?5000:120000;const d=c.editAt-c.remoteAt;return d>m?1:d<-m?-1:0;}
/* one value changed on both sides since the common starting point */
function v963Pick(b,l,r,path,key){
 const po=x=>x&&typeof x==='object'&&!Array.isArray(x);
 if(po(l)&&po(r)){const bb=po(b)?b:{},out=Object.assign({},r);
  for(const k of new Set([...Object.keys(bb),...Object.keys(l),...Object.keys(r)])){const bv=bb[k],lv=l[k],rv=r[k],lc=!v102DeepEqual(lv,bv),rc=!v102DeepEqual(rv,bv);
   if(lc&&!rc){if(lv===undefined)delete out[k];else out[k]=lv;}
   else if(lc&&rc&&!v102DeepEqual(lv,rv)){const p=v963Pick(bv,lv,rv,path.concat(k),key);if(p===undefined)delete out[k];else out[k]=p;}}
  return out;}
 const c=V963M.ctx||(V963M.ctx={out:[]}),leaf=String(path[path.length-1]||''),k0=String(key||'').replace(/^db:/,'');
 const rec=(how,need)=>{(c.out||(c.out=[])).push({path:path.map(String),mine:l,theirs:r,how,need:!!need});};
 if((c.company==='_global'||k0==='users'||k0==='companies')&&/^(users|companies)$/.test(k0)){rec('kept-saved-protected',true);return r;}
 if(V963_MILE.test(leaf)||k0==='mileHist'){const ln=v963Num(l),rn=v963Num(r);
  if(!isNaN(ln)&&!isNaN(rn)){if(Math.abs(ln-rn)<10000){rec(ln>=rn?'mine-higher-reading':'kept-saved-higher-reading',false);return ln>=rn?l:r;}rec('kept-saved-reading-jump',true);return r;}}
 const o=v963Order(),fin=V963_FIN.test(leaf);
 if(o>0){rec('mine-newer',false);return l;}
 if(o<0){rec('kept-saved-newer',false);return r;}
 rec('kept-saved-unclear-order',fin);return r;
}
/* server time of the version the server has now: exact when the live feed told us its commit time */
function v963RemoteAt(id,ua){const tok=v960Ts(ua),c=cloud.commitAt&&cloud.commitAt[id];if(c&&c.tok===tok)return {at:c.ms,conf:true};const ms=Date.parse(ua);return {at:isNaN(ms)?null:ms,conf:false};}
/* after a merge: write every automatic decision to the sync log; keep values that were not used */
function v963Settle(key,company,ctx){
 if(!ctx||!ctx.out||!ctx.out.length)return;
 const by={};for(const d of ctx.out){const id=d.path.length>1?d.path[0]:'(entries)';(by[id]||(by[id]=[])).push(d);}
 for(const [id,ds] of Object.entries(by)){
  const nm=d=>(id==='(entries)'?d.path:d.path.slice(1)).join('.');
  try{cloudSyncLog({key,note:'changed on two computers'+(id!=='(entries)'?' ('+id+')':'')+': '+ds.map(d=>nm(d)+' → '+d.how).join('; ').slice(0,400)});}catch(e){}
  const keep=ds.filter(d=>/^kept-saved/.test(d.how));if(!keep.length)continue;
  const need=keep.some(d=>d.need);
  cloudConflictKeep(key,{id,map:id==='(entries)',fields:keep.map(nm),mine:Object.fromEntries(keep.map(d=>[nm(d),d.mine])),theirs:Object.fromEntries(keep.map(d=>[nm(d),d.theirs])),need,ref:!need,why:keep.map(d=>d.how)},'field');
 }
}
/* ---------- quarantine: operations that must never be sent, kept for diagnosis ---------- */
const V963Q={k:'tms_sync_quarantine_v1',all(){try{return JSON.parse(localStorage.getItem(this.k)||'[]')||[];}catch(e){return (cloud.qMem||[]).slice();}},
 put(L){cloud.qMem=L.slice(-100);try{cloudRawSet.call(localStorage,this.k,JSON.stringify(L.slice(-100)));}catch(e){}}};
function v963Quar(op,why){try{const L=V963Q.all();L.push({at:new Date().toISOString(),user:cloud.me||'',company:op.company||cloud.company,key:op.key,del:!!op.del,why:String(why||''),hadValue:op.value!=null});V963Q.put(L);cloudSyncLog({key:op.key,err:'not sent and set aside: '+why});}catch(e){}}
/* ---------- recover a list that is missing on this computer: latest server version first ---------- */
async function v963Recover(id,key,why){
 const st=cloud.v963rec||(cloud.v963rec={}),r0=st[id];if(r0&&(r0.busy||(r0.ok&&Date.now()-r0.at<15000)))return;
 const n=((r0&&r0.n)||0)+1;st[id]={busy:true,at:Date.now(),n};
 const i=id.indexOf('/'),co=id.slice(0,i);
 try{
  if(!cloud.sb)throw new Error('not connected');
  const r=await cloud.sb.from('kv_store').select('value,updated_at').eq('company',co).eq('key',key).maybeSingle();
  if(r.error)throw r.error;
  if(cloud.company!==co&&co!=='_global'){st[id]={at:Date.now(),n:0};return;}
  if(!r.data){cloudSyncLog({key,note:'missing here and not on the server either; nothing to recover'});st[id]={at:Date.now(),ok:true,n:0};return;}
  const pj=cloud.pending.get(id);
  if(pj&&!pj.del){cloud.base[id]=JSON.stringify(r.data.value);cloudSeen(id,r.data.updated_at);}
  else{cloudApply(co,key,r.data.value,false);cloud.base[id]=JSON.stringify(r.data.value);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,r.data.updated_at);cloud.uiData=true;try{cloudSchedUi();}catch(e){}}
  if(cloud.cacheOnly)delete cloud.cacheOnly[id];
  cloudSyncLog({key,note:'recovered from the server ('+(why||'missing on this computer')+')'});st[id]={at:Date.now(),ok:true,n:0};
 }catch(e){
  const msg=String((e&&e.message)||e);let v=null;try{v=JSON.parse(cloud.base[id]||'null');}catch(x){}
  if(v!=null&&!cloud.pending.has(id)){cloudApply(co,key,v,false);cloud.uiData=true;try{cloudSchedUi();}catch(x){}}
  (cloud.cacheOnly||(cloud.cacheOnly={}))[id]=msg;
  cloudSyncLog({key,err:'could not reach the server to recover this list ('+msg+'); showing the last copy received, will try again'});
  st[id]={at:Date.now(),n};setTimeout(()=>v963Recover(id,key,why),Math.min(300000,5000*Math.pow(3,Math.min(n-1,4)))*(0.8+Math.random()*0.4));
 }
 try{cloudStatusPaint();}catch(x){}
}
"""

RESTORE = r"""function v962Restore(id,key,why,op){
 /* V963: an invalid whole-list delete is set aside (not retried) and the list comes back from the server */
 if(op)v963Quar(op,why||'a request to delete a whole shared list');
 v963Recover(id,key,why);
}
"""

STATUS = r"""/* ---------- V963: status in plain words ---------- */
function v963Counts(){
 const pend=[...cloud.pending.keys()].filter(k=>k.indexOf('/lock:')<0);
 const bad=pend.filter(k=>(cloud.fails[k]||0)>=4);
 const L=V955R.all();const need=L.filter(x=>x.open&&(x.kind==='deleted'||x.need!==false&&!x.ref));const ref=L.filter(x=>x.open&&x.ref);const saving=L.filter(x=>x.state==='pending');
 return {pend,bad,need,ref,saving,cache:Object.keys(cloud.cacheOnly||{})};
}
function cloudStatusPaint(){
 if(!cloud.on)return;
 if(!cloud._v963b&&cloud.company){cloud._v963b=1;try{v963Backlog();}catch(e){}}
 const C=v963Counts(),p=C.pend.length,pl=n=>n+' change'+(n===1?'':'s');
 let t,col='#1a7f37';
 if(cloud.outboxErr&&p){t='☁ Computer storage is full — '+pl(p)+' only in memory, keep the app open';col='#c00';}
 else if(C.bad.length){t='☁ '+pl(C.bad.length)+' could not be saved — click for details';col='#c00';}
 else if(cloud.offline){t='☁ '+(navigator.onLine===false?'No internet connection':'Cannot reach the database')+(p?' — '+pl(p)+(cloud.outboxErr?' not kept on this computer':' kept on this computer, will upload')+'':'');col='#a15c00';}
 else if(p){t='☁ Uploading '+pl(p)+'…';col='#1d5fa8';}
 else if(C.cache.length){t='☁ Showing a saved copy of '+C.cache.length+' list'+(C.cache.length===1?'':'s')+' — reconnecting';col='#a15c00';}
 else if(cloud.outboxErr){t='☁ All changes saved · computer storage is full';col='#a15c00';}
 else if(cloud.live===false){t='☁ All changes saved · reconnecting live updates';col='#1a7f37';}
 else t='☁ All changes saved';
 if(C.saving.length)t+=' · saving '+C.saving.length+' choice'+(C.saving.length===1?'':'s');
 if(C.need.length){t+=' · '+pl(C.need.length)+' need'+(C.need.length===1?'s':'')+' review';if(col==='#1a7f37')col='#a15c00';}
 cloud.reviewN=C.need.length;
 cloudStat(t,col==='#c00');const el=document.getElementById('cloudStat');if(el)el.style.color=col;
 if(document.getElementById('v955Sync'))v963Live();
}
/* V963: Sync details stays live while it is open and sits right above the status it belongs to */
function v963Live(){clearTimeout(cloud._v963lt);cloud._v963lt=setTimeout(()=>{if(document.getElementById('v955Sync'))try{cloudReport(true);}catch(e){}},250);}
function v963Place(o){try{const st=document.getElementById('cloudStat');if(!st)return;const r=st.getBoundingClientRect(),box=o.querySelector('.v955-box');
 o.style.setProperty('justify-content','flex-start','important');o.style.setProperty('align-items','flex-end','important');o.style.setProperty('padding','0','important');
 const w=box?box.offsetWidth:560,left=Math.max(6,Math.min(r.left,window.innerWidth-w-6));
 o.style.setProperty('padding-left',left+'px','important');o.style.setProperty('padding-bottom',Math.max(6,window.innerHeight-r.top+6)+'px','important');}catch(e){}}
const V963NAMES={leaseInv:'Lease invoices',tollInv:'Toll invoices',workorders:'Work orders',drivers:'Drivers',trailers:'Trailers',fleet:'Fleet',mileHist:'Truck mileage history',truckLast:'Truck last positions',trucks:'Trucks',estTpl:'Estimate templates',estList:'Estimates',leaseDisp:'Invoice disputes',colw:'Column widths',uiTheme:'Appearance settings',users:'User accounts',companies:'Company settings',loads:'Loads',citations:'Citations',inspections:'Inspections',expenses:'Expenses',settlements:'Settlements',invoices:'Invoices',vendors:'Vendors',customers:'Customers'};
const V963MOD={workorders:'workorders',leaseInv:'leaseinv',leaseDisp:'leaseinv',drivers:'drivers',trucks:'trucks',fleet:'fleetdb',tollInv:'tollreports'};
function v963Name(key){const k=String(key||'').replace(/^[^/]*\//,'').replace(/^(db|list|fuel|media):/,'');return V963NAMES[k]||k.replace(/([a-z])([A-Z])/g,'$1 $2').replace(/^./,c=>c.toUpperCase());}
/* ---------- Sync details ---------- */
function cloudReport(live){
 if(!cloud._v963b&&cloud.company){cloud._v963b=1;try{v963Backlog();}catch(e){}}
 const old=document.getElementById('v955Sync');let keep=null;
 if(old){keep={open:[...old.querySelectorAll('details')].map(d=>d.className+':'+d.open),top:(old.querySelector('.v955-body')||{}).scrollTop||0};old.remove();}
 else if(live)return;
 const C=v963Counts(),L=V955R.all();
 const fv=v=>{if(v===undefined||v===null||v==='')return '<i>(empty)</i>';const s=typeof v==='string'?v:JSON.stringify(v);return esc(s.length>120?s.slice(0,120)+'…':s);};
 const row=(a,b,st,cl)=>`<div class="v963-row"><i class="v963-dot ${cl||'n'}"></i><div class="v963-lbl"><b>${a}</b><span>${b}</span></div>${st?`<em class="v963-chip ${cl||'n'}">${st}</em>`:''}</div>`;
 const keyOf=id=>String(id).replace(/^[^/]*\//,'');
 const view=id=>{const k=keyOf(id).replace(/^db:/,'');return V963MOD[k]?` <button type="button" data-v963view="${V963MOD[k]}">View</button>`:'';};
 const conn=cloud.offline?row('Database connection',(navigator.onLine===false?'No internet connection.':'The database cannot be reached right now.')+' Changes are kept on this computer and upload by themselves when the connection returns.','Offline','r'):cloud.live===false?row('Database connection','Connected. Live updates are reconnecting; changes from others still arrive with the next check.','Reconnecting','w'):row('Database connection','Connected. Changes from other computers appear by themselves.','Live','g');
 const lastChk=row('Last background check',cloud.v958&&cloud.v958.okAt?new Date(cloud.v958.okAt).toLocaleTimeString():'not yet','',(cloud.v958&&cloud.v958.err&&(!cloud.v958.okAt||cloud.v958.errAt>cloud.v958.okAt))?'w':'');
 const lastOk=row('Last confirmed save',esc(cloud.lastOk||'none yet'),'','');
 const okP=C.pend.filter(k=>!C.bad.includes(k));
 const pend=okP.length?row('Being uploaded',okP.map(k=>esc(v963Name(k))).join(', ')+'. This normally takes a second or two.'+(cloud.offline?' Waiting for the connection.':''),'Uploading','b'):row('Your changes','All confirmed by the database.','Saved','g');
 const bad=C.bad.length?row('Could not be saved',C.bad.map(k=>esc(v963Name(k))+((cloud.errBy&&cloud.errBy[k])?' — '+esc(String(cloud.errBy[k]).slice(0,140)):'')+view(k)).join('<br>')+'<br>Your change is '+(cloud.outboxErr?'<b>only in this window</b> (computer storage is full) — keep the app open':'kept on this computer')+' and is tried again automatically.<br><button type="button" data-v962retry="1">Try again now</button>','Not saved','r'):'';
 const cache=C.cache.length?row('Showing a saved copy',C.cache.map(k=>esc(v963Name(k))).join(', ')+' could not be loaded from the database just now, so the last copy received is shown. It is checked again automatically.','Reconnecting','w'):'';
 const disk=cloud.outboxErr?row('Computer storage',esc(cloud.outboxErr),'Full','r'):row('Computer storage','<span class="v963-est">checking…</span>','OK','g');
 const files=cloud.fileErr?row('Attachments',esc(cloud.fileErr),'Problem','w'):'';
 const held=cloud.heldOther?row('Another sign-in',cloud.heldOther+' unsent change(s) made on this computer by a different user are kept for that user.','Waiting','w'):'';
 const item=c=>{const when=new Date(c.at).toLocaleString(),nm=esc(v963Name(c.key));const sv=c.state==='pending';
  const btns=(a,b)=>sv?`<div class="v955-cv"><b>Saving your choice…</b>${c.err?' Not saved yet: '+esc(c.err)+' <button type="button" data-v963again="${c.n}">Try again</button>':''}</div>`:`<div class="v955-cb"><button type="button" data-v955="${c.n}" data-how="mine">${a}</button><button type="button" data-v955="${c.n}" data-how="theirs">${b}</button></div>`;
  if(c.kind==='deleted')return `<div class="v955-c"><div class="v955-ch"><b>${nm} ${esc(c.id)}</b> was deleted on another computer while you had changes to it<span>${esc(when)}</span></div><div class="v955-cv">Your copy is kept here. Put it back only if it should exist again.</div>${btns('Put my copy back','Leave it deleted')}</div>`;
  const fl=(c.fields||[]).map(f=>`<tr><td>${esc(f)}</td><td>${fv(c.theirs&&c.theirs[f])}</td><td>${fv(c.mine&&c.mine[f])}</td></tr>`).join('');
  const why=c.ref?'Your change was older than the saved one (or the order was unclear), so the saved value stays. Your value is kept here in case it is needed.':'This needs a person: the order of the two changes could not be established'+(/protected/.test((c.why||[]).join())?' (user and company settings are never changed automatically)':'')+'.';
  return `<div class="v955-c"><div class="v955-ch"><b>${nm} ${c.map?'':esc(c.id)}</b> was changed on two computers<span>${esc(when)}</span></div><div class="v955-cv">${why}</div><table class="v955-t"><tr><th>Item</th><th>Saved in the database</th><th>Your change</th></tr>${fl}</table>${btns('Use my change','Keep what is saved')}</div>`;};
 const needI=L.filter(x=>x.open&&!x.ref||x.state==='pending'),refI=L.filter(x=>x.open&&x.ref&&x.state!=='pending');
 const Q=V963Q.all(),log=(()=>{try{return JSON.parse(localStorage.getItem('tms_sync_log_'+(cloud.company||''))||'[]').slice(0,15);}catch(e){return [];}})();
 const tech=`<details class="v963-tech"><summary>Technical details (for administrators)</summary><div class="v963-tt">
  <div><b>Waiting:</b> ${C.pend.map(esc).join(', ')||'none'}</div><div><b>Set aside (not sent):</b> ${Q.length?Q.slice(-10).map(q=>esc(q.at.slice(0,16)+' '+q.key+' — '+q.why)).join('<br>'):'none'}</div>
  <div><b>Clock correction:</b> ${cloud.skewS&&cloud.skewS.length?Math.round(v963Now()-Date.now())+' ms ('+cloud.skewS.length+' samples)':'not measured yet'}</div>
  <div><b>Recent sync log:</b><br>${log.map(x=>esc((x.ts||'').slice(11,19)+' '+(x.key||'')+' '+(x.err||x.note||''))).join('<br>')}</div></div></details>`;
 const o=document.createElement('div');o.className='dd-ov v955-ov';o.id='v955Sync';
 const stEl=document.getElementById('cloudStat'),sum=stEl?stEl.textContent.replace(/^☁\s*/,'').replace(/ — click for details$/,''):'',sumCol=stEl?stEl.style.color:'';
 o.innerHTML=`<div class="dd-box v955-box v963-sd"><div class="v963-hd"><div><b>Sync details</b><span style="color:${sumCol}">${esc(sum)}</span></div><button type="button" class="dd-x v963-x" title="Close">✕</button></div><div class="v955-body v963-body">
  <div class="v963-grp">${conn}${bad}${pend}${cache}</div>
  <div class="v963-grp v963-2c">${lastChk}${lastOk}${disk}${files}${held}</div>
  <div class="v963-sec">Changes that need you <em>${C.need.length||'none'}</em></div>${needI.map(item).join('')||'<div class="v963-none">Nothing needs you — changes made on two computers are combined automatically.</div>'}
  ${refI.length?`<details class="v963-ref"><summary>Kept for reference (${refI.length}) · no action needed</summary>${refI.map(item).join('')}</details>`:''}
  ${tech}</div>
  <div class="v963-ft"><span>PCS TMS ${esc(typeof APP_BUILD!=='undefined'?APP_BUILD:'')} · ${esc(cloud.company||'')}</span><button type="button" class="v963-btn" data-v963copy="1" title="Copies the status and this computer's recent sync log (no record contents) so you can send it">Copy diagnostics</button></div></div>`;
 o.querySelector('.dd-x').onclick=()=>o.remove();
 o.querySelectorAll('[data-v955]').forEach(b=>b.addEventListener('click',()=>{b.disabled=true;try{v955Resolve(b.dataset.v955,b.dataset.how);}catch(e){console.warn(e);}if(document.getElementById('v955Sync'))cloudReport();}));
 o.querySelectorAll('[data-v963again]').forEach(b=>b.addEventListener('click',()=>{try{cloud.fails={};cloudFlushNow();v963ResCheckAll();}catch(e){}setTimeout(()=>{if(document.getElementById('v955Sync'))cloudReport();},1500);}));
 o.querySelectorAll('[data-v963view]').forEach(b=>b.addEventListener('click',()=>{try{const m=b.dataset.v963view;if(typeof setRibbon==='function')setRibbon('fleet');mdiOpen(m);o.remove();}catch(e){}}));
 const rt=o.querySelector('[data-v962retry]');if(rt)rt.addEventListener('click',()=>{cloud.fails={};cloud.failN=0;try{cloudFlushNow();}catch(e){try{cloudFlush();}catch(x){}}setTimeout(()=>{if(document.getElementById('v955Sync'))cloudReport();},1500);});
 const cp=o.querySelector('[data-v963copy]');if(cp)cp.addEventListener('click',()=>{const d={build:typeof APP_BUILD!=='undefined'?APP_BUILD:'',company:cloud.company,at:new Date().toISOString(),live:cloud.live,offline:!!cloud.offline,waiting:C.pend.map(keyOf),failed:C.bad.map(k=>({key:keyOf(k),tries:cloud.fails[k],error:String((cloud.errBy||{})[k]||'').slice(0,200)})),savedCopyOnly:C.cache.map(keyOf),needReview:C.need.length,keptForReference:C.ref.length,setAside:Q.length,storage:cloud.outboxErr||'ok',lastCheck:cloud.v958&&cloud.v958.okAt,lastSave:cloud.lastOk,clockMs:Math.round(v963Now()-Date.now()),recentSyncLog:(()=>{try{return JSON.parse(localStorage.getItem('tms_sync_log_'+(cloud.company||''))||'[]').slice(0,60).map(x=>({t:x.ts,list:x.key,n:x.localN,err:x.err?String(x.err).slice(0,160):undefined,note:x.note?String(x.note).slice(0,160):undefined}));}catch(e){return [];}})()};
  const txt=JSON.stringify(d,null,1);try{navigator.clipboard.writeText(txt).then(()=>{cp.textContent='Copied ✓';setTimeout(()=>{cp.textContent='Copy diagnostics';},1800);},()=>{prompt('Copy this:',txt);});}catch(e){prompt('Copy this:',txt);}});
 document.body.appendChild(o);v963Place(o);
 if(keep){o.querySelectorAll('details').forEach(d=>{if(keep.open.includes(d.className+':true'))d.open=true;});const b=o.querySelector('.v955-body');if(b)b.scrollTop=keep.top;}
 clearInterval(cloud._v963iv);cloud._v963iv=setInterval(()=>{if(!document.getElementById('v955Sync')){clearInterval(cloud._v963iv);return;}if(!o.matches(':hover'))v963Live();},5000);
 try{if(navigator.storage&&navigator.storage.estimate)navigator.storage.estimate().then(e=>{const el=o.querySelector('.v963-est');if(el&&e&&e.quota)el.textContent=Math.round((e.usage||0)/1048576)+' MB used of about '+Math.round(e.quota/1048576)+' MB available to the app.';});}catch(e){}
}
"""

RESOLVE = r"""function v963SetPath(o,path,v){let x=o;for(let i=0;i<path.length-1;i++){if(!x[path[i]]||typeof x[path[i]]!=='object')x[path[i]]={};x=x[path[i]];}if(v===undefined)delete x[path[path.length-1]];else x[path[path.length-1]]=v;}
function v963GetPath(o,path){let x=o;for(const p of path){if(x==null)return undefined;x=x[p];}return x;}
function v963ItemId(c){const co=/^(users|companies)$/.test(c.key)?'_global':(c.company||cloud.company);return co+'/'+c.key;}
/* V963: a choice is only marked done after the database confirms it */
function v955Resolve(n,how){
 const L=V955R.all(),c=L.find(x=>x.n===n);if(!c||c.state==='pending'||!c.open)return;
 if(how==='mine'){
  if(c.kind==='deleted'&&c.line){
   const inv=(Array.isArray(db.leaseInv)?db.leaseInv:[]).find(x=>x&&x.id===c.line.inv);if(!inv){v13Notice('That invoice no longer exists, so the charge cannot be put back. Its details are still listed here.','Sync details');return;}
   if(!Array.isArray(inv.lines))inv.lines=[];v960StampInv(inv);if(!v960LineKeys(inv.lines).includes(c.line.lid)){const rec=JSON.parse(JSON.stringify(c.record));if(!rec.lid)rec.lid=c.line.lid;inv.lines.push(rec);}}
  else if(c.kind==='deleted'){const arr=v955Arr(c.key);if(!arr){v13Notice('This kind of record cannot be put back from here.','Sync details');return;}
   if(!v955Find(arr,c.id))arr.push(c.record);}
  else if(c.map){const m=/^db:(.+)$/.exec(c.key);const o=m&&db[m[1]];if(!o||typeof o!=='object'){v13Notice('This setting cannot be changed from here.','Sync details');return;}for(const f of c.fields)v963SetPath(o,f.split('.'),c.mine[f]);}
  else{const arr=v955Arr(c.key),r=arr&&v955Find(arr,c.id);if(!r){v13Notice(arr?'That record no longer exists.':'This kind of record cannot be changed from here; the values are listed so you can enter them yourself.','Sync details');return;}for(const f of c.fields)v963SetPath(r,f.split('.'),c.mine[f]);}
  c.state='pending';c.choice='mine';c.err='';c.pendAt=new Date().toISOString();V955R.put(L);
  save();try{cloudFlushNow();}catch(e){}
  setTimeout(()=>v963ResCheck(n),1500);
 }else{c.state='pending';c.choice='theirs';c.err='';c.pendAt=new Date().toISOString();V955R.put(L);v963ResCheck(n);}
 try{cloudStatusPaint();}catch(e){}
}
/* is the choice now true in the database? */
async function v963ResCheck(n){
 const L0=V955R.all(),c0=L0.find(x=>x.n===n);if(!c0||c0.state!=='pending')return;
 const id=v963ItemId(c0),i=id.indexOf('/');
 if(c0.choice==='mine'&&cloud.pending.has(id)){const f=cloud.fails[id]||0;if(f){const L=V955R.all(),c=L.find(x=>x.n===n);if(c){c.err=String((cloud.errBy||{})[id]||cloud.lastErr||'the save did not go through');V955R.put(L);}}setTimeout(()=>v963ResCheck(n),4000);return;}
 let v,ok=false,err='';
 try{const r=await cloud.sb.from('kv_store').select('value').eq('company',id.slice(0,i)).eq('key',id.slice(i+1)).maybeSingle();if(r.error)throw r.error;v=r.data?r.data.value:undefined;ok=true;}catch(e){err=String((e&&e.message)||e);}
 const L=V955R.all(),c=L.find(x=>x.n===n);if(!c||c.state!=='pending')return;
 if(!ok){c.err='could not check with the database ('+err+')';V955R.put(L);setTimeout(()=>v963ResCheck(n),8000);try{cloudStatusPaint();}catch(e){}return;}
 const find=()=>{if(!Array.isArray(v))return null;if(c.line){const inv=v.find(x=>x&&x.id===c.line.inv);if(!inv)return null;return (v960LineKeys(inv.lines||[]).includes(c.line.lid))?inv:null;}const f=cloudKeyFn(v)||(x=>x.id);return v.find(x=>x&&String(f(x))===String(c.id))||null;};
 let done=false,note='';
 if(c.kind==='deleted'){const there=!!find();if(c.choice==='mine'){done=there;note=there?'put back':'';}else{done=true;note=there?'someone else put it back':'left deleted';}}
 else if(c.choice==='theirs'){done=true;note='kept what is saved';}
 else{const rec=c.map?v:find();done=!!rec&&c.fields.every(f=>v102DeepEqual(v963GetPath(rec,f.split('.')),c.mine[f]));note=done?'your change is saved':'';}
 if(done){c.state='done';c.open=false;c.done=c.choice;c.doneAt=new Date().toISOString();c.note=note;c.err='';}
 else{c.state='';c.err='Not saved: the database has a different value now (it may have been changed again). Choose again if needed.';}
 V955R.put(L);try{cloudSyncLog({key:c.key,note:'review choice "'+c.choice+'": '+(done?'confirmed ('+note+')':'not confirmed')});}catch(e){}
 cloud.reviewN=null;try{cloudStatusPaint();}catch(e){}if(document.getElementById('v955Sync'))try{cloudReport();}catch(e){}
}
function v963ResCheckAll(){try{for(const c of V955R.all())if(c.state==='pending')v963ResCheck(c.n);}catch(e){}}
/* items from earlier versions: background readings are closed (kept in the audit), everything else is kept */
function v963Backlog(){try{const L=V955R.all();let a=0,b=0;
 for(const c of L){if(c.kind!=='field'||c.bk963)continue;c.bk963=1;
  const bg=/^db:(mileHist|truckLast)$/.test(c.key)||(c.key==='trucks'&&(c.fields||[]).every(f=>V963_MILE.test(f)));
  if(bg){if(c.open||c.done==='auto'){c.open=false;c.done='auto-background';c.doneAt=c.doneAt||new Date().toISOString();a++;}continue;}
  if(c.done==='auto'){c.open=true;c.done='';c.ref=!(c.fields||[]).some(f=>V963_FIN.test(f));c.need=!c.ref;b++;}
  else if(c.open&&c.need===undefined){c.ref=!(c.fields||[]).some(f=>V963_FIN.test(f));c.need=!c.ref;}
 }
 V955R.put(L);if(a||b)cloudSyncLog({key:'(review)',note:a+' background reading item(s) closed (readings are kept on the server); '+b+' earlier item(s) kept for reference or review'});}catch(e){}}
"""


def patch(s):
    # mock-free: helpers next to the other merge helpers
    s = rep(s, "function cloudMerge(base,local,remote,key){", CORE + "function cloudMerge(base,local,remote,key){")
    s = between(s, "function v962Restore(id,key,why){", "/* same field changed on two computers: newest save wins; objects are combined key by key */", RESTORE)
    # order-aware picks
    s = rep(s, "const p=v962Pick(bf,lf,rf);if(p===undefined)delete merged[fld];else merged[fld]=p;touched.push(fld);}\n    }\n    if(touched.length)v962AutoLog(key,k,touched);",
               "const p=v963Pick(bf,lf,rf,[String(k),fld],key);if(p===undefined)delete merged[fld];else merged[fld]=p;touched.push(fld);}\n    }")
    s = rep(s, "const p=v962Pick(bv,lv,rv);if(p===undefined)delete out[k];else out[k]=p;touched.push(k);}\n }\n if(touched.length)v962AutoLog(key,'(entries)',touched);",
               "const p=v963Pick(bv,lv,rv,[k],key);if(p===undefined)delete out[k];else out[k]=p;touched.push(k);}\n }")
    s = rep(s, "    if(!v102DeepEqual(lf,bf)&&v102DeepEqual(rf,bf))merged[fld]=v[fld];\n   }\n   res.set(k,merged);",
               "    if(!v102DeepEqual(lf,bf)&&v102DeepEqual(rf,bf))merged[fld]=v[fld];\n"
               "    else if(!v102DeepEqual(lf,bf)&&!v102DeepEqual(rf,bf)&&!v102DeepEqual(lf,rf)){/* V963: same charge field changed on both */const p=v963Pick(bf,lf,rf,[String(invId||'')+' charge '+String(v&&v.unit||''),fld],'db:leaseInv');if(p===undefined)delete merged[fld];else merged[fld]=p;}\n   }\n   res.set(k,merged);")
    # merge context in the save loop (time of my edit vs time of the saved version), decisions settled once saved
    s = rep(s, "   let merged=it.value,done=false,renumbered=[],conflicted=[],remoteN=null,delConf=[];\n   for(let attempt=0;attempt<6&&!done;attempt++){delConf=[];",
               "   let merged=it.value,done=false,renumbered=[],conflicted=[],remoteN=null,delConf=[],mctx=null;\n   for(let attempt=0;attempt<6&&!done;attempt++){delConf=[];")
    s = rep(s, "    const remote=cur.data?cur.data.value:null;merged=it.value;remoteN=Array.isArray(remote)?remote.length:null;",
               "    const remote=cur.data?cur.data.value:null;merged=it.value;remoteN=Array.isArray(remote)?remote.length:null;\n"
               "    {const ra=cur.data?v963RemoteAt(id,cur.data.updated_at):{at:null,conf:false};mctx=V963M.ctx={key:it.key,company:it.company,editAt:it.t||null,remoteAt:ra.at,remoteConf:ra.conf,out:[]};}")
    s = rep(s, "    if(remote!=null&&JSON.stringify(merged).indexOf('\"remote\":1')>=0)merged=v54Rehydrate(merged,remote);",
               "    V963M.ctx=null;\n    if(remote!=null&&JSON.stringify(merged).indexOf('\"remote\":1')>=0)merged=v54Rehydrate(merged,remote);")
    s = rep(s, "const row={company:it.company,key:it.key,value:merged,updated_by:cloud.me,updated_at:new Date().toISOString()};cloudMine(id,row.updated_at,merged);",
               "const row={company:it.company,key:it.key,value:merged,updated_by:cloud.me,updated_at:new Date(v963Now()).toISOString()};cloudMine(id,row.updated_at,merged);")
    s = rep(s, "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);delete cloud.fails[id];if(cloud.errBy)delete cloud.errBy[id];",
               "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);delete cloud.fails[id];if(cloud.errBy)delete cloud.errBy[id];cloud.failN=0;\n"
               "   try{v963Settle(it.key,it.company,mctx);}catch(e){}try{for(const c of V955R.all())if(c.state==='pending'&&v963ItemId(c)===id)setTimeout(()=>v963ResCheck(c.n),300);}catch(e){}")
    # time of each local change (server-corrected), kept with the queued change
    s = rep(s, "  cloud.pending.set(id,it);\n }\n /* keys that disappeared from an object-valued record (e.g. a unit's files) are deleted in the cloud too */",
               "  it.t=v963Now();cloud.pending.set(id,it);\n }\n /* keys that disappeared from an object-valued record (e.g. a unit's files) are deleted in the cloud too */")
    # explicit deletion intent for keys that disappear from a stored record
    s = rep(s, "  const pre=cpre,now=new Set(items.map(x=>x.key));\n  for(const bid of Object.keys(cloud.base)){const sl=bid.indexOf('/');if(bid.slice(0,sl)!==cloud.company)continue;const kk=bid.slice(sl+1);if(kk.indexOf(pre)===0&&!now.has(kk)&&pre==='db:'){v962Restore(bid,kk);continue;}if(kk.indexOf(pre)===0&&!now.has(kk)){cloud.pending.set(bid,{company:cloud.company,key:kk,value:null,isLock:true,del:true});lockHit=true;delete cloud.base[bid];}}",
               "  const pre=cpre,now=new Set(items.map(x=>x.key));const prev=(cloud.lsPrev||{})[lsKey],gone=[];\n"
               "  /* V963: only an entry that was in this stored record right before this save, and is not now, counts as a deletion */\n"
               "  for(const bid of Object.keys(cloud.base)){const sl=bid.indexOf('/');if(bid.slice(0,sl)!==cloud.company)continue;const kk=bid.slice(sl+1);if(kk.indexOf(pre)!==0||now.has(kk))continue;\n"
               "   if(pre==='db:'){v963Recover(bid,kk,'this list was missing on this computer');continue;}\n"
               "   if(!prev||!prev.has(kk)){v963Recover(bid,kk,'missing on this computer, not removed by anyone here');continue;}\n"
               "   gone.push([bid,kk]);}\n"
               "  if(gone.length>3){for(const [bid,kk] of gone){v963Quar({company:cloud.company,key:kk,del:true},gone.length+' entries vanished at once');v963Recover(bid,kk,'many entries vanished at once');}}\n"
               "  else for(const [bid,kk] of gone){cloud.pending.set(bid,{company:cloud.company,key:kk,value:null,isLock:true,del:true,t:v963Now()});lockHit=true;delete cloud.base[bid];}\n"
               "  if(cloud.lsPrev)delete cloud.lsPrev[lsKey];")
    # outbox from earlier versions: whole-list deletes are set aside, never applied or sent
    s = rep(s, "  if(it.del){cloud.pending.set(id,it);try{cloudApply(it.company,it.key,null,true);}catch(e){}n++;continue;}",
               "  if(it.del&&/^(db|list|fuel):/.test(String(it.key||''))){v962Restore(id,it.key,'a waiting request (from before an update) to delete a whole shared list',it);continue;}\n"
               "  if(it.del){cloud.pending.set(id,it);try{cloudApply(it.company,it.key,null,true);}catch(e){}n++;continue;}")
    s = rep(s, "   if(it.isLock&&it.del&&/^db:/.test(String(it.key))){/* V962: a whole db: list is never deleted from here (e.g. waiting since an earlier session) */cloud.pending.delete(id);delete cloud.fails[id];v962Restore(id,it.key,'a waiting request to delete this whole list was dropped');continue;}",
               "   if(it.isLock&&it.del&&/^(db|list|fuel):/.test(String(it.key))){/* V963: a whole shared list is never deleted from here */cloud.pending.delete(id);delete cloud.fails[id];v962Restore(id,it.key,'a waiting request to delete this whole list',it);continue;}")
    s = rep(s, "v962Restore(id,it.key,'the server refused to delete it');", "v962Restore(id,it.key,'the server refused to delete it',it);")
    # session snapshot of the keys in each stored record, taken when the company data is loaded
    s = rep(s, " cloudRestoreOutbox();\n}",
               ""
               " cloudRestoreOutbox();\n try{setTimeout(v963ResCheckAll,3000);}catch(e){}\n}")
    # retry: growing delay with jitter, never stops for good
    s = rep(s, "  }catch(err){cloud.lastErr=(err&&err.message)||String(err);(cloud.errBy||(cloud.errBy={}))[id]=cloud.lastErr;",
               "  }catch(err){V963M.ctx=null;cloud.lastErr=(err&&err.message)||String(err);(cloud.errBy||(cloud.errBy={}))[id]=cloud.lastErr;")
    s = rep(s, "   cloud.fails[id]=(cloud.fails[id]||0)+1;if(cloud.fails[id]<4)failed=true;",
               "   cloud.fails[id]=(cloud.fails[id]||0)+1;failed=true;")
    s = rep(s, " if(failed){clearTimeout(cloud.retry);cloud.retry=setTimeout(cloudFlush,5000);}",
               " if(failed){cloud.failN=(cloud.failN||0)+1;clearTimeout(cloud.retry);cloud.retry=setTimeout(cloudFlush,Math.min(300000,5000*Math.pow(2,Math.min(cloud.failN-1,6)))*(0.8+Math.random()*0.4));}")
    # exact own-save recognition and server clock from the live feed
    s = rep(s, "function cloudMine(id,at,v){const m=cloud.mine||(cloud.mine={});const L=m[id]||(m[id]=[]);L.push({t:Date.parse(at),f:cloudFp(v),w:Date.now()});",
               "function cloudMine(id,at,v){const m=cloud.mine||(cloud.mine={});const L=m[id]||(m[id]=[]);L.push({t:v960Ts(at),f:v963Fp(v),w:Date.now()});")
    s = rep(s, "function cloudIsMine(id,row){const L=cloud.mine&&cloud.mine[id];if(!L||!L.length||row.updated_by!==cloud.me)return false;const t=Date.parse(row.updated_at);if(!isNaN(t)&&L.some(x=>x.t===t))return true;const f=cloudFp(row.value);return L.some(x=>x.f===f);}",
               "function cloudIsMine(id,row){const L=cloud.mine&&cloud.mine[id];if(!L||!L.length||row.updated_by!==cloud.me)return null;const t=v960Ts(row.updated_at),f=v963Fp(row.value);return L.find(x=>x.t===t&&x.f===f)||null;}")
    s = rep(s, " if(p.eventType!=='DELETE'&&cloudIsMine(row.company+'/'+row.key,row)){cloudSeen(row.company+'/'+row.key,row.updated_at);return;}",
               " if(p.commit_timestamp){const ms=Date.parse(p.commit_timestamp);if(!isNaN(ms)&&p.eventType!=='DELETE')(cloud.commitAt||(cloud.commitAt={}))[row.company+'/'+row.key]={tok:v960Ts(row.updated_at),ms};}\n"
               " if(p.eventType!=='DELETE'){const mi=cloudIsMine(row.company+'/'+row.key,row);if(mi){if(p.commit_timestamp&&!mi.sk){mi.sk=1;const ms=Date.parse(p.commit_timestamp);if(!isNaN(ms)){cloud.skewS.push(ms-(mi.w+Date.now())/2);if(cloud.skewS.length>15)cloud.skewS.shift();}}cloudSeen(row.company+'/'+row.key,row.updated_at);return;}}")
    # review list kept in memory as well when storage is full
    s = rep(s, " all(){try{return JSON.parse(localStorage.getItem(this.k())||'[]')||[];}catch(e){return [];}},\n put(L){try{cloudRawSet.call(localStorage,this.k(),JSON.stringify(L.slice(-200)));}catch(e){}cloud.reviewN=L.filter(x=>x.open).length;}};",
               " all(){if(cloud.revMem&&cloud.revMemK===this.k())return JSON.parse(JSON.stringify(cloud.revMem));try{return JSON.parse(localStorage.getItem(this.k())||'[]')||[];}catch(e){return [];}},\n"
               " put(L){L=L.slice(-200);try{cloudRawSet.call(localStorage,this.k(),JSON.stringify(L));cloud.revMem=null;}catch(e){cloud.revMem=JSON.parse(JSON.stringify(L));cloud.revMemK=this.k();cloud.outboxErr=cloud.outboxErr||'This computer\\'s storage is full; items to review are kept in this window only.';}cloud.reviewN=null;}};")
    s = rep(s, "record:kind==='deleted'?ev.record:null,line:ev.line||null,open:true});",
               "record:kind==='deleted'?ev.record:null,line:ev.line||null,need:kind==='deleted'?true:ev.need!==false,ref:!!ev.ref,why:ev.why||null,company:cloud.company,open:true});")
    # status, Sync details, choices
    # changes restored after a restart: same order-aware rules, using the edit time saved with them
    s = rep(s, "  if(it.b!=null&&cloud.base[id]!=null){try{v=cloudRebase(JSON.parse(it.b),it.value,JSON.parse(cloud.base[id]),it.key);}catch(e){v=it.value;}}",
               "  if(it.b!=null&&cloud.base[id]!=null){const tk=cloud.seenUa&&cloud.seenUa[id],cm=cloud.commitAt&&cloud.commitAt[id];const ctx=V963M.ctx={key:it.key,company:it.company,editAt:it.t||null,remoteAt:cm&&cm.tok===tk?cm.ms:(tk&&!/^x/.test(tk)?parseFloat(tk)*1000:null),remoteConf:!!(cm&&cm.tok===tk),out:[]};"
               "try{v=cloudRebase(JSON.parse(it.b),it.value,JSON.parse(cloud.base[id]),it.key);}catch(e){v=it.value;}V963M.ctx=null;try{v963Settle(it.key,it.company,ctx);}catch(e){}}")
    # a newer edit made here while the previous one was being saved is newer by definition
    s = rep(s, "try{const rb=cloudMerge(it.value,nx.value,merged,it.key);",
               "try{V963M.ctx={key:it.key,company:it.company,editAt:2,remoteAt:1,remoteConf:true,out:[]};const rb=cloudMerge(it.value,nx.value,merged,it.key);V963M.ctx=null;")
    s = s.replace(".v955-r em.g{color:#20764b}", ".v955-r em.g{color:#20764b}.v955-r em.b{color:#1d5fa8}.v963-sd{width:min(440px,94vw)!important;max-height:min(560px,78vh)!important;border-radius:10px!important;box-shadow:0 10px 32px rgba(15,25,40,.22)!important;border:1px solid #d8dee7!important;overflow:hidden;display:flex;flex-direction:column;font:12px/1.35 'Segoe UI',Tahoma,Arial,sans-serif}.v963-hd{display:flex;align-items:center;justify-content:space-between;padding:9px 12px;border-bottom:1px solid #e6eaf0;background:#f7f9fc}.v963-hd b{display:block;font-size:13px;color:#1f2a37}.v963-hd span{font-size:11.5px;font-weight:600}.v963-x{border:0;background:transparent;font-size:13px;color:#6b7686;cursor:pointer;width:24px;height:24px;border-radius:6px}.v963-x:hover{background:#e9edf3;color:#1f2a37}.v963-body{padding:6px 10px 8px!important;overflow:auto}.v963-grp{border:1px solid #e8ecf2;border-radius:8px;margin:6px 0;background:#fff}.v963-grp:empty{display:none}.v963-2c{display:grid;grid-template-columns:1fr 1fr}.v963-2c .v963-row{border-bottom:0}.v963-row{display:flex;align-items:flex-start;gap:8px;padding:6px 9px;border-bottom:1px solid #f0f2f6}.v963-grp .v963-row:last-child{border-bottom:0}.v963-lbl{flex:1;min-width:0}.v963-lbl b{display:block;font-size:11.5px;color:#2b3645;font-weight:600}.v963-lbl span{display:block;color:#6b7686;font-size:11px}.v963-dot{width:7px;height:7px;border-radius:50%;margin-top:5px;flex:none;background:#b8c0cc}.v963-dot.g{background:#22a06b}.v963-dot.w{background:#d98a00}.v963-dot.r{background:#d1352b}.v963-dot.b{background:#2f6fd0}.v963-chip{font-style:normal;font-size:10.5px;font-weight:600;padding:1px 7px;border-radius:10px;white-space:nowrap;background:#eef1f5;color:#4b5563}.v963-chip.g{background:#e3f4ec;color:#1a7f50}.v963-chip.w{background:#fdf1dc;color:#925500}.v963-chip.r{background:#fde7e5;color:#b42318}.v963-chip.b{background:#e5eefb;color:#1d5fa8}.v963-sec{display:flex;justify-content:space-between;margin:8px 2px 4px;font-weight:600;color:#2b3645}.v963-sec em{font-style:normal;color:#6b7686;font-weight:500}.v963-none{color:#6b7686;padding:2px 2px 4px}.v963-ft{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 12px;border-top:1px solid #e6eaf0;background:#f7f9fc;color:#7a8594;font-size:11px}.v963-btn,.v963-sd .v955-cb button,.v963-sd .v963-lbl button{font:600 11.5px 'Segoe UI',Tahoma,Arial,sans-serif;padding:4px 11px;border-radius:6px;border:1px solid #c9d1dc;background:#fff;color:#24324a;cursor:pointer}.v963-btn:hover,.v963-sd .v955-cb button:hover,.v963-sd .v963-lbl button:hover{background:#f0f4fa;border-color:#9fb0c6}.v963-sd .v955-cb button[data-how=mine]{background:#2f6fd0;border-color:#2f6fd0;color:#fff}.v963-sd .v955-cb button[data-how=mine]:hover{background:#285fb3}.v963-sd .v955-ch{display:flex;flex-wrap:wrap;gap:2px 6px;align-items:baseline}.v963-sd .v955-ch span{margin-left:auto;color:#8a94a3;font-size:10.5px}.v963-sd .v955-cv{color:#4b5563;margin:3px 0}.v963-sd [data-v962retry]{background:#2f6fd0!important;border-color:#2f6fd0!important;color:#fff!important;margin-top:4px}.v963-sd .v955-c{border:1px solid #e8ecf2;border-radius:8px;padding:7px 9px;margin:6px 0;background:#fff}.v963-ref,.v963-tech{margin:6px 0;font-size:12px}.v963-ref>summary,.v963-tech>summary{cursor:pointer;color:#445}.v963-tt{padding:4px 8px;line-height:1.45;color:#333;max-height:220px;overflow:auto}.v955-cv b{color:#1d5fa8}", 1)
    s = between(s, "/* ---------- truthful status ---------- */", "/* ---------- open work order forms ---------- */", STATUS)
    s = between(s, "function v955Resolve(n,how){", "/* ---------- V963: status in plain words ---------- */", RESOLVE)
    s = rep(s, "function v962CloseFieldItems(){", "function v962CloseFieldItems(){return;/* V963: replaced by v963Backlog (content-aware) */")
    # the keys of a files record right before it is overwritten: a deletion is "was there just before, not now"
    s = rep(s, "Storage.prototype.setItem=function(k,v){cloudRawSet.call(this,k,v);if(this===localStorage)try{cloudNote(String(k),String(v));}catch(e){}};",
               "Storage.prototype.setItem=function(k,v){if(this===localStorage&&cloud.on&&/_equipment_media_v16$/.test(String(k)))try{const o=JSON.parse(localStorage.getItem(k)||'null');(cloud.lsPrev||(cloud.lsPrev={}))[String(k)]=new Set(o&&typeof o==='object'&&!Array.isArray(o)?Object.keys(o).map(x=>'media:'+x):[]);}catch(e){(cloud.lsPrev||(cloud.lsPrev={}))[String(k)]=new Set();}"
               "cloudRawSet.call(this,k,v);if(this===localStorage)try{cloudNote(String(k),String(v));}catch(e){}};")
    # clicking the status opens Sync details, clicking it again closes it
    s = rep(s, "document.addEventListener('click',e=>{if(e.target&&e.target.id==='cloudStat')cloudReport();});",
               "document.addEventListener('click',e=>{if(e.target&&e.target.id==='cloudStat'){const o=document.getElementById('v955Sync');if(o)o.remove();else cloudReport();}});")
    return s
