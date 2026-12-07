/* ===== V955: data-safety layer for the cloud sync =====
   1) settings that are maps of independent entries (per user, per unit, per week) are merged entry by entry
   2) a change that loses a same-field race, or an edit to a record someone else deleted, is kept for review
      on this computer (Sync details) instead of disappearing
   3) the status shows what is really going on (waiting, offline, busy, files, review) and never says
      "Synced" while changes are still waiting
   4) an open work order form keeps your typing, tells you when the record changed or was deleted on
      another computer, and Save writes only the fields you changed (asks when both of you changed one)
   5) two computers opening the same work order at the same moment: the one that loses is told and set
      to read-only (or warned, if it already has unsaved changes) */
const V955_MAP_KEYS=/^db:(uiTheme|cardHide|training|ptiAuto|truckLast|mileHist|ownSnap|colw)$/;
function cloudIsMapKey(k){return V955_MAP_KEYS.test(String(k||''));}
function cloudMergeMap(base,local,remote,key){
 if(!local||typeof local!=='object'||Array.isArray(local))return local;
 if(!remote||typeof remote!=='object'||Array.isArray(remote))return local;
 const b=(base&&typeof base==='object'&&!Array.isArray(base))?base:{};
 const out=Object.assign({},remote),touched=[],mine={},theirs={};
 for(const k of new Set([...Object.keys(b),...Object.keys(local),...Object.keys(remote)])){
  const bv=b[k],lv=local[k],rv=remote[k],lc=!v102DeepEqual(lv,bv),rc=!v102DeepEqual(rv,bv);
  if(lc&&!rc){if(lv===undefined)delete out[k];else out[k]=lv;}
  else if(lc&&rc&&!v102DeepEqual(lv,rv)){touched.push(k);mine[k]=lv;theirs[k]=rv;}
 }
 if(touched.length)try{cloudFieldConflictEvents.push({id:'(entries)',fields:touched,mine,theirs,record:out,map:true});}catch(e){}
 return out;
}
/* re-base a change that was waiting on disk onto what the server has now (used when the app restarts) */
function cloudRebase(b0,local,fresh,key){
 if(Array.isArray(local)&&Array.isArray(fresh)){
  const c0=cloudFieldConflictEvents.length,d0=cloudDeleteConflictEvents.length;
  const out=cloudMerge(b0,local,fresh,key);
  try{cloudFieldConflictEvents.slice(c0).forEach(ev=>cloudConflictKeep(key,ev,'field'));cloudDeleteConflictEvents.slice(d0).forEach(ev=>cloudConflictKeep(key,ev,'deleted'));}catch(e){}
  cloudFieldConflictEvents.length=c0;cloudDeleteConflictEvents.length=d0;return out;
 }
 if(cloudIsMapKey(key)){const c0=cloudFieldConflictEvents.length;const out=cloudMergeMap(b0,local,fresh,key);try{cloudFieldConflictEvents.slice(c0).forEach(ev=>cloudConflictKeep(key,ev,'field'));}catch(e){}cloudFieldConflictEvents.length=c0;return out;}
 return local;
}
/* ---------- changes kept for review (this computer only; nothing here is sent anywhere) ---------- */
const V955R={k:()=>'tms_sync_review_v1_'+String(cloud.company||activeCompany||''),
 all(){try{return JSON.parse(localStorage.getItem(this.k())||'[]')||[];}catch(e){return [];}},
 put(L){try{cloudRawSet.call(localStorage,this.k(),JSON.stringify(L.slice(-200)));}catch(e){}cloud.reviewN=L.filter(x=>x.open).length;}};
