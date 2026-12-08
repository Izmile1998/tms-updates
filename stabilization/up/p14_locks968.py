"""1.0.968 - work-order locks kept by the server, with no timer (owner's rule of 8 Dec 2026), on top of 1.0.967.

Needs the database part C3 (releaseC/C3_wo_lock_persistent.sql). Without it (older server, the offline test copy)
the app works as before minus cross-computer locks, and never stops saving because of it.

* The first ACCOUNT that opens a work order holds it. Anyone else gets it view-only with the banner
  "<Name> has this open since <time>." Edit, Add Service, Complete, Delete and file changes are disabled for them.
* No timer: the lock stays when the holder loses internet, closes the browser or the PC crashes (nothing is released
  on page close any more). It is released when the holder's account closes the work order while online (from any
  computer: reopen it, then close it), or signs out (all of that account's locks).
* Master account only (not Admins): an "Unlock" button on the banner, with the question "Unlock Work Order #<n> held by
  <Name>?". The lock moves to the master and the work order opens for editing; the server logs who, when, which work
  order and who held it. Management > "Locked work orders" (master only) lists every lock (work order, unit, held by,
  since) with an Unlock button, and the recent unlocks.
* The latest save wins. When the old holder is online or comes back online, their changes to that work order that were
  not saved to the server yet are dropped (never written over the newer save), and they get a plain notice:
  "<Master> unlocked Work Order #<n>. Your unsaved changes were not kept." No review item, no choice.
* Every save of work orders asks the server first: a work order that is open by another account is not changed or
  deleted (that change is dropped with a notice); a work order nobody has open is held for the moment it is written,
  so a delete and a save of the same work order can no longer interleave (old item F5). The server checks it again
  (guard on the saved list), so even an older copy of the app cannot change a locked work order.
"""
import json


def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)


CSS = r""".v968-lock-note{display:inline-flex;align-items:center;gap:8px;font-weight:600}
.v968-lock-note .v968-unlock{font:inherit;font-weight:600;padding:1px 10px;border-radius:4px;border:1px solid #b45309;background:#fff7ed;color:#9a3412;cursor:pointer}
.v968-lock-note .v968-unlock:hover{background:#ffedd5}
body.v14-dark .v968-lock-note .v968-unlock{background:#3b2414;color:#fdba74;border-color:#c2410c}
.v968-locks table{border-collapse:collapse;width:100%;margin:6px 0 14px}
.v968-locks th,.v968-locks td{text-align:left;padding:4px 8px;border-bottom:1px solid rgba(127,127,127,.25)}
.v968-locks .v968-empty{padding:8px 2px;opacity:.75}"""

