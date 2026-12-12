"""1.1.1 - Fuel storage and sync (Stage B). No new storage engine and no new sync engine:

1. The existing V964 local database keeps the Fuel data as one record per list (purchases of a week, miles of a week,
   state mileage of a month, notes, log ...) instead of one record of ~11 MB. A save writes only the lists that changed.
   The one-record form written by 1.1.0 and older is split once, in one transaction; a record written later by an older
   build (after a roll-back) is split again. Code that reads or writes the whole Fuel value keeps working (the value is
   put together on request / split on write).
2. The sync engine is told which Fuel lists changed (cloudNoteFuel) instead of parsing and comparing the whole dataset on
   every save, and a list that arrives from the database is stored as that one list (before: the whole Fuel data was
   parsed and written again for every arriving list).
3. Saves made in the Fuel window no longer pass through the whole-value path, so Ctrl+Z (which watches whole values)
   no longer reverts them; corrections and import undo are done in the Fuel window and are kept in its history.
   The older Fuel Purchases form is unchanged (whole value, Ctrl+Z as before).
4. State mileage lists are read per month (mil<YYYY-MM>) and per year (older data).
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

V964_HELPERS = r"""
 /* V111: Fuel is kept as one record per list (key + \u0001 + list name) */
 const PSEP='\u0001',isPart=k=>/^classic_tms_demo_v2_.+_fuel$/.test(k);
 const pMap=K=>{let m=st.parts.get(K);if(!m){m=new Map();st.parts.set(K,m);}return m;};
 const pAsm=K=>{const m=st.parts.get(K);if(!m)return null;let a=st.asm.get(K);if(a==null){const out=[];for(const [n,j] of m)out.push(JSON.stringify(n)+':'+j);a='{'+out.join(',')+'}';st.asm.set(K,a);}return a;};
 const tellP=(K,n,j)=>{if(bc)try{bc.postMessage({k:K,p:n,v:j});}catch(e){}};
 const pPut=(K,n,j)=>{const m=pMap(K);if(m.get(n)===j)return false;m.set(n,j);st.asm.delete(K);st.rev++;const ik=K+PSEP+n;
  /* durable at once: a copy goes to browser storage when it fits and is removed as soon as the local database has it */
  try{oSet.call(localStorage,ik,j);}catch(e){try{oRem.call(localStorage,ik);}catch(x){}}
  st.dirty.set(ik,j);schedule();tellP(K,n,j);return true;};
 const pDel=(K,n)=>{const m=st.parts.get(K);if(!m||!m.has(n))return false;m.delete(n);st.asm.delete(K);st.rev++;const ik=K+PSEP+n;
  try{oRem.call(localStorage,ik);}catch(x){}st.dirty.set(ik,null);schedule();tellP(K,n,null);return true;};
 const pDrop=K=>{const m=st.parts.get(K);if(!m)return;for(const n of [...m.keys()])pDel(K,n);st.parts.delete(K);st.asm.delete(K);st.rev++;};
 const pSplit=(K,v)=>{let o=null;try{o=JSON.parse(v);}catch(e){}if(!o||typeof o!=='object'||Array.isArray(o))return false;
  const m=pMap(K);for(const n of [...m.keys()])if(!Object.prototype.hasOwnProperty.call(o,n))pDel(K,n);for(const n of Object.keys(o))pPut(K,n,JSON.stringify(o[n]));st.asm.delete(K);return true;};
 const applyP=d=>{const K=d.k,n=String(d.p);if(!isPart(K))return;st.dirty.delete(K+PSEP+n);if(d.v==null){const m=st.parts.get(K);if(m)m.delete(n);}else pMap(K).set(n,String(d.v));st.asm.delete(K);st.rev++;st.rx=(st.rx||0)+1;};
 st.part={on:()=>st.ok,has:K=>st.parts.has(K),names:K=>{const m=st.parts.get(K);return m?[...m.keys()]:[];},get:(K,n)=>{const m=st.parts.get(K);return m&&m.has(n)?m.get(n):null;},
  set:(K,n,j)=>{if(!st.ok||!isPart(K))throw new Error('no local database for '+K);if(st.cache.has(K)){const w=st.cache.get(K);st.cache.delete(K);st.dirty.set(K,null);pSplit(K,w);}return pPut(K,String(n),String(j));},
  del:(K,n)=>pDel(K,String(n)),rev:()=>st.rev,held:K=>{const p=K+PSEP;let n=0;for(const [k,v] of st.dirty){if(k.indexOf(p)!==0)continue;n++;let c=null;try{c=oGet.call(localStorage,k);}catch(e){}if(v===null?c!=null:c!==v)return false;}return n>0;},pending:K=>{const p=K+PSEP;for(const k of st.dirty.keys())if(k.indexOf(p)===0||k===K)return true;return false;},bytes:K=>{let t=0;const m=st.parts.get(K);if(m)for(const j of m.values())t+=j.length;return t;}};