function cloudConflictKeep(key,ev,kind){
 const L=V955R.all();
 L.push({n:Date.now().toString(36)+Math.random().toString(36).slice(2,6),at:new Date().toISOString(),by:String((typeof activeUser!=='undefined'&&activeUser)||''),
  key:String(key),id:String(ev.id),kind,map:!!ev.map,fields:ev.fields||[],mine:ev.mine||null,theirs:ev.theirs||null,record:kind==='deleted'?ev.record:null,open:true});
 V955R.put(L);try{cloudStatusPaint();}catch(e){}
}
function v955Arr(key){const m=/^db:(.+)$/.exec(String(key||''));if(m&&Array.isArray(db[m[1]]))return db[m[1]];return null;}
function v955Find(arr,id){const f=cloudKeyFn(arr)||(x=>x.id);return arr.find(x=>x&&String(f(x))===String(id));}
function v955Resolve(n,how){
 const L=V955R.all(),c=L.find(x=>x.n===n);if(!c)return;
 if(how==='mine'){
  if(c.map){const m=/^db:(.+)$/.exec(c.key);const o=m&&db[m[1]];if(o&&typeof o==='object')for(const f of c.fields)o[f]=c.mine[f];}
  else if(c.kind==='deleted'){const arr=v955Arr(c.key);if(!arr){v13Notice('This kind of record cannot be restored from here.','Sync details');return;}
   if(v955Find(arr,c.id)){v13Notice('A record with the number '+c.id+' exists again, so your copy was not added. Its contents are still listed here.','Sync details');return;}
   arr.push(c.record);}
  else{const arr=v955Arr(c.key),r=arr&&v955Find(arr,c.id);if(!r){v13Notice(arr?'That record no longer exists.':'This kind of record cannot be changed from here; the values are listed so you can enter them yourself.','Sync details');return;}for(const f of c.fields)r[f]=c.mine[f];}
  save();try{cloudFlushNow();}catch(e){}
 }
 c.open=false;c.done=how;c.doneAt=new Date().toISOString();V955R.put(L);cloudStatusPaint();try{cloudReport();}catch(e){}
 try{cloud.uiData=true;cloudSchedUi();}catch(e){}
}
/* ---------- truthful status ---------- */
function cloudStatusPaint(){
 if(!cloud.on)return;
 const pend=[...cloud.pending.keys()].filter(k=>k.indexOf('/lock:')<0).length;
 const bad=Object.keys(cloud.fails).filter(k=>cloud.fails[k]>=4&&cloud.pending.has(k)).length;
 const rev=cloud.reviewN!=null?cloud.reviewN:(cloud.reviewN=V955R.all().filter(x=>x.open).length);
 let t,c=0;
 if(bad){t='☁ Some changes did not save — click here';c=2;}
 else if(cloud.offline){t='☁ Offline — will retry'+(pend?' ('+pend+' waiting)':'');c=2;}
 else if(pend){t='☁ Saving…'+(cloud.contended?' (busy, retrying)':'');c=1;}
 else if(cloud.live===false){t='☁ Saved · live updates paused';c=1;}
 else if(cloud.fileErr){t='☁ Synced · some files did not load';c=1;}
 else t='☁ Synced';
 if(cloud.outboxErr){t+=' · not kept on disk';c=2;}
 if(rev)t+=' · '+rev+' to review';
 cloudStat(t,c===2);const el=document.getElementById('cloudStat');if(el&&c===1)el.style.color='#a15c00';
}
/* ---------- Sync details (click the status) ---------- */
function cloudReport(){
 const old=document.getElementById('v955Sync');if(old)old.remove();
 const pend=[...cloud.pending.entries()].filter(([k])=>k.indexOf('/lock:')<0),L=V955R.all(),open=L.filter(x=>x.open);
 const fv=v=>{if(v===undefined||v===null||v==='')return '<i>(empty)</i>';const s=typeof v==='string'?v:JSON.stringify(v);return esc(s.length>160?s.slice(0,160)+'…':s);};
 const row=(a,b,st,cl)=>`<div class="v955-r"><div><b>${a}</b><span>${b}</span></div><em class="${cl||''}">${st}</em></div>`;
 const live=cloud.live===false?row('Live updates','Changes from other computers arrive with the next check (every 90 s)','Paused','w'):row('Live updates','Changes from other computers appear by themselves','Live','g');
 const wr=cloud.offline?row('Your changes',pend.length+' waiting · will retry by itself','Offline','r'):pend.length?row('Your changes',pend.length+' waiting to be confirmed by the server'+(cloud.contended?' · other computers are saving the same list, retrying':''),'Saving','w'):row('Your changes','All confirmed by the server','Saved','g');
 const disk=cloud.outboxErr?row('Kept on this computer',esc(cloud.outboxErr),'Not kept','r'):'';
 const last=row('Last confirmed save',esc(cloud.lastOk||'none yet'),'','');
 const files=cloud.fileErr?row('Files',esc(cloud.fileErr),'Problem','w'):'';
 const held=cloud.heldOther?row('Another sign-in',cloud.heldOther+' unsent change(s) saved on this computer by a different user stay waiting for that user','Waiting','w'):'';
 const items=open.map(c=>{
  const when=new Date(c.at).toLocaleString();
  if(c.kind==='deleted')return `<div class="v955-c"><div class="v955-ch"><b>${esc(c.key.replace(/^db:/,''))} ${esc(c.id)}</b> was deleted on another computer while you had changes to it<span>${esc(when)}</span></div><div class="v955-cv">Your copy is kept here. Restore it only if it should exist again.</div><div class="v955-cb"><button type="button" onclick="v955Resolve('${c.n}','mine')">Restore my copy</button><button type="button" onclick="v955Resolve('${c.n}','theirs')">Leave it deleted</button></div></div>`;
  const fl=c.fields.map(f=>`<tr><td>${esc(f)}</td><td>${fv(c.theirs&&c.theirs[f])}</td><td>${fv(c.mine&&c.mine[f])}</td></tr>`).join('');
  return `<div class="v955-c"><div class="v955-ch"><b>${esc(c.key.replace(/^db:/,''))} ${c.map?'':esc(c.id)}</b> was changed on two computers at once<span>${esc(when)}</span></div><table class="v955-t"><tr><th>Field</th><th>Saved now (other computer)</th><th>Your change</th></tr>${fl}</table><div class="v955-cb"><button type="button" onclick="v955Resolve('${c.n}','mine')">Use my change</button><button type="button" onclick="v955Resolve('${c.n}','theirs')">Keep what is saved</button></div></div>`;}).join('');
 const o=document.createElement('div');o.className='dd-ov v955-ov';o.id='v955Sync';
 o.innerHTML=`<div class="dd-box v955-box"><div class="dd-h"><b>Sync details</b><span class="dd-x" title="Close">✕</span></div><div class="v955-body">${live}${wr}${disk}${last}${files}${held}
  <div class="v955-sec">Changes to review <em>${open.length||'none'}</em></div>${items||'<div class="v955-none">Nothing to review.</div>'}
  <div class="v955-f">Signed in as ${esc((cloud.profile&&cloud.profile.email)||'')} · ${esc(cloud.company||'')} · ${cloud.rows||0} records at sign-in</div></div></div>`;
 o.querySelector('.dd-x').onclick=()=>o.remove();document.body.appendChild(o);
}
/* ---------- open work order forms ---------- */
const V955WO=new WeakMap();
function v955FormVals(form){const o={};form.querySelectorAll('[name]').forEach(e=>{if(!e.name)return;if(e.type==='checkbox'||e.type==='radio'){if(e.checked)o[e.name]=e.value;else if(!(e.name in o))o[e.name]='';}else o[e.name]=e.value;});return o;}
function v955WoForm(){return document.querySelector('#departmentForm.wo-form');}
function v955Snap(id){const form=v955WoForm();if(!form)return;const rec=(db.workorders||[]).find(w=>String(w.id)===String(id));if(!rec)return;
 const sn={id:String(id),rec:JSON.parse(JSON.stringify(rec)),vals:v955FormVals(form),lines:JSON.stringify(woDraftLines),att:JSON.stringify(woDraftAttachments),touched:false};
 V955WO.set(form,sn);
 /* the form finishes filling itself in a moment after it opens; until the user types, keep the starting point current */
 const mark=e=>{if(e.isTrusted)sn.touched=true;};form.addEventListener('input',mark,true);form.addEventListener('change',mark,true);form.addEventListener('keydown',mark,true);
 const re=()=>{if(sn.touched||!form.isConnected||V955WO.get(form)!==sn)return;sn.vals=v955FormVals(form);sn.lines=JSON.stringify(woDraftLines);sn.att=JSON.stringify(woDraftAttachments);};
 setTimeout(re,0);setTimeout(re,400);setTimeout(re,1200);}