# replaces the 60-second browser lock block of 1.0.962-1.0.967 (everything before the shared detail/edit wrappers)
HEAD = r"""/* ===== V968: work-order locks kept by the server, with no timer =====
   The first account that opens a work order holds it until that account closes it (online) or signs out, or the
   master account unlocks it. See the database part C3. */
const v16WOInstance='v968';
const v16MyWOLocks=new Map(),v16WOReadOnly=new Map();
function v16WOKey(id){return 'wo:'+String(id);}
const V968={locks:new Map(),srv:null,temp:new Set(),pendOpen:new Set(),co:null,syncT:null,shown:new Set()};
try{if(!document.getElementById('v968css')){const st=document.createElement('style');st.id='v968css';st.textContent=%s;document.head.appendChild(st);}}catch(e){}
function v968Co(){try{return (typeof cloud!=='undefined'&&cloud.on&&cloud.sb&&cloud.company)?cloud.company:null;}catch(e){return null;}}
function v968MeId(){try{return cloud.me||null;}catch(e){return null;}}
/* one server call: {data} | {none:true} (no lock functions on this server) | {err, net} */
async function v968Rpc(fn,args){
 const co=v968Co();if(!co||V968.srv===false)return {none:true};
 let r;try{r=await cloud.sb.rpc(fn,Object.assign({p_company:co},args||{}));}catch(e){return {err:e,net:true};}
 if(r&&r.error){const m=String(r.error.message||'')+' '+String(r.error.code||'');
  if(/PGRST202|Could not find the function|42883/.test(m)){V968.srv=false;return {none:true};}
  return {err:r.error,net:/fetch|network|NET\b|timeout|LOST|503|Failed/i.test(m)};}
 if(!r||r.data==null){if(V968.srv!==true)V968.srv=false;return {none:true};}
 V968.srv=true;return {data:r.data};
}
function v968When(s){try{const d=new Date(s);if(isNaN(d))return '';return d.toLocaleString([],{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});}catch(e){return '';}}
function v968Who(l){return (l&&(l.name||l.email))||'another user';}
function v968Set(l){if(!l||l.id==null)return null;const id=String(l.id),prev=V968.locks.get(id)||null;V968.locks.set(id,{id,uid:l.uid,name:l.name||l.email||'',email:l.email||'',since:l.since});return prev;}
function v968Mine(id){const l=V968.locks.get(String(id));return !!(l&&l.uid&&l.uid===v968MeId());}
function v968Other(id){const l=V968.locks.get(String(id));if(!l||!v968Co())return null;if(l.uid&&l.uid===v968MeId())return null;return l;}
function v968FindWO(id){try{return db.workorders.find(w=>String(w.id)===String(id))||null;}catch(e){return null;}}
function v968Repaint(id){const wo=v968FindWO(id);if(!wo||!mdiWindows.has('wo-detail:'+wo.id))return;
 const ed=mdiWindows.get('editor');if(ed&&ed.embedded&&ed.hostKey==='wo-detail:'+wo.id&&!v968Other(id))return; /* the holder is typing: leave the form alone */
 try{v9RefreshDetail(wo.id);}catch(e){}try{v10FilesRender(wo.id);}catch(e){}}
/* this computer no longer holds the work order: close an open edit form without saving it, show it view-only */
function v968ToReadOnly(id,who){
 v16MyWOLocks.delete(v16WOKey(id));v16WOReadOnly.set(String(id),who);
 const wo=v968FindWO(id);const ed=mdiWindows.get('editor');
 if(wo&&ed&&ed.embedded&&ed.hostKey==='wo-detail:'+wo.id){try{v29ReleaseOther();}catch(e){}}
 if(wo&&mdiWindows.has('wo-detail:'+wo.id)){try{v9RefreshDetail(wo.id);}catch(e){}}
}
function v16LockOwner(id){const l=v968Other(id);return l?{user:v968Who(l),since:l.since,lock:l}:null;}
function v16ClaimWO(id){
 const o=v968Other(id);
 if(o){v16WOReadOnly.set(String(id),v968Who(o));return false;}
 v16WOReadOnly.delete(String(id));v16MyWOLocks.set(v16WOKey(id),String(id));
 v968Open(id);return true;
}
async function v968Open(id){
 const r=await v968Rpc('wo_lock_open',{p_wo:String(id)});
 if(r.none)return;
 if(r.err){if(r.net)V968.pendOpen.add(String(id));return;}   /* offline: taken when back online */
 V968.pendOpen.delete(String(id));
 const d=r.data;if(d.lock)v968Set(d.lock);
 if(!d.ok){const who=v968Who(d.lock);v968ToReadOnly(id,who);
  v13Notice(who+' has Work Order #'+id+' open'+(d.lock&&d.lock.since?' since '+v968When(d.lock.since):'')+'. It is view-only here until they close it.','Work Order In Use');}
}
function v16ReadOnlyWO(id){
 const o=v968Other(id);
 if(o){v16WOReadOnly.set(String(id),v968Who(o));return true;}
 if(v16WOReadOnly.has(String(id)))v16WOReadOnly.delete(String(id));
 return false;
}
function v16CanChangeWO(id){
 const o=v968Other(id);
 if(o){v16WOReadOnly.set(String(id),v968Who(o));v13Notice('Work Order #'+id+' is open by '+v968Who(o)+(o.since?' since '+v968When(o.since):'')+'. You can view it, but you cannot change or delete it until they close it.','Work Order — View Only');return false;}
 if(mdiWindows.has('wo-detail:'+id)&&!v16MyWOLocks.has(v16WOKey(id)))return v16ClaimWO(id);
 return true;
}
/* closing the window: released on the server while online; offline the lock stays (owner's rule) */
function v16ReleaseWO(id){
 const key=v16WOKey(id),had=v16MyWOLocks.has(key);
 v16MyWOLocks.delete(key);v16WOReadOnly.delete(String(id));V968.pendOpen.delete(String(id));
 if(had||v968Mine(id))v968Release(id);
}
async function v968Release(id){const r=await v968Rpc('wo_lock_release',{p_wo:String(id)});if(r.data&&r.data.released!==undefined){if(v968Mine(id))V968.locks.delete(String(id));}}
const v16OldOpenWO=v9OpenWO;
v9OpenWO=function(id){
 if(!mdiWindows.has('wo-detail:'+id))v16ClaimWO(id);
 v16OldOpenWO(id);
};
window.TMSV9.openWO=v9OpenWO;
"""

