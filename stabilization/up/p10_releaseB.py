"""Release B (1.0.964): large local data moves from localStorage (about 5 MB per computer) to IndexedDB.

What moves (per company): the company records LSP+company and its _trucks/_listdata/_fuel/_equipment_media_v16 parts,
the local safety copy (tms_local_backup_*), the sync log (tms_sync_log_*) and the review list (tms_sync_review_v1_*).
What stays in localStorage: small settings, record locks (*_wo_edit_lock_*), estimate drafts, and the queue of
unsent changes (tms_cloud_outbox_v1), so that an older app version can still read and send queued changes after a
rollback. If localStorage cannot hold the queue, it is kept in IndexedDB instead (and the app says so).

How it works: one small storage layer is loaded before the app. It keeps the moved keys in memory, so every existing
synchronous read and write keeps working unchanged, and writes each change to IndexedDB in the background (coalesced,
flushed on page hide). Supabase is not touched; it stays the shared database.

Migration (runs at every start, idempotent): each moved key still found in localStorage is copied to IndexedDB, read
back and compared (length + checksum); only then, and only if localStorage still holds the same value, is the
localStorage copy removed. A key present in both is taken from localStorage (it can only have been written by a
version or a moment that did not use IndexedDB, i.e. it is newer). Writes and removals made while IndexedDB is still
loading go to localStorage and are applied on top once it is loaded. An interrupted migration simply runs again.
Nothing is removed before its copy is verified.

Failures: IndexedDB unavailable / blocked / failing -> the app keeps using localStorage exactly as before and the status
says computer storage is limited. A write that fails in both places keeps the change in memory, the status says so,
and the change is still sent to the database when online (no repeated pop-ups; the app keeps working).

Build fixes vs. the first draft: (1) the early script is anchored on the document's first <head> (the file contains
three more inside print templates); (2) a no-op replacement was removed; (3) the two getItem overrides are one;
(4) a write made during migration is never removed or shadowed; (5) a removal made before IndexedDB was ready is not
undone when it loads; (6) the "full" flag clears once a write succeeds again; (7) a write never throws, so a storage
problem does not turn every save into an "Unable to save locally" pop-up; (8) found by test M2: the background write
could be cut off when the window closed or reloaded right after a save, so a save also writes a temporary copy to
browser storage (when it fits) that is removed once the local database has it; (9) found by tests M3/M4: when
browser storage is completely full of other data, even small settings cannot be written (963 then fails at sign-in),
so any small key that does not fit is kept in the local database until it fits again (the upload queue included);
(10) found by the S09c rerun (Dec 7): (9) had no limit, so a page that kept writing to a full browser storage grew
without end (renderer 12 GB; with the previous build, 131,076 one-megabyte writes in 3 s and the page stopped answering).
Values kept only because browser storage is full are now limited by class: data not yet in the database (upload queue,
estimate drafts, local-only estimates) is never refused; the app's own data and settings (classic_tms_*, tms*) get
1 M characters per item and 8 M in total; everything else (display preferences, foreign keys) 1 M per item and 4 M in
total. Rewriting a kept value without making it larger is always allowed. A write over the limit is refused the way a
full browser storage refuses it (QuotaExceededError) and the previous value is kept everywhere, so nothing is removed;
every write of the 'other' class is inside a try block in the app. The status turns red, "Computer storage is full",
and Sync details explain it. A first version with one shared budget let unrelated keys starve the app's user list at
the next sign-in (found by test M14). The key walks for estimate drafts, local-only estimates and edit locks now also
see keys kept in the local database. Tests M13, M14;
(11) found by test M14 (also in 963): estimate changes recovered from a window that is gone (closed while offline,
crash) were merged into the editor but only sent with the next edit; the save now starts as soon as the editor opens.
(12) found while confirming the key walks (Dec 7, test M15): values this layer keeps away from browser storage were
invisible to the app's other windows in the same browser, so with browser storage full a work-order edit lock taken
in one window did not stop a second window. Each window now tells the others (BroadcastChannel) about every such
value and removal; they update their copy and raise the usual 'storage' event. Two more key walks (notification
history / dismissals, old estimate-window heartbeats) use v964Keys(); the build fails if any other walk is left.
(13) found by test M14 in the final gate (Dec 7): with browser storage full, the "window closed" mark of an estimates
window is kept in the local database and that write is cut off by the closing page, so for 6 s the closed window still
looked open and its unsaved estimate changes were kept but not taken over and sent (they were picked up only at a later
start). A window that looks open is now asked directly; one that does not answer within 600 ms is treated as closed.
"""
from p1_sync import rep