function v955Set(el,v){if(el.type==='checkbox')el.checked=!!v&&v!=='0'&&v!=='false';else el.value=v==null?'':String(v);}
function v955Same(a,b){const e=v=>v===undefined||v===null||v===''||(Array.isArray(v)&&!v.length);if(e(a)&&e(b))return true;return v102DeepEqual(a,b);}
function v955Changed(sn,cur){const out=[];for(const k of new Set([...Object.keys(sn.rec),...Object.keys(cur)])){if(/^_/.test(k))continue;if(!v955Same(sn.rec[k],cur[k]))out.push(k);}return out;}
const V955_LABEL={po:'PO',caseOwner:'Case owner',completedDate:'Completed date',chargeDriver:'Charge to',chargeDriverId:'Charge to',driverType:'Driver type',responsibleParty:'Responsible party',opened:'WO date',unit:'Unit',vendor:'Serviced by',authorized:'Authorized by',odom:'Odometer',status:'Status',problem:'Description of problem',notes:'Notes',lines:'Services',attachments:'Files',unitType:'Unit type'};
function v955WoBanner(form,kind,txt){let b=form.querySelector('.v955-ban');if(!kind){if(b)b.remove();return;}
 if(!b){b=document.createElement('div');b.className='v955-ban';form.prepend(b);}b.className='v955-ban '+kind;b.innerHTML=txt;}