DETAIL_OLD = """  const owner=esc(v16WOReadOnly.get(String(wo.id))||'another user');
  html=html.replace('<div class="v9-detail-bar">','<div class="v9-detail-bar"><span class="v16-wo-lock-note">Read only — opened by '+owner+'</span>');"""
DETAIL_NEW = """  const l=v968Other(wo.id),owner=esc(l?v968Who(l):(v16WOReadOnly.get(String(wo.id))||'another user')),when=l&&l.since?v968When(l.since):'';
  const ub=(l&&v9IsMaster())?' <button type="button" class="v968-unlock" onclick="TMSLOCK.ask(decodeURIComponent(\\''+encodeURIComponent(String(wo.id))+'\\'))">Unlock</button>':'';
  html=html.replace('<div class="v9-detail-bar">','<div class="v9-detail-bar"><span class="v16-wo-lock-note v968-lock-note">'+owner+' has this open'+(when?' since '+esc(when):'')+'.'+ub+'</span>');"""

TAIL = r"""const v16OldTryClose=mdiTryClose;
mdiTryClose=function(key,force=false){const ok=v16OldTryClose(key,force);if(ok&&key.startsWith('wo-detail:'))v16ReleaseWO(key.slice('wo-detail:'.length));return ok;};
/* signing out releases this account's locks on the server (see the cloud sign-out); nothing is released when the
   page is closed, reloaded or crashes */
function v70ReleaseAllLocks(){v16MyWOLocks.clear();v16WOReadOnly.clear();}
window.v70ReleaseAllLocks=v70ReleaseAllLocks;
"""