"""

V964_LOAD = r"""    /* V111: Fuel lists. Records "key\u0001list" are the lists; a whole record of the same key (written by 1.1.0 or
       older, or by an older build after a roll-back) is split when it is the newer one, otherwise dropped. */
    {const groups=new Map();
     for(const k of [...all.keys()]){const i=k.indexOf(PSEP);if(i<=0)continue;const K=k.slice(0,i);if(!isPart(K))continue;
      let g=groups.get(K);if(!g){g={m:new Map(),t:0};groups.set(K,g);}g.m.set(k.slice(i+1),all.get(k));g.t=Math.max(g.t,tOf.has(k)?tOf.get(k):Date.now());all.delete(k);}
     for(const K of [...all.keys()]){if(!isPart(K))continue;const g=groups.get(K),wt=tOf.has(K)&&!st.dirty.has(K)?tOf.get(K):Date.now();
      if(g&&g.t>wt){all.delete(K);st.dirty.set(K,null);st.mig.partOldWhole=(st.mig.partOldWhole||0)+1;continue;}
      let o=null;try{o=JSON.parse(all.get(K));}catch(e){}
      if(!o||typeof o!=='object'||Array.isArray(o)){if(g){for(const n of g.m.keys())st.dirty.set(K+PSEP+n,null);groups.delete(K);}continue;}
      const m=new Map();for(const n of Object.keys(o))m.set(n,JSON.stringify(o[n]));
      if(g)for(const n of g.m.keys())if(!m.has(n))st.dirty.set(K+PSEP+n,null);
      for(const [n,j] of m)if(!g||g.m.get(n)!==j)st.dirty.set(K+PSEP+n,j);
      all.delete(K);st.dirty.set(K,null);try{if(oGet.call(localStorage,K)!=null)oRem.call(localStorage,K);}catch(e){}
      groups.set(K,{m,t:Date.now()});st.mig.partSplit=(st.mig.partSplit||0)+1;}
     for(const [K,g] of groups)st.parts.set(K,g.m);}
"""

CLOUD_NOTE_FUEL = r"""
/* V111: the Fuel window names the lists it changed: [name, value, JSON of the value]. Same rules as cloudNote, without
   parsing and comparing the whole Fuel data. */
