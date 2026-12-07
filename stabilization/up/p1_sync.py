"""Stage 1 (1.0.955): data-safety changes inside the existing sync core. Each change is a targeted, asserted
replacement; nothing else in the core is touched."""
def rep(s, old, new, n=1):
    c = s.count(old)
    assert c == n, (c, old[:120])
    return s.replace(old, new)

def patch(s):
    # S-09: the outbox keeps queued deletions, the base each change was made from, and who made it; entries that
    # belong to another company or another sign-in on this computer are carried over instead of being dropped;
    # a failure to store it is reported instead of being ignored.
    s = rep(s, "function cloudOutboxSave(){try{const o={};for(const [id,it] of cloud.pending)if(!it.isLock)o[id]=it;cloudRawSet.call(localStorage,OUTBOX,JSON.stringify(o));}catch(e){}}",
        "function cloudOutboxForeign(){if(cloud.outboxForeign&&cloud.outboxForeignCo===cloud.company+'|'+cloud.me)return cloud.outboxForeign;const f={};try{const o=JSON.parse(localStorage.getItem(OUTBOX)||'{}')||{};for(const [id,it] of Object.entries(o)){if(!it)continue;if((it.company!==cloud.company&&it.company!=='_global')||(it.u&&cloud.me&&it.u!==cloud.me))f[id]=it;}}catch(e){}cloud.outboxForeign=f;cloud.outboxForeignCo=cloud.company+'|'+cloud.me;return f;}\n"
        "function cloudOutboxSave(){try{const o=Object.assign({},cloudOutboxForeign());for(const [id,it] of cloud.pending){if(it.isLock&&!(it.del&&String(it.key||'').indexOf('lock:')!==0))continue;const e=Object.assign({},it);if(!e.isLock&&e.b===undefined)e.b=cloud.base[id]===undefined?null:cloud.base[id];if(!e.u)e.u=cloud.me||'';o[id]=e;}cloudRawSet.call(localStorage,OUTBOX,JSON.stringify(o));if(cloud.outboxErr){cloud.outboxErr='';try{cloudStatusPaint();}catch(x){}}}catch(e){cloud.outboxErr=(e&&(e.name==='QuotaExceededError'||e.code===22))?'This computer\\'s storage is full, so changes waiting to upload could not be kept on disk. Keep the app open until it says Synced.':'Changes waiting to upload could not be kept on disk ('+((e&&e.message)||e)+').';try{cloudStatusPaint();}catch(x){}}}")
    # S-03 / S-05: the merge reports both values of a same-field conflict, and an edit to a record that was
    # deleted on the server is no longer silently re-created (it is reported so the user can restore it).
    s = rep(s, "let cloudDeletionEvents=[];", "let cloudDeletionEvents=[];\nlet cloudDeleteConflictEvents=[];")
    s = rep(s, "    if(touched.length)try{cloudFieldConflictEvents.push({id:k,fields:touched,record:merged});}catch(e){}",
        "    if(touched.length)try{cloudFieldConflictEvents.push({id:k,fields:touched,record:merged,mine:Object.fromEntries(touched.map(f=>[f,v[f]])),theirs:Object.fromEntries(touched.map(f=>[f,rv[f]]))});}catch(e){}")
    s = rep(s, "  if(!bm.has(k)||!v102DeepEqual(bm.get(k),v))res.set(k,v);\n }\n /* V826",
        "  if(bm.has(k)&&!rm.has(k)&&!v102DeepEqual(bm.get(k),v)){/* V955: deleted on the server, edited here -- do not bring it back silently */try{cloudDeleteConflictEvents.push({id:k,record:v});}catch(e){}continue;}\n  if(!bm.has(k)||!v102DeepEqual(bm.get(k),v))res.set(k,v);\n }\n /* V826")
    # S-10: rows of one invoice are matched by unit AND by which occurrence of that unit they are, so two
    # charge rows for the same unit (continuation rows) are never collapsed into one by a merge.
    s = rep(s, " const key=l=>String(l&&l.unit);\n const b=Array.isArray(base)?base:[],bm=new Map(b.map(x=>[key(x),x])),lm=new Map(local.map(x=>[key(x),x])),rm=new Map(remote.map(x=>[key(x),x]));",
        " const keyed=a=>{const c={};return a.map(x=>{const u=String(x&&x.unit);c[u]=(c[u]||0)+1;return [c[u]>1?u+'#'+c[u]:u,x];});};\n const b=Array.isArray(base)?base:[],bm=new Map(keyed(b)),lm=new Map(keyed(local)),rm=new Map(keyed(remote));")
    # S-06: going back to exactly what the server has removes the waiting change (unless it is being sent right now,
    # in which case the way back is queued so it follows the change that is in flight). Status from the real state.
    s = rep(s, "  {const cur=JSON.stringify(it.value),bs=cloud.base[id];if(cur===bs)continue;",
        "  {const cur=JSON.stringify(it.value),bs=cloud.base[id];if(cur===bs){const pj=cloud.pending.get(id);if(pj&&!pj.isLock){if(cloud.inflight&&cloud.inflight.has(id))cloud.pending.set(id,it);else cloud.pending.delete(id);}continue;}")
    s = rep(s, " cloudOutboxSave();\n clearTimeout(cloud.timer);cloud.timer=setTimeout(cloudFlush,lockHit?120:200);\n cloudStat('☁ Saving…');\n}",
        " cloudOutboxSave();\n clearTimeout(cloud.timer);cloud.timer=setTimeout(cloudFlush,lockHit?120:200);\n cloudStatusPaint();\n}")
    # cloudFlush: always send the newest waiting version of a list; mark it as in flight; merge from the base the
    # change was made from; merge map-style settings entry by entry; never fall back to an unconditional overwrite.
    s = rep(s, " let failed=false;\n for(const [id,it] of jobs){\n",
        " let failed=false,contended=false;cloudDeleteConflictEvents=[];\n for(let [id,it] of jobs){\n  {const cur0=cloud.pending.get(id);if(!cur0)continue;it=cur0;}\n  (cloud.inflight||(cloud.inflight=new Set())).add(id);\n")
    s = rep(s, "if(remote!=null&&Array.isArray(it.value)){let b0=null;try{b0=JSON.parse(cloud.base[id]||'null')}catch{}const beforeR=cloudRenumberEvents.length,beforeC=cloudFieldConflictEvents.length,beforeD=cloudDeletionEvents.length;merged=cloudMerge(b0,it.value,remote,it.key);",
        "if(remote!=null&&Array.isArray(it.value)){let b0=null;try{b0=JSON.parse((it.b!=null?it.b:cloud.base[id])||'null')}catch{}const beforeR=cloudRenumberEvents.length,beforeC=cloudFieldConflictEvents.length,beforeD=cloudDeletionEvents.length,beforeX=cloudDeleteConflictEvents.length;merged=cloudMerge(b0,it.value,remote,it.key);if(cloudDeleteConflictEvents.length>beforeX)delConf=delConf.concat(cloudDeleteConflictEvents.slice(beforeX));")
    s = rep(s, "   let merged=it.value,done=false,renumbered=[],conflicted=[],remoteN=null;\n   for(let attempt=0;attempt<6&&!done;attempt++){",
        "   let merged=it.value,done=false,renumbered=[],conflicted=[],remoteN=null,delConf=[];\n   for(let attempt=0;attempt<6&&!done;attempt++){delConf=[];")
    s = rep(s, "    if(remote!=null&&JSON.stringify(merged).indexOf('\"remote\":1')>=0)merged=v54Rehydrate(merged,remote);",
        "    if(remote!=null&&it.value&&typeof it.value==='object'&&!Array.isArray(it.value)&&cloudIsMapKey(it.key)){let b0=null;try{b0=JSON.parse((it.b!=null?it.b:cloud.base[id])||'null')}catch{}const beforeC=cloudFieldConflictEvents.length;merged=cloudMergeMap(b0,it.value,remote,it.key);if(cloudFieldConflictEvents.length>beforeC)conflicted=conflicted.concat(cloudFieldConflictEvents.slice(beforeC));}\n    if(remote!=null&&JSON.stringify(merged).indexOf('\"remote\":1')>=0)merged=v54Rehydrate(merged,remote);")
    s = rep(s, "   if(!done){const ua=new Date().toISOString();cloudMine(id,ua,merged);const r=await cloud.sb.from('kv_store').upsert({company:it.company,key:it.key,value:merged,updated_by:cloud.me,updated_at:ua},{onConflict:'company,key'});if(r.error)throw r.error;}\n   cloud.base[id]=JSON.stringify(merged);delete cloud.fails[id];",
        "   if(!done){/* V955: other computers kept saving this list. Never overwrite it without the version check:\n      the change stays waiting and is tried again shortly. */cloud.contend=cloud.contend||{};cloud.contend[id]=(cloud.contend[id]||0)+1;contended=true;try{cloudSyncLog({key:it.key,baseN,localN,err:'busy: the list changed on the server during 6 tries in a row; waiting and trying again ('+cloud.contend[id]+')'});}catch(e){}continue;}\n   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();delete cloud.fails[id];if(cloud.contend)delete cloud.contend[id];")
    s = rep(s, "    for(const ev of conflicted){try{v58LogConflict(grp,ev.id,ev.fields);}catch(e){}}\n   }",
        "    for(const ev of conflicted){try{v58LogConflict(grp,ev.id,ev.fields);}catch(e){}try{cloudConflictKeep(it.key,ev,'field');}catch(e){}}\n   }\n   for(const ev of delConf){try{cloudConflictKeep(it.key,ev,'deleted');}catch(e){}}")
    s = rep(s, "  }catch(err){cloud.lastErr=(err&&err.message)||String(err);cloud.fails[id]=(cloud.fails[id]||0)+1;if(cloud.fails[id]<4)failed=true;try{cloudSyncLog({key:it.key,baseN,localN,err:cloud.lastErr});}catch(e){}}\n }",
        "  }catch(err){cloud.lastErr=(err&&err.message)||String(err);cloud.fails[id]=(cloud.fails[id]||0)+1;if(cloud.fails[id]<4)failed=true;try{cloudSyncLog({key:it.key,baseN,localN,err:cloud.lastErr});}catch(e){}}\n  finally{try{cloud.inflight.delete(id);}catch(e){}}\n }")
    s = rep(s, " if(failed){cloudStat('☁ Offline — will retry',true);clearTimeout(cloud.retry);cloud.retry=setTimeout(cloudFlush,5000);}\n else{const bad=Object.keys(cloud.fails).filter(k=>cloud.fails[k]>=4&&cloud.pending.has(k));if(bad.length)cloudStat('☁ Some changes did not save — click here',true);else cloudStat('☁ Synced');if(cloud.uiData)cloudSchedUi();}",
        " cloud.offline=failed;cloud.contended=contended;\n if(failed){clearTimeout(cloud.retry);cloud.retry=setTimeout(cloudFlush,5000);}\n else if(contended){clearTimeout(cloud.retry);cloud.retry=setTimeout(cloudFlush,600+Math.floor(Math.random()*1800));}\n if(!failed&&cloud.uiData)cloudSchedUi();\n cloudStatusPaint();")
    # S-08: files and live-feed state are shown as they are, not as "Synced"
    s = rep(s, "  cloudStat('☁ Synced');try{v46Refresh();}catch(e){}try{setTimeout(()=>{tfPre=false;tfPrefetch();},2500);}catch(e){}",
        "  cloud.fileErr='';cloudStatusPaint();try{v46Refresh();}catch(e){}try{setTimeout(()=>{tfPre=false;tfPrefetch();},2500);}catch(e){}")
    s = rep(s, " }catch(e){cloudStat('☁ Synced');}\n}\nfunction cloudRestoreOutbox(){",
        " }catch(e){cloud.fileErr='Some files could not be loaded ('+((e&&e.message)||e)+').';cloudStatusPaint();}\n}\nfunction cloudRestoreOutbox(){")
    s = rep(s, "  if(st==='SUBSCRIBED'){cloudStat('☁ Live');clearTimeout(cloud.reconnTimer);cloud.reconnDelay=0;cloudResync();}\n  else if(st==='CHANNEL_ERROR'||st==='TIMED_OUT'||st==='CLOSED'){cloudStat('☁ Live updates paused',true);cloudScheduleReconnect();}",
        "  if(st==='SUBSCRIBED'){cloud.live=true;cloudStatusPaint();clearTimeout(cloud.reconnTimer);cloud.reconnDelay=0;cloudResync();}\n  else if(st==='CHANNEL_ERROR'||st==='TIMED_OUT'||st==='CLOSED'){cloud.live=false;cloudStatusPaint();cloudScheduleReconnect();}")
    # S-02 / S-09: restoring waiting changes after a restart re-bases each one on what the server has now
    # (from the base it was made from) BEFORE it is shown or sent; another sign-in's changes stay on disk untouched;
    # queued deletions are restored too.
    a = s.index("function cloudRestoreOutbox(){"); b = s.index("function cloudReport(){", a)
    old = s[a:b]
    assert "cloudApply(it.company,it.key,it.value,false);" in old
    s = s[:a] + """function cloudRestoreOutbox(){
 let o={};try{o=JSON.parse(localStorage.getItem(OUTBOX)||'{}')||{}}catch{}
 cloud.outboxForeign=null;
 let n=0,held=0;for(const [id,it] of Object.entries(o)){if(!it)continue;if(it.company!==cloud.company&&it.company!=='_global')continue;
  /* V955: changes saved on this computer by a different sign-in are not sent under this account */
  if(it.u&&cloud.me&&it.u!==cloud.me){held++;continue;}
  if(it.del){cloud.pending.set(id,it);try{cloudApply(it.company,it.key,null,true);}catch(e){}n++;continue;}
  /* V955: re-base on the server's current copy, from the base the change was made from, before showing or sending it
     (V140 note: the restored value is applied right away so the screen shows the change, not a stale snapshot) */
  let v=it.value;
  if(it.b!=null&&cloud.base[id]!=null){try{v=cloudRebase(JSON.parse(it.b),it.value,JSON.parse(cloud.base[id]),it.key);}catch(e){v=it.value;}}
  const job=Object.assign({},it,{value:v});delete job.b;
  cloud.pending.set(id,job);
  try{cloudApply(it.company,it.key,v,false);}catch(e){}
 n++;}
 cloud.heldOther=held;
 if(n){cloud.uiData=true;clearTimeout(cloud.timer);cloud.timer=setTimeout(cloudFlush,300);}
 try{cloudOutboxSave();}catch(e){}
}
""" + s[b:]
    # S-12: a slow full re-check can no longer paint an older copy over a list this computer has just saved or received
    s = rep(s, "  const r=await cloud.sb.from('kv_store').select('company,key,value').in('company',[cloud.company,'_global']).not('key','like','media:%');\n  if(r.error)return;\n  let any=false;\n  for(const row of r.data||[]){\n   const id=row.company+'/'+row.key;\n   if(cloud.pending.has(id))continue;",
        "  const t0=Date.now();\n  const r=await cloud.sb.from('kv_store').select('company,key,value').in('company',[cloud.company,'_global']).not('key','like','media:%').not('key','like','est:%').not('key','like','elock:%').not('key','like','synclog:%');\n  if(r.error)return;\n  let any=false;\n  for(const row of r.data||[]){\n   const id=row.company+'/'+row.key;\n   if(cloud.pending.has(id)||(cloud.inflight&&cloud.inflight.has(id)))continue;\n   if(cloud.baseAt&&(cloud.baseAt[id]||0)>t0)continue;")
    s = rep(s, "   cloudApply(row.company,row.key,row.value,false);\n   cloud.base[id]=cur;cloud.uiData=true;any=true;",
        "   cloudApply(row.company,row.key,row.value,false);\n   cloud.base[id]=cur;(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloud.uiData=true;any=true;")
    s = rep(s, " cloudApply(row.company,row.key,row.value,p.eventType==='DELETE');cloud.base[id]=JSON.stringify(row.value);",
        " cloudApply(row.company,row.key,row.value,p.eventType==='DELETE');cloud.base[id]=JSON.stringify(row.value);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();")
    s = rep(s, " cloudApply(company,key,v,!r.data);if(r.data)cloud.base[id]=JSON.stringify(v);",
        " cloudApply(company,key,v,!r.data);if(r.data){cloud.base[id]=JSON.stringify(v);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();}")
    # S-12: re-uploading tax documents only replaces the row if nobody changed it in the meantime
    s = rep(s, "      const u=await cloud.sb.from('kv_store').update({value:nv,updated_at:new Date().toISOString(),updated_by:cloud.me}).eq('company',cloud.company).eq('key',row.key).select();\n      if(u&&u.data&&u.data.length)cloud.base[cloud.company+'/'+row.key]=JSON.stringify(nv);",
        "      const u=await cloud.sb.from('kv_store').update({value:nv,updated_at:new Date().toISOString(),updated_by:cloud.me}).eq('company',cloud.company).eq('key',row.key).eq('updated_at',row.updated_at).select();\n      if(u&&u.data&&u.data.length)cloud.base[cloud.company+'/'+row.key]=JSON.stringify(nv);")
    # S-08: a failed file list read is shown, not left on "Loading files…"
    s = rep(s, "  if(r.error||company!==cloud.company)return;\n  for(const row of r.data||[]){if(cloud.pending.has(row.company+'/'+row.key))continue;cloudApply(row.company,row.key,row.value,false);cloud.base[row.company+'/'+row.key]=JSON.stringify(row.value);}",
        "  if(r.error){cloud.fileErr='Files could not be loaded ('+((r.error&&r.error.message)||'error')+').';cloudStatusPaint();return;}if(company!==cloud.company)return;\n  for(const row of r.data||[]){if(cloud.pending.has(row.company+'/'+row.key))continue;cloudApply(row.company,row.key,row.value,false);cloud.base[row.company+'/'+row.key]=JSON.stringify(row.value);}")
    return s