LATE = r"""
/* ===== V968 (continued): live lock updates, the master's unlock, saving rules ===== */
/* a 'lock:<id>' row changed (written only by the server functions) */
function v968Row(id,v){
 id=String(id);
 if(v&&typeof v==='object'&&v.v!==968){v968SyncSoon();return;}   /* an old-style row from 1.0.967 or earlier: ask the server */
 const wasMine=v968Mine(id);
 if(v)v968Set(v);else V968.locks.delete(id);
 if(wasMine&&v&&!v968Mine(id)){v968CheckLost();return;}           /* the master took it over */
 v968Repaint(id);
}
function v968SyncSoon(){clearTimeout(V968.syncT);V968.syncT=setTimeout(()=>{v968Sync();},250);}
async function v968Sync(){
 const co=v968Co();if(!co)return;
 if(V968.co!==co){V968.co=co;V968.locks.clear();}
 const r=await v968Rpc('wo_lock_list',{});if(!r.data)return;
 const before=new Map(V968.locks),now=new Map();
 for(const l of r.data.locks||[])now.set(String(l.id),l);
 V968.locks.clear();for(const l of now.values())v968Set(l);
 const ids=new Set([...before.keys(),...now.keys()]);
 for(const id of ids){const a=before.get(id),b=V968.locks.get(id);if(JSON.stringify(a||null)!==JSON.stringify(b||null))v968Repaint(id);}
 await v968CheckLost();
 for(const id of [...V968.pendOpen]){const wo=v968FindWO(id);if(wo&&mdiWindows.has('wo-detail:'+wo.id))v968Open(id);else V968.pendOpen.delete(id);}
}
/* revert work orders in a waiting save to the last copy this computer had from the server */
function v968Revert(it,ids){
 let base=null;try{base=JSON.parse((it.b!=null?it.b:cloud.base[it.company+'/'+it.key])||'null');}catch(e){}
 if(!Array.isArray(base)||!Array.isArray(it.value))return false;
 const bm=new Map(base.map(w=>[String(w&&w.id),w]));const arr=it.value.slice();let ch=false;
 for(const id of ids){const i=arr.findIndex(w=>String(w&&w.id)===id),b=bm.get(id);
  if(i>=0&&b){if(JSON.stringify(arr[i])!==JSON.stringify(b)){arr[i]=JSON.parse(JSON.stringify(b));ch=true;}}
  else if(i>=0&&!b){arr.splice(i,1);ch=true;}
  else if(i<0&&b){arr.push(JSON.parse(JSON.stringify(b)));ch=true;}}
 if(!ch)return false;
 it.value=arr;
 try{cloudApply(it.company,it.key,arr,false);cloud.uiData=true;}catch(e){}
 try{cloudSchedUi();}catch(e){}
 return true;
}
function v968WaitingWO(){try{return cloud.pending.get(cloud.company+'/db:workorders')||null;}catch(e){return null;}}
/* the master unlocked work orders this account held: drop this computer's unsaved changes to them, tell the user */
let v968LostBusy=null;
function v968CheckLost(){if(v968LostBusy)return v968LostBusy;v968LostBusy=(async()=>{try{
 const r=await v968Rpc('wo_lock_lost',{});if(!r.data||!Array.isArray(r.data)||!r.data.length)return;
 const ids=[...new Set(r.data.map(x=>String(x.id)))];
 const it=v968WaitingWO();if(it)v968Revert(it,ids);
 for(const x of r.data){const id=String(x.id),l=V968.locks.get(id);
  v968ToReadOnly(id,l?v968Who(l):(x.by||'the master account'));
  if(!V968.shown.has(x.n)){V968.shown.add(x.n);v13Notice((x.by||'The master account')+' unlocked Work Order #'+id+'. Your unsaved changes were not kept.','Work Order Unlocked');}}
 await v968Rpc('wo_lock_ack',{p_n:r.data.map(x=>x.n)});
 try{v968Sync2();}catch(e){}
}catch(e){}finally{v968LostBusy=null;}})();return v968LostBusy;}
function v968Sync2(){try{cloudFlushNow();}catch(e){}}
/* before a waiting work-order save is written: work orders open by another account are not changed; the others are
   held for the moment of the write */
async function v968Pre(it){
 if(V968.srv===false||!v968Co()||!Array.isArray(it.value))return;
 await v968CheckLost();
 let base=null;try{base=JSON.parse((it.b!=null?it.b:cloud.base[it.company+'/'+it.key])||'null');}catch(e){}
 if(!Array.isArray(base))return;
 const bm=new Map(base.map(w=>[String(w&&w.id),JSON.stringify(w)])),lm=new Map(it.value.map(w=>[String(w&&w.id),JSON.stringify(w)]));
 const ids=[];for(const [k,w] of lm){if(bm.has(k)&&bm.get(k)!==w)ids.push(k);}for(const k of bm.keys())if(!lm.has(k))ids.push(k);
 if(!ids.length)return;
 let r=await v968Rpc('wo_lock_claim',{p_ids:ids});
 if(r.none)return;
 if(r.err)throw new Error('could not check who has the work orders open ('+(r.err.message||r.err)+')');
 let refused=[];const waited=new Set();
 for(const x of r.data||[]){if(x.temp)V968.temp.add(String(x.id));else if(!x.mine)refused.push(x);}
 /* another computer is only SAVING these work orders (nobody has them open): wait for its save, then this save is
    combined with it (both changes kept), except a delete against a change: one wins and the other computer is told */
 for(let n=0;n<16&&refused.some(x=>x.lock&&x.lock.temp);n++){
  await new Promise(res=>setTimeout(res,300));
  const busy=refused.filter(x=>x.lock&&x.lock.temp).map(x=>String(x.id));
  const r2=await v968Rpc('wo_lock_claim',{p_ids:busy});if(r2.none||r2.err)break;
  refused=refused.filter(x=>!busy.includes(String(x.id)));
  for(const x of r2.data||[]){if(x.temp){V968.temp.add(String(x.id));waited.add(String(x.id));}else if(!x.mine)refused.push(x);}}
 if(refused.some(x=>x.lock&&x.lock.temp)){v968Post();throw new Error('another computer is saving the same work orders; trying again');}
 if(waited.size){
  const cur=await cloud.sb.from('kv_store').select('value').eq('company',it.company).eq('key',it.key).maybeSingle();
  const srv=new Map((Array.isArray(cur.data&&cur.data.value)?cur.data.value:[]).map(w=>[String(w&&w.id),JSON.stringify(w)]));
  const lost=[];
  for(const id of waited){const b=bm.get(id),l=lm.get(id),s=srv.get(id);if(s===b)continue;   /* the other save did not touch it */
   if(s===undefined&&l!==undefined)lost.push([id,'was deleted on another computer at the same moment. Your change to it was not saved.']);
   else if(l===undefined&&s!==undefined)lost.push([id,'was changed on another computer at the same moment, so it was not deleted.']);}
  if(lost.length){v968Revert(it,lost.map(x=>x[0]));for(const [id,t] of lost)v13Notice('Work Order #'+id+' '+t,'Work Order Changed');}}
 if(!refused.length)return;
 v968Revert(it,refused.map(x=>String(x.id)));
 for(const x of refused){const l=x.lock||{};if(x.lock)v968Set(x.lock);
  v13Notice('Work Order #'+x.id+' is open by '+v968Who(l)+(l.since?' since '+v968When(l.since):'')+'. Your change to it was not saved.','Work Order In Use');}
}
function v968Post(){const ids=[...V968.temp];V968.temp.clear();if(ids.length)v968Rpc('wo_lock_release_temp',{p_ids:ids});}
/* master: unlock from the banner or from Management > Locked work orders */
function v968Ask(id){
 if(!v9IsMaster())return;
 const l=V968.locks.get(String(id));
 v11Ask('Unlock Work Order','Unlock Work Order #'+id+' held by '+v968Who(l)+'?',async()=>{
  const r=await v968Rpc('wo_lock_unlock',{p_wo:String(id)});
  if(!r.data){v13Notice('Work Order #'+id+' could not be unlocked: '+((r.err&&(r.err.message||r.err))||'not available on this server')+'.','Unlock');return;}
  v968Set(r.data.lock);v16WOReadOnly.delete(String(id));v16MyWOLocks.set(v16WOKey(id),String(id));
  const wo=v968FindWO(id);
  if(wo){if(mdiWindows.has('wo-detail:'+wo.id)){try{v9RefreshDetail(wo.id);}catch(e){}try{mdiFocus('wo-detail:'+wo.id);}catch(e){}}else{try{v9OpenWO(wo.id);}catch(e){}}}
  try{v968LocksLoad();}catch(e){}
 });
}
window.TMSLOCK={ask:v968Ask,sync:()=>v968Sync(),locks:()=>[...V968.locks.values()],srv:()=>V968.srv};
/* Management > Locked work orders (master account only) */
headings.mgmt_locks='Locked Work Orders';customModules.add('mgmt_locks');
async function v968LocksLoad(){
 const host=document.getElementById('v968Locks');if(!host)return;
 const r=await v968Rpc('wo_lock_list',{});
 if(r.none){host.innerHTML='<div class="v968-empty">Work-order locks are not available on this server.</div>';return;}
 if(r.err){host.innerHTML='<div class="v968-empty">The locks could not be loaded: '+esc(r.err.message||String(r.err))+'</div>';return;}
 const L=r.data.locks||[];for(const l of L)v968Set(l);
 const g=await v968Rpc('wo_lock_log_list',{p_limit:30});const G=Array.isArray(g.data)?g.data:[];
 const enc=id=>"decodeURIComponent('"+encodeURIComponent(String(id))+"')";
 const unit=id=>{const w=v968FindWO(id);return w?(w.unit||w.truck||''):'';};
 host.innerHTML='<table><thead><tr><th>Work order</th><th>Unit</th><th>Held by</th><th>Since</th><th></th></tr></thead><tbody>'+
  (L.length?L.map(l=>'<tr data-wo="'+esc(String(l.id))+'"><td>#'+esc(String(l.id))+'</td><td>'+esc(String(unit(l.id)))+'</td><td>'+esc(v968Who(l))+'</td><td>'+esc(v968When(l.since))+'</td><td>'+
   (l.uid===v968MeId()?'<span class="v968-empty">you</span>':'<button type="button" class="v968-unlock" onclick="TMSLOCK.ask('+enc(l.id)+')">Unlock</button>')+'</td></tr>').join(''):'<tr><td colspan="5" class="v968-empty">No work order is locked.</td></tr>')+
  '</tbody></table><div class="v9-management-title">Recent unlocks</div><table><thead><tr><th>When</th><th>Work order</th><th>Unlocked by</th><th>Was held by</th></tr></thead><tbody>'+
  (G.length?G.map(x=>'<tr><td>'+esc(v968When(x.at))+'</td><td>#'+esc(String(x.id))+'</td><td>'+esc(x.by||'')+'</td><td>'+esc(x.from||'')+(x.from_since?' (since '+esc(v968When(x.from_since))+')':'')+'</td></tr>').join(''):'<tr><td colspan="4" class="v968-empty">None.</td></tr>')+'</tbody></table>';
}
{const o=v9ManageRender;
 v9ManageRender=function(){
  let h=o.apply(this,arguments);
  if(!v9IsMaster())return h;
  let tabs='';const a=h.indexOf('<div class="v9-admin-tabs">'),b=a<0?-1:h.indexOf('</div>',a);
  if(b>=0){const tab='<button class="t-locks '+(v9AdminView==='locks'?'current':'')+'" onclick="TMSV9.management(\'locks\')"><span class="v64-ti"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg></span>Locked work orders</button>';
   h=h.slice(0,b)+tab+h.slice(b);tabs=h.slice(a,h.indexOf('</div>',a)+6);}
  if(v9AdminView!=='locks')return h;
  setTimeout(()=>{try{v968LocksLoad();}catch(e){}},30);
  return '<div class="v9-manage">'+tabs+'<div class="v9-management-title">Locked work orders</div><div id="v968Locks" class="v968-locks v55-st"><div class="v968-empty">Loading…</div></div></div>';
 };}
{const o=cloudResync;cloudResync=function(){const r=o.apply(this,arguments);try{v968SyncSoon();}catch(e){}return r;};}
/* a work order that was shown view-only here is not taken over automatically when its holder releases it (open
   windows normally switch to editing by themselves): it is taken only when the user clicks Edit or into the window,
   so nobody ends up holding a lock just because a window was left open */
V968.viewOnly=new Set();V968.click=0;
document.addEventListener('mousedown',()=>{V968.click=Date.now();},true);
document.addEventListener('keydown',()=>{V968.click=Date.now();},true);
{const o=v16ReadOnlyWO;v16ReadOnlyWO=function(id){const r=o.apply(this,arguments);if(r)V968.viewOnly.add(String(id));return r;};}
{const o=v29Edit;v29Edit=function(id){if(V968.viewOnly.has(String(id))&&!v968Mine(id)&&Date.now()-V968.click>1500)return;return o.apply(this,arguments);};}
{const o=v16CanChangeWO;v16CanChangeWO=function(id){const r=o.apply(this,arguments);if(r)V968.viewOnly.delete(String(id));return r;};}
{const o=v16ReleaseWO;v16ReleaseWO=function(id){V968.viewOnly.delete(String(id));return o.apply(this,arguments);};}
"""