EARLY = r"""<script>/* ===== V964: local storage layer (IndexedDB for large data, localStorage for small settings) ===== */
(function(){
 'use strict';
 const SP=Storage.prototype,oGet=SP.getItem,oSet=SP.setItem,oRem=SP.removeItem,LSP='classic_tms_demo_v2_';
 const isBig=k=>{k=String(k);return (k.indexOf(LSP)===0&&k.indexOf('_wo_edit_lock_')<0)||k.indexOf('tms_local_backup_')===0||k.indexOf('tms_sync_log_')===0||k.indexOf('tms_sync_review_v1_')===0;};
 const OUTBOX='tms_cloud_outbox_v1',META='__v964_meta';
 /* over: small keys that did not fit in browser storage (it is full) and are kept in the local database until they fit */
 /* cap (found by the S09c rerun: a page that kept writing to a full browser storage grew the app's memory without limit).
    Values kept here only because browser storage is full are limited by class:
    - pending: data that has not reached the database (upload queue, estimate drafts, local-only estimates): never refused;
    - app: the app's own data and settings (classic_tms_*, tms*): 1 M characters each, 8 M in total;
    - other: everything else (display preferences, foreign keys): 1 M characters each, 4 M in total.
    Rewriting a kept value without making it larger is always allowed. (A single shared budget let unrelated keys
    starve the app's own user list at the next sign-in: test M14.) */
 const CAP={key:1<<20,app:8<<20,other:4<<20};
 const isPending=k=>k===OUTBOX||k.indexOf('estmaker-draft-')===0||k.indexOf('tms937est:')===0;
 const cls=k=>isPending(k)?'pending':(k.indexOf('classic_tms_')===0||k.indexOf('tms')===0)?'app':'other';
 const st={ready:false,ok:false,err:'',cache:new Map(),dirty:new Map(),over:new Set(),overBytes:0,overBy:{pending:0,app:0,other:0},cap:CAP,capped:null,refused:new Set(),db:null,mig:{moved:0,verified:0,kept:0,failed:0,late:0},waiters:[],lastWrite:0,writeErr:'',full:false,persisted:null,dbName:'pcs_tms_local_v1',preRemoved:new Set(),earlyMiss:[],loadMs:0};
 Object.defineProperty(st,'outboxInIdb',{get:()=>st.over.has(OUTBOX),enumerable:true});
 const osz=k=>st.over.has(k)?k.length+(st.cache.get(k)||'').length:0;
 const overPut=(k,v)=>{const d=k.length+v.length-osz(k);st.overBytes+=d;st.overBy[cls(k)]+=d;st.over.add(k);st.cache.set(k,v);};
 const overDrop=k=>{const d=osz(k);st.overBytes-=d;st.overBy[cls(k)]-=d;st.over.delete(k);st.cache.delete(k);};
 const unrefuse=k=>{if(st.refused.delete(k)&&!st.refused.size){st.capped=null;note();}};
 /* a value that does not fit in browser storage: may it be kept here? ('' = yes, else the reason it is refused) */
 const capWhy=(k,v)=>{const c=cls(k);if(c==='pending')return '';
  if(st.over.has(k)&&v.length<=(st.cache.get(k)||'').length)return '';
  if(v.length>CAP.key)return 'item';
  return st.overBy[c]-osz(k)+k.length+v.length>CAP[c]?'total-'+c:'';};
 window.V964=st;
 const T0=(performance&&performance.now)?performance.now():0;
 const fnv=t=>{let h=0x811c9dc5;for(let i=0;i<t.length;i++){h^=t.charCodeAt(i);h=Math.imul(h,0x01000193);}return (h>>>0).toString(36)+':'+t.length;};
 const note=()=>{try{window.dispatchEvent(new Event('v964-storage'));}catch(e){}};
 const done=()=>{st.ready=true;try{st.loadMs=Math.round(performance.now()-T0);}catch(e){}const w=st.waiters.splice(0);w.forEach(f=>{try{f();}catch(e){}});};
 window.v964Ready=()=>st.ready?Promise.resolve():new Promise(r=>{st.waiters.push(r);setTimeout(r,8000);});
 /* every key, including those kept in IndexedDB */
 window.v964Keys=()=>{const s=new Set();try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k!=null)s.add(k);}}catch(e){}for(const k of st.cache.keys())s.add(k);return [...s];};
 const tx=(mode,fn)=>new Promise((res,rej)=>{try{const t=st.db.transaction('kv',mode);const os=t.objectStore('kv');const out=fn(os);t.oncomplete=()=>res(out&&out.result!==undefined?out.result:undefined);t.onerror=()=>rej(t.error||new Error('IndexedDB transaction failed'));t.onabort=()=>rej(t.error||new Error('IndexedDB transaction aborted'));}catch(e){rej(e);}});
 /* background writes: the newest value of each key, written together */
 let timer=null,busy=false;
 function schedule(){if(!st.ok)return;clearTimeout(timer);timer=setTimeout(flush,40);}
 async function flush(){if(busy||!st.ok||!st.dirty.size){return;}busy=true;const batch=new Map(st.dirty);st.dirty.clear();
  try{await tx('readwrite',os=>{for(const [k,v] of batch){if(v===null)os.delete(k);else os.put({v,h:fnv(v),t:Date.now()},k);}});st.lastWrite=Date.now();
   const was=st.writeErr||st.full;st.writeErr='';st.full=false;
   /* the local database has the value: drop the browser-storage copy of the same value (a different one is newer) */
   for(const [k,v] of batch)if(v!==null&&isBig(k)){try{if(oGet.call(localStorage,k)===v)oRem.call(localStorage,k);}catch(e){}}
   if(was)note();}
  catch(e){st.writeErr=String((e&&e.name)||'')+': '+String((e&&e.message)||e);
   /* IndexedDB refused: keep the data in localStorage when it fits, otherwise in memory (and say so) */
   for(const [k,v] of batch){if(st.dirty.has(k))continue;if(st.over.has(k)){st.dirty.set(k,v);st.full=true;continue;}
    try{if(v===null)oRem.call(localStorage,k);else oSet.call(localStorage,k,v);}catch(x){st.dirty.set(k,v);st.full=true;}}
   note();setTimeout(schedule,5000);}
  finally{busy=false;if(st.dirty.size&&!st.writeErr)schedule();}}
 st.flush=flush;
 /* other windows of the app in this browser (found by test M15): browser storage is shared by all windows, but values
    this layer keeps in memory + IndexedDB are not. Each window tells the others about every value it keeps away from
    browser storage (large data, and small keys kept here because browser storage is full) and about its removals, so
    record locks between windows, estimate drafts and the like keep working when storage is full. The receiving window
    updates its copy and raises the same 'storage' event a browser-storage change raises, so the app's own listeners run.
    Large data: the sender writes IndexedDB and a receiver drops its own unsent write of that key (the sender's value is
    newer). Small keys: the receiver writes the change too (the sender may be a closing window). */
 const bc=(()=>{try{return new BroadcastChannel('pcs_tms_v964');}catch(e){return null;}})(),early=[];
 const tell=(k,v)=>{if(bc)try{bc.postMessage({k,v});}catch(e){}};
 const apply=(k,v)=>{const old=st.cache.has(k)?st.cache.get(k):oGet.call(localStorage,k);
  if(isBig(k)){st.dirty.delete(k);if(v==null)st.cache.delete(k);else st.cache.set(k,v);}
  else{if(v==null){if(st.over.has(k))overDrop(k);}else{overPut(k,v);unrefuse(k);}
   /* small keys: this window also writes the change to the local database, so it is not lost when the sending window
      is closing and its own write is cut off (a lock released by closing the window, an estimates window's closing mark) */
   st.dirty.set(k,v);schedule();}
  st.rx=(st.rx||0)+1;
  try{window.dispatchEvent(new StorageEvent('storage',{key:k,oldValue:old,newValue:v,url:location.href,storageArea:localStorage}));}catch(e){}};
 if(bc)bc.onmessage=e=>{const d=e&&e.data;if(!d||typeof d.k!=='string')return;if(!st.ready){early.push(d);return;}if(st.ok)apply(d.k,d.v);};
 st.applyEarly=()=>{const a=early.splice(0);if(st.ok)for(const d of a)apply(d.k,d.v);};
 /* another window wrote a small key to browser storage: that value is newer than one kept here */
 addEventListener('storage',ev=>{try{if(st.ok&&ev.storageArea===localStorage&&ev.key!=null&&ev.newValue!=null&&st.over.has(ev.key)&&ev.isTrusted)overDrop(ev.key);}catch(e){}});
 addEventListener('pagehide',()=>{flush();});document.addEventListener('visibilitychange',()=>{if(document.hidden)flush();});
 SP.getItem=function(k){
  if(this===localStorage){const s=String(k);
   if(st.ok&&isBig(s)&&st.cache.has(s))return st.cache.get(s);
   if(st.ok&&st.over.has(s))return st.cache.has(s)?st.cache.get(s):null;
   if(!st.ready&&isBig(s)){const v=oGet.call(this,k);if(v==null&&st.earlyMiss.length<20)st.earlyMiss.push(s);return v;}}
  return oGet.call(this,k);};
 SP.setItem=function(k,v){
  if(this===localStorage){const s=String(k);
   if(st.ok&&isBig(s)){v=String(v);
    /* durable at once, like before: a copy goes to browser storage when it fits and is removed as soon as the local
       database has the value (closing or reloading right after a save cannot lose it). When it does not fit, an older
       copy there is removed so that it can never be taken for newer. */
    try{oSet.call(this,s,v);}catch(e){try{oRem.call(this,s);}catch(x){}}
    st.cache.set(s,v);st.dirty.set(s,v);schedule();tell(s,v);return;}
   if(st.ok){v=String(v);
    /* small keys stay in browser storage; when it is full (e.g. the upload queue on a computer whose storage is
       full of other data) the key is kept in the local database instead, and moves back with the next write that fits */
    try{oSet.call(this,s,v);unrefuse(s);if(st.over.has(s)){overDrop(s);st.dirty.set(s,null);schedule();note();}return;}
    catch(e){const why=capWhy(s,v);
     /* over the limit: refuse like a full browser storage does (the error is thrown), and keep the previous value
        everywhere - nothing is removed */
     if(why){st.refused.add(s);st.capped={n:(st.capped?st.capped.n:0)+1,key:s.slice(0,60),why,at:Date.now()};note();throw e;}
     try{oRem.call(this,s);}catch(x){}const nw=!st.over.has(s);overPut(s,v);unrefuse(s);st.dirty.set(s,v);schedule();tell(s,v);if(nw)note();return;}}
   if(!st.ready&&isBig(s))st.preRemoved.delete(s);}
  return oSet.call(this,k,v);};
 SP.removeItem=function(k){
  if(this===localStorage){const s=String(k);
   if(st.ok)unrefuse(s);
   if(st.ok&&(isBig(s)||st.over.has(s))){if(st.over.has(s))overDrop(s);else st.cache.delete(s);st.dirty.set(s,null);schedule();tell(s,null);}
   else if(!st.ready&&isBig(s))st.preRemoved.add(s);}
  return oRem.call(this,k);};
 /* open, load, migrate */
 function fail(why){if(st.ready)return;st.ok=false;st.err=why;st.cache.clear();done();note();}
 try{
  if(!window.indexedDB){fail('IndexedDB is not available in this browser');return;}
  const rq=indexedDB.open(st.dbName,1);
  rq.onupgradeneeded=()=>{try{const d=rq.result;if(!d.objectStoreNames.contains('kv'))d.createObjectStore('kv');}catch(e){}};
  rq.onblocked=()=>fail('IndexedDB is blocked by another open copy of the app');
  rq.onerror=()=>fail('IndexedDB could not be opened ('+String(rq.error&&rq.error.message||rq.error)+')');
  rq.onsuccess=async()=>{
   if(st.ready){try{rq.result.close();}catch(e){}return;}
   st.db=rq.result;st.db.onversionchange=()=>{try{st.db.close();}catch(e){}};
   try{
    /* load everything kept in IndexedDB (records that fail their checksum are not used) */
    const all=await new Promise((res,rej)=>{const t=st.db.transaction('kv','readonly'),os=t.objectStore('kv'),out=new Map();const c=os.openCursor();c.onsuccess=()=>{const cur=c.result;if(cur){const r=cur.value;if(r&&typeof r.v==='string'&&(!r.h||r.h===fnv(r.v)))out.set(String(cur.key),r.v);else st.mig.failed++;cur.continue();}};t.oncomplete=()=>res(out);t.onerror=()=>rej(t.error);});
    all.delete(META);
    /* migrate: copy, read back, compare, then free localStorage (only if it still holds the same value) */
    const ls=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&isBig(k))ls.push(k);}
    for(const k of ls){const v=oGet.call(localStorage,k);if(v==null)continue;
     try{await tx('readwrite',os=>os.put({v,h:fnv(v),t:Date.now()},k));
      const back=await tx('readonly',os=>os.get(k));
      if(back&&back.v===v&&back.h===fnv(v)){all.set(k,v);st.mig.verified++;if(oGet.call(localStorage,k)===v){oRem.call(localStorage,k);st.mig.moved++;}}
      else{st.mig.failed++;st.mig.kept++;}}
     catch(e){st.mig.failed++;st.mig.kept++;st.err='moving '+k.slice(0,40)+' failed: '+String(e&&e.message||e);}}
    /* anything still in localStorage (written while loading, or not movable) is the newest copy: use it */
    for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&isBig(k)){const v=oGet.call(localStorage,k);if(v!=null&&all.get(k)!==v){all.set(k,v);st.dirty.set(k,v);st.mig.late++;}}}
    /* removals made while loading win over the loaded copy */
    for(const k of st.preRemoved)if(oGet.call(localStorage,k)==null&&all.has(k)){all.delete(k);st.dirty.set(k,null);}
    st.preRemoved.clear();
    /* small keys found in the local database were kept there because browser storage was full: still valid unless
       browser storage now has the key (written later, e.g. by an older version after a rollback) */
    for(const k of [...all.keys()])if(!isBig(k)){if(oGet.call(localStorage,k)==null)st.over.add(k);else{all.delete(k);st.dirty.set(k,null);}}
    for(const [k,v] of all)st.cache.set(k,v);
    st.overBytes=0;st.overBy={pending:0,app:0,other:0};for(const k of st.over){const d=k.length+(st.cache.get(k)||'').length;st.overBytes+=d;st.overBy[cls(k)]+=d;}
    try{await tx('readwrite',os=>os.put({v:JSON.stringify({at:new Date().toISOString(),mig:st.mig}),h:'',t:Date.now()},META));}catch(e){}
    st.ok=true;done();st.applyEarly();note();if(st.dirty.size)schedule();
    try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().then(p=>{st.persisted=p;note();}).catch(()=>{});}catch(e){}
   }catch(e){fail('IndexedDB could not be read ('+String(e&&e.message||e)+')');}
  };
 }catch(e){fail('IndexedDB error ('+String(e&&e.message||e)+')');}
})();
</script>"""