function v955WoCheck(){
 const form=v955WoForm();if(!form)return;const sn=V955WO.get(form);if(!sn)return;
 const cur=(db.workorders||[]).find(w=>String(w.id)===sn.id);
 const sv=form.querySelector('button.v29-save');
 if(!cur){v955WoBanner(form,'del','<b>Work Order #'+esc(sn.id)+' was deleted on another computer.</b> It will not be saved. Copy anything you still need, then close this window.');form.dataset.v955del='1';if(sv){sv.disabled=true;sv.title='Deleted on another computer';}return;}
 delete form.dataset.v955del;
 const ch=v955Changed(sn,cur);
 if(sn.lostLock)return;
 if(!ch.length){v955WoBanner(form,'');return;}
 const names=[...new Set(ch.map(k=>V955_LABEL[k]||k))].join(', ');
 v955WoBanner(form,'chg','<b>Changed on another computer:</b> '+esc(names)+'. Your typing is kept. When you save, fields you did not change take the new values; if you both changed the same field you will be asked. <a href="#" onclick="v955WoShow(event)">Show</a>');
}
function v955WoShow(e){if(e)e.preventDefault();const form=v955WoForm(),sn=form&&V955WO.get(form);if(!sn)return;const cur=(db.workorders||[]).find(w=>String(w.id)===sn.id);if(!cur)return;
 const f=v=>{const s=Array.isArray(v)?v.length+' item(s)':(v==null||v==='')?'(empty)':String(v);return s.length>120?s.slice(0,120)+'…':s;};
 v13Notice(v955Changed(sn,cur).map(k=>(V955_LABEL[k]||k)+': '+f(sn.rec[k])+'  →  '+f(cur[k])).join('\n'),'Work Order #'+sn.id+' — changed on another computer');}