def patch(s):
    blk_start = s.index('const v16WOInstance=')
    blk_end = s.index('\n', s.index("window.addEventListener('storage',event=>{if(!event.key?.includes('_wo_edit_lock_'))return;"))
    blk = s[blk_start:blk_end]
    mid = blk[blk.index('const v16OldDetailHtml'):blk.index('const v16OldTryClose')]
    assert mid.count(DETAIL_OLD) == 1
    mid = mid.replace(DETAIL_OLD, DETAIL_NEW)
    s = s[:blk_start] + (HEAD % json.dumps(CSS)) + mid + TAIL + s[blk_end:]
    # the 1.0.955 "same moment" check read the old 60-second lock rows; the server decides now
    a = s.index("/* ---------- two computers taking the same work order at the same moment ---------- */\n{const o=v16ClaimWO;")
    b = s.index("  return r;};}\n", a) + len("  return r;};}\n")
    s = s[:a] + s[b:]
    # lock rows from the server feed the live lock list (no local copies any more)
    s = rep(s, "if(key.indexOf('lock:')===0){const lk=S+'_wo_edit_lock_'+key.slice(5);if(isDelete||value==null)cloudRawRem.call(localStorage,lk);else cloudRawSet.call(localStorage,lk,JSON.stringify(value));}",
               "if(key.indexOf('lock:')===0){try{v968Row(key.slice(5),isDelete?null:value);}catch(e){}}")
    # saving work orders: ask the server first, and take what the server kept
    s = rep(s, ".delete(id);continue;\n   }\n   let merged=it.value,done=false,",
               ".delete(id);continue;\n   }\n   if(it.key==='db:workorders'&&typeof v968Pre==='function')await v968Pre(it);\n   let merged=it.value,done=false,")
    s = rep(s, ".eq('updated_at',cur.data.updated_at).select();if(r.error)throw r.error;if(!r.data||!r.data.length)continue;done=true;}\n   }",
               ".eq('updated_at',cur.data.updated_at).select();if(r.error)throw r.error;if(!r.data||!r.data.length)continue;done=true;\n     if(it.key==='db:workorders'&&r.data[0]&&r.data[0].value!==undefined&&!v102DeepEqual(r.data[0].value,merged)){merged=r.data[0].value;cloudMine(id,row.updated_at,merged);}}\n   }\n   if(it.key==='db:workorders')try{v968Post();}catch(e){}")
    # signing out releases this account's locks (before the session ends)
    s = rep(s, " }catch{}\n const sb=cloud.sb;cloud.on=false;\n try{if(sb){if(cloud.chan)",
               " }catch{}\n try{if(cloud.on&&cloud.sb&&cloud.company&&V968.srv!==false)await Promise.race([cloud.sb.rpc('wo_lock_release_mine',{p_company:cloud.company}),new Promise(r=>setTimeout(r,4000))]);}catch{}\n V968.locks.clear();V968.co=null;\n const sb=cloud.sb;cloud.on=false;\n try{if(sb){if(cloud.chan)")
    s = rep(s, "'rb-gray',()=>v9OpenManagement('logs')]]}\n ];", "'rb-gray',()=>v9OpenManagement('logs')],['Locked<br>Work Orders','\U0001F512','rb-gray',()=>v9OpenManagement('locks')]]}\n ];")
    s = rep(s, "function v963Live(){", LATE + "function v963Live(){")
    return s