def patch(s):
    # (1) anchor on the document's own <head> (the file also builds print pages that contain "<head>")
    i = s.find('<head>')
    assert 0 <= i < 200 and s[:i].lstrip().lower().startswith('<!doctype html>'), 'document <head> not found at the top'
    s = s[:i + 6] + '\n' + EARLY + s[i + 6:]
    assert s.count('V964: local storage layer') == 1, 'early script not inserted'
    # key listings include keys kept in IndexedDB
    s = rep(s, "const localKeys=Object.keys(localStorage).filter(k=>k.indexOf(LSP+company)===0&&k.indexOf('_wo_edit_lock_')<0);",
               "const localKeys=(window.v964Keys?v964Keys():Object.keys(localStorage)).filter(k=>k.indexOf(LSP+company)===0&&k.indexOf('_wo_edit_lock_')<0);")
    s = rep(s, "try{for(const k of Object.keys(localStorage))if((k.indexOf(LSP+company)===0&&!migrate",
               "try{for(const k of (window.v964Keys?v964Keys():Object.keys(localStorage)))if((k.indexOf(LSP+company)===0&&!migrate")
    s = rep(s, "Object.keys(localStorage).filter(k=>k.indexOf('classic_tms_demo_v2_')===0).forEach(k=>localStorage.removeItem(k));",
               "(window.v964Keys?v964Keys():Object.keys(localStorage)).filter(k=>k.indexOf('classic_tms_demo_v2_')===0).forEach(k=>localStorage.removeItem(k));")
    assert s.count('Object.keys(localStorage)') == 3, 'unexpected Object.keys(localStorage) left'  # the 3 fallbacks above
    # key walks that must also see keys kept in the local database (estimate drafts, local estimates, edit locks): test M14
    for a, b in (("lkeys(pre){const p=ESTB.lk(pre),o=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.indexOf(p)===0)",
                  "lkeys(pre){const p=ESTB.lk(pre),o=[];for(const k of v964Keys()){if(k&&k.indexOf(p)===0)"),
                 ("const loc=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i),p='tms937est:'+activeCompany+':est:';",
                  "const loc=[];for(const k of v964Keys()){const p='tms937est:'+activeCompany+':est:';"),
                 ("for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k!==mine&&(k===pre||k.indexOf(pre+'-')===0))keys.push(k);}",
                  "for(const k of v964Keys()){if(k&&k!==mine&&(k===pre||k.indexOf(pre+'-')===0))keys.push(k);}"),
                 ("for(let i=localStorage.length-1;i>=0;i--){const k=localStorage.key(i);if(!k||k.indexOf('_wo_edit_lock_')<0)continue;",
                  "for(const k of v964Keys()){if(!k||k.indexOf('_wo_edit_lock_')<0)continue;"),
                 ("try{for(let i=localStorage.length-1;i>=0;i--){const k=localStorage.key(i);if(k&&k.indexOf('_wo_edit_lock_')>=0){",
                  "try{for(const k of v964Keys()){if(k&&k.indexOf('_wo_edit_lock_')>=0){"),
                 # notification history / dismissals (per user) and old estimate-window heartbeats: test M15
                 ("try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.toLowerCase().indexOf(pre)===0&&k.toLowerCase().endsWith('_'+(u||'u')))out.push(k);}}",
                  "try{for(const k of v964Keys()){if(k&&k.toLowerCase().indexOf(pre)===0&&k.toLowerCase().endsWith('_'+(u||'u')))out.push(k);}}"),
                 ("for(let i=localStorage.length-1;i>=0;i--){const k=localStorage.key(i);if(k&&k.indexOf('tms937-alive:')===0&&",
                  "for(const k of v964Keys()){if(k&&k.indexOf('tms937-alive:')===0&&")):
        s = rep(s, a, b)
    # every remaining walk over localStorage.key() must be the storage layer's own (it walks the real localStorage on purpose)
    assert s.count('localStorage.key(') == EARLY.count('localStorage.key('), 'a key walk still misses keys kept in the local database'
    # walks that run while the page is still loading cannot see keys kept in the local database yet: run them again
    # once it is loaded (expired or broken edit locks left on this computer; old estimate-window heartbeats). Valid locks,
    # also those of the same user's other windows, are never touched.
    s = rep(s, "v70ReleaseAllLocks();\n{const prevLF=logoutFinish;",
            "v70ReleaseAllLocks();\n"
            "try{if(window.v964Ready)v964Ready().then(()=>{try{for(const k of v964Keys()){if(!k||k.indexOf('_wo_edit_lock_')<0)continue;"
            "let o=null;try{o=JSON.parse(localStorage.getItem(k)||'null');}catch(e){}if(o&&o.token===v16WOInstance)continue;"
            "if(!o||Number(o.expires)<=Date.now())localStorage.removeItem(k);}}catch(e){}});}catch(e){}\n"
            "{const prevLF=logoutFinish;")
    s = rep(s, "window.addEventListener('pagehide',()=>{try{localStorage.setItem(estAliveK(EST.session),String(-Date.now()));}catch(e){}});",
            "try{if(window.v964Ready)v964Ready().then(()=>{try{for(const k of v964Keys()){if(k&&k.indexOf('tms937-alive:')===0&&Date.now()-Math.abs(+localStorage.getItem(k)||0)>86400000)localStorage.removeItem(k);}}catch(e){}});}catch(e){}\n"
            "window.addEventListener('pagehide',()=>{try{localStorage.setItem(estAliveK(EST.session),String(-Date.now()));}catch(e){}});")
    # estimates: a draft left by a window that was just closed looked "still open" for up to 6 s when its closing mark could
    # not be stored (browser storage full: the mark goes to the local database and that write is cut off by the closing
    # page; a crash leaves no mark at all), so its changes were kept but not taken over (found by test M14 in the final
    # gate). A window that looks open is now asked directly (BroadcastChannel); only a window that answers keeps its draft.
    s = rep(s, "setInterval(()=>{try{localStorage.setItem(estAliveK(EST.session),String(Date.now()));}catch(e){}},2000);",
            "const estBC=(()=>{try{return new BroadcastChannel('pcs_tms_est_alive');}catch(e){return null;}})();\n"
            "if(estBC)estBC.onmessage=e=>{const d=e&&e.data;if(d&&d.ask&&d.ask===EST.session)try{estBC.postMessage({alive:d.ask,id:d.id});}catch(x){}};\n"
            "/* is the window with editing session s really still open? (it answers within 600 ms; without BroadcastChannel: assume yes, as before) */\n"
            "function estConfirmAlive(s){if(!estBC)return Promise.resolve(true);return new Promise(res=>{let c=null;const id=Math.random().toString(36).slice(2);"
            "const end=v=>{clearTimeout(t);try{c&&c.close();}catch(e){}res(v);};const t=setTimeout(()=>end(false),600);"
            "try{c=new BroadcastChannel('pcs_tms_est_alive');c.onmessage=e=>{const d=e&&e.data;if(d&&d.alive===s&&d.id===id)end(true);};c.postMessage({ask:s,id});}catch(e){end(true);}});}\n"
            "setInterval(()=>{try{localStorage.setItem(estAliveK(EST.session),String(Date.now()));}catch(e){}},2000);")
    s = rep(s, "  const items=d&&d.v937&&d.items||{};let alive=false;const ok=[];",
            "  const items=d&&d.v937&&d.items||{};let alive=false;const ok=[];\n  const live=!!(d&&estLocalState(d.session)==='alive'&&await estConfirmAlive(d.session));")
    s = rep(s, "   if(estLocalState(d.session)==='alive'){alive=true;continue;} /* that window is still open */",
            "   if(live){alive=true;continue;} /* that window is still open (it answered) */")
    # estimates: changes recovered from a window that is gone (closed offline, crash) were merged into the editor but only
    # sent with the next edit, so they could sit unsaved with nothing on screen saying so (also in 963): start the save
    # right after the editor opens (test M14)
    s = rep(s, "if (adapter.mergeDraft) { const r = adapter.mergeDraft(d, S); if (r && r.dirty) { S = r.state; dirty = true; } }",
               "if (adapter.mergeDraft) { const r = adapter.mergeDraft(d, S); if (r && r.dirty) { S = r.state; dirty = true; setTimeout(() => { try { if (dirty) autosave(); } catch (e) { } }, 0); } }")
    # sign-in waits until local storage is loaded (normally ~0.1 s after the page opens)
    s = rep(s, "   const a=await sb.auth.signInWithPassword({email,password:pwd});",
               "   try{if(window.v964Ready)await v964Ready();}catch(e){}\n   const a=await sb.auth.signInWithPassword({email,password:pwd});")
    # status: storage problems of the local database are shown next to the sync state
    s = rep(s, " if(C.saving.length)t+=' · saving '+C.saving.length+' choice'+(C.saving.length===1?'':'s');",
               " {const V=window.V964;if(V&&V.ready&&V.capped){t+=' · Computer storage is full — some settings were not kept on this computer'+(p?'; changes waiting to upload are kept':'');col='#c00';}else if(V&&V.ready){if(V.full){t+=' · computer storage is full, newest changes are only in this window'+(p?'':' (all saved in the database)');if(col==='#1a7f37'||col==='#1d5fa8')col='#a15c00';}"
               "else if(!V.ok&&V.err){t+=' · computer storage limited';if(col==='#1a7f37')col='#a15c00';}}}\n"
               " if(C.saving.length)t+=' · saving '+C.saving.length+' choice'+(C.saving.length===1?'':'s');")
    # Sync details: one row on where local data is kept and how the move went
    s = rep(s, " const files=cloud.fileErr?row('Attachments',esc(cloud.fileErr),'Problem','w'):'';",
               " const V4=window.V964;let ldb='';if(V4&&V4.ready){const mg=V4.mig||{};const mv=mg.moved?' '+mg.moved+' item(s) moved from the older browser storage and verified.':'';"
               "if(V4.capped)ldb=row('Local database','Computer storage is full: '+V4.capped.n+' setting value(s) could not be kept on this computer (limit '+Math.round(V4.cap.key/1048576)+' M characters per item; items that do not fit in browser storage: '+Math.round(V4.cap.app/1048576)+' M for the data of the app, '+Math.round(V4.cap.other/1048576)+' M for other settings). Nothing already kept was removed. Changes waiting to upload and unsaved estimates are always kept. To make room, clear other data saved by this browser for this site or other sites.','Full','r');else if(V4.full)ldb=row('Local database','Could not write to this computer ('+esc(V4.writeErr||'storage full')+'). The newest changes are only in this window'+(C.pend.length?' — keep the app open until they upload.':'; they are saved in the database.'),'Full','r');"
               "else if(!V4.ok)ldb=row('Local database','Not available ('+esc(V4.err)+'). The app uses the older, smaller browser storage instead.','Limited','w');"
               "else ldb=row('Local database','Large data (records, safety copy, sync log) is kept in the app\\'s local database'+(V4.persisted?', protected from automatic clean-up':'')+'.'+mv+(V4.over&&V4.over.size?' The older browser storage is full, so '+(V4.outboxInIdb?'changes waiting to upload and ':'')+V4.over.size+' small setting(s) are kept there too.':'')+(mg.failed?' '+mg.failed+' item(s) could not be moved and stay in the older storage.':''),'OK',mg.failed?'w':'g');}\n"
               " const files=cloud.fileErr?row('Attachments',esc(cloud.fileErr),'Problem','w'):'';")
    s = rep(s, "${lastOk}${disk}${files}", "${lastOk}${disk}${ldb}${files}")
    # repaint the status when the storage layer reports a change
    s = rep(s, "function v963Live(){", "window.addEventListener('v964-storage',()=>{try{cloudStatusPaint();}catch(e){}});\nfunction v963Live(){")
    return s