function cloudNoteFuel(list){
 if(!cloud.on||cloud.applying||!cloud.company)return;
 for(const [name,value,cur] of list){
  const it={company:cloud.company,key:'fuel:'+name,value},id=it.company+'/'+it.key;
  if(it.value===undefined)continue;
  {const bs=cloud.base[id];if(cur!==bs&&bs&&cur.length===bs.length){try{if(v102DeepEqual(it.value,JSON.parse(bs)))cloud.base[id]=cur;}catch(e){}}if(cur===cloud.base[id]){const pj=cloud.pending.get(id);if(pj&&!pj.isLock){if(cloud.inflight&&cloud.inflight.has(id))cloud.pending.set(id,it);else cloud.pending.delete(id);}continue;}}
  it.t=v963Now();cloud.pending.set(id,it);
 }
 cloudOutboxSave();
 clearTimeout(cloud.timer);cloud.timer=setTimeout(cloudFlush,200);
 cloudStatusPaint();
}
"""

def patch(s):
    # ---- V964: parts ----
    s = rep(s, "const OUTBOX='tms_cloud_outbox_v1',META='__v964_meta';",
               "const OUTBOX='tms_cloud_outbox_v1',META='__v964_meta';")
    s = rep(s, "preRemoved:new Set", "parts:new Map(),asm:new Map(),rev:0,preRemoved:new Set")
    # helpers go right after the broadcast channel is defined (they use bc, schedule, oSet ...)
    a = " const tell=(k,v)=>{if(bc)try{bc.postMessage({k,v});}catch(e){}};\n"
    s = rep(s, a, a + V964_HELPERS)
    s = rep(s, "if(bc)bc.onmessage=e=>{const d=e&&e.data;if(!d||typeof d.k!=='string')return;if(!st.ready){early.push(d);return;}if(st.ok)apply(d.k,d.v);};",
               "if(bc)bc.onmessage=e=>{const d=e&&e.data;if(!d||typeof d.k!=='string')return;if(!st.ready){early.push(d);return;}if(st.ok){if(d.p!=null)applyP(d);else apply(d.k,d.v);}};")
    s = rep(s, "st.applyEarly=()=>{const a=early.splice(0);if(st.ok)for(const d of a)apply(d.k,d.v);};",
               "st.applyEarly=()=>{const a=early.splice(0);if(st.ok)for(const d of a){if(d.p!=null)applyP(d);else apply(d.k,d.v);}};")
    # a whole value received from another window of an older build
    s = rep(s, "  if(isBig(k)){st.dirty.delete(k);if(v==null)st.cache.delete(k);else st.cache.set(k,v);}\n  else{if(v==null){if(st.over.has(k))overDrop(k);}",
               "  if(isBig(k)&&isPart(k)&&st.parts.has(k)){/* V111: this window keeps the lists; a whole value from a window of an older build is read again at the next start */}\n"
               "  else if(isBig(k)){st.dirty.delete(k);if(v==null)st.cache.delete(k);else st.cache.set(k,v);}\n  else{if(v==null){if(st.over.has(k))overDrop(k);}")
    s = rep(s, "for(const k of st.cache.keys())s.add(k);return [...s];};",
               "for(const k of st.cache.keys())s.add(k);for(const k of st.parts.keys())s.add(k);return [...s].filter(k=>k.indexOf('\\u0001')<0);};")
    s = rep(s, "   if(st.ok&&isBig(s)&&st.cache.has(s))return st.cache.get(s);\n",
               "   if(st.ok&&st.parts.has(s))return pAsm(s);\n   if(st.ok&&isBig(s)&&st.cache.has(s))return st.cache.get(s);\n")
    s = rep(s, "   if(st.ok&&isBig(s)){v=String(v);\n",
               "   if(st.ok&&isBig(s)){v=String(v);\n"
               "    if(isPart(s)){if(pSplit(s,v)){if(st.cache.has(s)){st.cache.delete(s);st.dirty.set(s,null);schedule();}try{oRem.call(this,s);}catch(e){}return;}pDrop(s);}\n")
    s = rep(s, "   if(st.ok)unrefuse(s);\n   if(st.ok&&(isBig(s)||st.over.has(s))){",
               "   if(st.ok)unrefuse(s);\n   if(st.ok&&st.parts.has(s))pDrop(s);\n   if(st.ok&&(isBig(s)||st.over.has(s))){")
    # a list whose database write failed stays in the browser-storage copy (when it fits) and is written again later
    s = rep(s, " async function flush(){if(busy||!st.ok||!st.dirty.size){return;}busy=true;const batch=new Map(st.dirty);st.dirty.clear();",
               " async function flush(){if(busy||!st.ok||!st.dirty.size){return;}busy=true;st.writing=true;const batch=new Map(st.dirty);st.dirty.clear();")
    s = rep(s, "  finally{busy=false;if(st.dirty.size&&!st.writeErr)schedule();}}",
               "  finally{busy=false;st.writing=false;if(st.dirty.size&&!st.writeErr)schedule();}}")
    s = rep(s, "   for(const [k,v] of batch){if(st.dirty.has(k))continue;if(st.over.has(k)){st.dirty.set(k,v);st.full=true;continue;}",
               "   for(const [k,v] of batch){if(st.dirty.has(k))continue;\n"
               "    if(k.indexOf(PSEP)>0){try{if(v===null)oRem.call(localStorage,k);else oSet.call(localStorage,k,v);}catch(x){st.full=true;}st.dirty.set(k,v);continue;}\n"
               "    if(st.over.has(k)){st.dirty.set(k,v);st.full=true;continue;}")
    # load: remember when each record was written, then build the lists
    s = rep(s, "os=t.objectStore('kv'),out=new Map();const c=os.openCursor();c.onsuccess=()=>{const cur=c.result;if(cur){const r=cur.value;if(r&&typeof r.v==='string'&&(!r.h||r.h===fnv(r.v)))out.set(String(cur.key),r.v);else st.mig.failed++;cur.continue();}",
               "os=t.objectStore('kv'),out=new Map();const c=os.openCursor();c.onsuccess=()=>{const cur=c.result;if(cur){const r=cur.value;if(r&&typeof r.v==='string'&&(!r.h||r.h===fnv(r.v))){out.set(String(cur.key),r.v);tOf.set(String(cur.key),Number(r.t)||0);}else st.mig.failed++;cur.continue();}")
    s = rep(s, "    /* load everything kept in IndexedDB (records that fail their checksum are not used) */\n",
               "    /* load everything kept in IndexedDB (records that fail their checksum are not used) */\n    const tOf=new Map();\n")
    s = rep(s, "    for(const [k,v] of all)st.cache.set(k,v);\n", V964_LOAD + "    for(const [k,v] of all)st.cache.set(k,v);\n")
    # values that came from localStorage while loading are the newest copy
    s = rep(s, "if(v!=null&&all.get(k)!==v){all.set(k,v);st.dirty.set(k,v);st.mig.late++;}",
               "if(v!=null&&all.get(k)!==v){all.set(k,v);tOf.set(k,Date.now());st.dirty.set(k,v);st.mig.late++;}")
    s = rep(s, "if(back&&back.v===v&&back.h===fnv(v)){all.set(k,v);st.mig.verified++;",
               "if(back&&back.v===v&&back.h===fnv(v)){all.set(k,v);tOf.set(k,Date.now());st.mig.verified++;")

    # ---- sync engine: one arriving Fuel list is stored as that list; changed lists are named ----
    s = rep(s, "     const o=cloudLocalRead(S+sfx,{});if(m[1]==='db')for(const k of Object.keys(seed))if(!Array.isArray(o[k]))o[k]=[];\n",
               "     if(m[1]==='fuel'&&window.V964&&V964.part&&V964.part.on()){try{if(isDelete)V964.part.del(S+sfx,m[2]);else V964.part.set(S+sfx,m[2],JSON.stringify(v54Strip(value).v));try{if(typeof aaaTouch==='function')aaaTouch(true);}catch(e){}return;}catch(pe){console.warn('fuel list kept the old way',pe);}}\n"
               "     const o=cloudLocalRead(S+sfx,{});if(m[1]==='db')for(const k of Object.keys(seed))if(!Array.isArray(o[k]))o[k]=[];\n")
    s = rep(s, "\nfunction cloudNote(lsKey,raw){\n", CLOUD_NOTE_FUEL + "function cloudNote(lsKey,raw){\n")

    # ---- Fuel host ----
    s = rep(s, "function fa9Read(){let o=null;try{o=JSON.parse(localStorage.getItem(STORE+'_fuel')||'null');}catch(e){}return o&&typeof o==='object'&&!Array.isArray(o)?o:{};}",
               "const fa9P=()=>{try{const V=window.V964;return V&&V.ok&&V.part?V.part:null;}catch(e){return null;}};\n"
               "function fa9Read(){const P=fa9P(),K=STORE+'_fuel';if(P&&P.has(K)){const r={};for(const n of P.names(K)){try{r[n]=JSON.parse(P.get(K,n));}catch(e){}}return r;}\n"
               " let o=null;try{o=JSON.parse(localStorage.getItem(STORE+'_fuel')||'null');}catch(e){}return o&&typeof o==='object'&&!Array.isArray(o)?o:{};}")
    s = rep(s, " durable:wantServer=>new Promise(res=>{const K=STORE+'_fuel',V=window.V964,mine=fa9LastRaw,t0=Date.now();let loc=false;\n",
               " /* V111: only the named lists are read / written */\n"
               " rev:()=>{const P=fa9P();return P?'p'+P.rev():null;},\n"
               " lists:names=>{const P=fa9P(),K=STORE+'_fuel';if(!P)return null;const o={};for(const n of names){const j=P.get(K,n);if(j!=null){try{o[n]=JSON.parse(j);}catch(e){}}}return o;},\n"
               " writeLists:(o,names)=>{const P=fa9P(),K=STORE+'_fuel';if(!P)return false;const its=[];for(const n of names){if(!(n in o))continue;const j=JSON.stringify(o[n]);if(P.set(K,n,j))its.push([n,o[n],j]);}\n"
               "  fa9LastRaw=null;try{cloudNoteFuel(its);}catch(e){console.warn(e);}try{if(typeof aaaTouch==='function')aaaTouch(false);}catch(e){}try{cloudFlushNow();}catch(e){}return true;},\n"
               " durable:wantServer=>new Promise(res=>{const K=STORE+'_fuel',V=window.V964,mine=fa9LastRaw,t0=Date.now();let loc=false;const P=fa9P(),pend=()=>P?P.pending(K):V.dirty.has(K),clean0=!!P&&!pend();\n")
    s = rep(s, "       else if(!V.dirty.has(K)&&(V.cache.get(K)!==mine||(!V.writeErr&&!V.full&&V.lastWrite>=t0)))loc=true;}",
               "       else if(!pend()&&!V.writing&&((!P&&V.cache.get(K)!==mine)||(!V.writeErr&&!V.full&&(V.lastWrite>=t0||clean0))))loc=true;\n"
               "       /* the local database refused the write: the lists are kept in browser storage and written again later */\n"
               "       else if(P&&V.writeErr&&!V.writing&&age>1000&&P.held(K))loc=true;}")
    s = rep(s, "     if(!loc&&V&&V.ok&&V.dirty.has(K)&&!V.writeErr)V.flush();}catch(e){}\n",
               "     if(!loc&&V&&V.ok&&pend()&&!V.writeErr)V.flush();}catch(e){}\n")
    # state mileage lists per month are read by the Mileage reports too
    s = rep(s, "Object.keys(o).filter(k=>/^mil\\d{4}(-\\d\\d-\\d\\d)?$/.test(k))", "Object.keys(o).filter(k=>/^mil\\d{4}(-\\d\\d(-\\d\\d)?)?$/.test(k))")
    return s