let v955WoT=0;
{const o=cloudApply;cloudApply=function(company,key){const r=o.apply(this,arguments);try{if(String(key)==='db:workorders'){clearTimeout(v955WoT);v955WoT=setTimeout(v955WoCheck,250);}}catch(e){}return r;};}
{const o=v9DetailEdit;v9DetailEdit=function(id){const r=o.apply(this,arguments);try{v955Snap(id);}catch(e){}return r;};try{window.TMSV9.detailEdit=v9DetailEdit;}catch(e){}}
function v955Ask(conf,go){
 const old=document.getElementById('v955Ask');if(old)old.remove();
 const o=document.createElement('div');o.className='dd-ov';o.id='v955Ask';
 const fv=v=>{const s=Array.isArray(v)?v.length+' item(s)':(v==null||v==='')?'(empty)':String(v);return esc(s.length>200?s.slice(0,200)+'…':s);};
 o.innerHTML=`<div class="dd-box v955-box"><div class="dd-h"><b>Changed on another computer while you were editing</b><span class="dd-x" title="Cancel">✕</span></div><div class="v955-body"><table class="v955-t"><tr><th>Field</th><th>Saved now (other computer)</th><th>Yours</th></tr>${conf.map(c=>`<tr><td>${esc(V955_LABEL[c.name]||c.name)}</td><td>${fv(c.theirs)}</td><td>${fv(c.mine)}</td></tr>`).join('')}</table>
 <div class="v955-cb"><button type="button" data-a="mine">Save mine</button><button type="button" data-a="theirs">Use theirs for these, save the rest</button><button type="button" data-a="x">Cancel</button></div></div></div>`;
 o.querySelector('.dd-x').onclick=()=>o.remove();o.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{o.remove();if(b.dataset.a!=='x')go(b.dataset.a);});document.body.appendChild(o);
}
{const o=saveWO;
 saveWO=function(event,editing){
  const form=v955WoForm(),sn=form&&V955WO.get(form);
  if(!editing||!sn)return o.apply(this,arguments);
  const cur=(db.workorders||[]).find(w=>String(w.id)===sn.id);
  if(!cur){if(event&&event.preventDefault)event.preventDefault();v955WoCheck();v13Notice('Work Order #'+sn.id+' was deleted on another computer while you were editing it, so it was not saved. Your text is still in the form — copy anything you need before closing.','Work Order deleted');return;}
  const now=v955FormVals(form),conf=[];
  for(const name of Object.keys(sn.vals)){
   if(!(name in sn.rec)&&!(name in cur))continue;
   if(v955Same(sn.rec[name],cur[name]))continue;
   const el=form.querySelector('[name="'+(window.CSS&&CSS.escape?CSS.escape(name):name)+'"]');if(!el)continue;
   if(now[name]===sn.vals[name])v955Set(el,cur[name]);
   else if(String(now[name])!==String(cur[name]==null?'':cur[name]))conf.push({name,mine:now[name],theirs:cur[name],el});
  }
  for(const [nm,draft,snapS] of [['lines',()=>woDraftLines,sn.lines],['attachments',()=>woDraftAttachments,sn.att]]){
   if(v955Same(sn.rec[nm],cur[nm]))continue;
   if(JSON.stringify(draft())===snapS){if(nm==='lines')woDraftLines=structuredClone(cur.lines||[]);else woDraftAttachments=structuredClone(cur.attachments||[]);}
   else conf.push({name:nm,mine:draft(),theirs:cur[nm]});
  }
  if(conf.length&&!sn.ok){
   if(event&&event.preventDefault)event.preventDefault();
   v955Ask(conf,a=>{if(a==='theirs')for(const c of conf){if(c.el)v955Set(c.el,c.theirs);else if(c.name==='lines')woDraftLines=structuredClone(cur.lines||[]);else if(c.name==='attachments')woDraftAttachments=structuredClone(cur.attachments||[]);}
    sn.ok=true;try{window.TMS.saveWO({preventDefault(){}},editing);}finally{sn.ok=false;}});
   return;
  }
  return o.apply(this,arguments);
 };
 try{window.TMS.saveWO=saveWO;}catch(e){}
}
/* ---------- two computers taking the same work order at the same moment ---------- */
{const o=v16ClaimWO;
 v16ClaimWO=function(id){const r=o.apply(this,arguments);
  if(r&&typeof cloud!=='undefined'&&cloud.on&&cloud.sb){const key='lock:'+encodeURIComponent(String(id)),co=cloud.company;
   const chk=async()=>{try{if(cloud.company!==co||!v16MyWOLocks.has(v16WOKey(id)))return;
    const q=await cloud.sb.from('kv_store').select('value').eq('company',co).eq('key',key).maybeSingle();const v=q&&q.data&&q.data.value;
    if(!v||!v.token||v.token===v16WOInstance)return;if(String(v.user||'').toLowerCase()===String(activeUser||'').toLowerCase())return;if(!(Number(v.expires)>Date.now()))return;
    v955LostLock(id,v.user||'another user');}catch(e){}};
   setTimeout(chk,1500);setTimeout(chk,4000);}
  return r;};}
function v955LostLock(id,who){
 v16MyWOLocks.delete(v16WOKey(id));v16WOReadOnly.set(String(id),who);
 const ed=mdiWindows.get('editor'),mine=ed&&ed.embedded&&ed.hostKey==='wo-detail:'+id;
 const form=v955WoForm(),sn=form&&V955WO.get(form);
 const typed=!!(sn&&sn.touched&&(JSON.stringify(v955FormVals(form))!==JSON.stringify(sn.vals)||JSON.stringify(woDraftLines)!==sn.lines||JSON.stringify(woDraftAttachments)!==sn.att));
 if(mine&&!typed){try{v29ReleaseOther();}catch(e){}try{v9RefreshDetail(id);}catch(e){}
  v13Notice(who+' opened Work Order #'+id+' at the same moment as you. They have it, so it is read-only here until they close it.','Work Order In Use');return;}
 if(mine&&form&&sn){sn.lostLock=true;v955WoBanner(form,'chg','<b>'+esc(who)+' opened this work order at the same moment.</b> Your unsaved changes are kept; when you save, only the fields you changed are written and you are asked about any field you both changed.');}
}
