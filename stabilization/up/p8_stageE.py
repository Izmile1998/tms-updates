"""Stage E (1.0.962): problems reported from the live app on Dec 7.

1. A whole list was being deleted on the server from computers whose own storage could not hold it.
   The app keeps all company data in the computer's browser storage. On computers where the invoice list no longer
   fits, the app started without it after a restart, and the next save sent "delete the whole invoice list" to the
   server every 30 s (blocked by the server guard -> "Some changes did not save", 1 change waiting forever).
   Now: a db: list that is missing on this computer is never deleted on the server. It is put back from the last
   copy received from the server (and checked against the server again). A whole-list delete that is already waiting
   (e.g. in the outbox from an earlier session), or that the server's guard refuses, is dropped and the list is put
   back the same way. Every case is written to the sync log.
2. Same-field changes on two computers no longer ask anyone. The newest save wins; when both values are objects
   (e.g. one day's mileage for many trucks) they are combined key by key, the newest value winning per key.
   Each automatic choice is written to the sync log. Items already waiting in "Changes to review" of that kind are
   closed (what is saved on the server stays). Records deleted on one computer and changed on another still go to
   review: putting back a deleted record must be a person's choice.
3. The Sync details buttons did nothing: they called a function that the page could not reach. They work now and the
   panel refreshes after each choice.
4. Clearer status: "Uploading 1 change…" instead of an orange "Saving…"; when something cannot be saved, Sync details
   lists exactly which list and why, with a "Try again now" button."""
from p1_sync import rep

HELP = r"""/* ===== V962 ===== */
/* a db: list missing on this computer: never delete it on the server; put back the last server copy */
function v962Restore(id,key,why){
 try{const t=(cloud.v962r||(cloud.v962r={}));if(t[id]&&Date.now()-t[id]<60000)return;t[id]=Date.now();
  let v=null;try{v=JSON.parse(cloud.base[id]||'null');}catch(e){}
  const i=id.indexOf('/'),co=id.slice(0,i);
  if(v!=null){cloudApply(co,key,v,false);cloud.uiData=true;try{cloudSchedUi();}catch(e){}}
  else if(typeof cloudRefetch==='function')cloudRefetch(co,key);
  cloudSyncLog({key,note:'not deleted on the server: '+(why||'this list was missing on this computer (its storage may be full)')+'; the server copy was put back here'});
 }catch(e){}
}
/* same field changed on two computers: newest save wins; objects are combined key by key */
function v962Pick(b,l,r){
 const po=x=>x&&typeof x==='object'&&!Array.isArray(x);
 if(!po(l)||!po(r))return l;
 const bb=po(b)?b:{},out=Object.assign({},r);
 for(const k of new Set([...Object.keys(bb),...Object.keys(l),...Object.keys(r)])){
  const bv=bb[k],lv=l[k],rv=r[k],lc=!v102DeepEqual(lv,bv),rc=!v102DeepEqual(rv,bv);
  if(lc&&!rc){if(lv===undefined)delete out[k];else out[k]=lv;}
  else if(lc&&rc&&!v102DeepEqual(lv,rv)){const p=v962Pick(bv,lv,rv);if(p===undefined)delete out[k];else out[k]=p;}
 }
 return out;
}
function v962AutoLog(key,id,fields){try{cloudSyncLog({key:String(key||''),note:'changed on two computers at once'+(id&&id!=='(entries)'?' ('+id+')':'')+': kept the newest change for '+fields.slice(0,8).join(', ')+(fields.length>8?' …':'')});}catch(e){}}
"""


def patch(s):
    s = rep(s, "function cloudMerge(base,local,remote,key){", HELP + "function cloudMerge(base,local,remote,key){")
    # ---- 2. newest wins (records) ----
    s = rep(s, "     else if(localChanged&&remoteChanged&&!v102DeepEqual(lf,rf))touched.push(fld);\n    }\n    if(touched.length)try{cloudFieldConflictEvents.push({id:k,fields:touched,record:merged,mine:Object.fromEntries(touched.map(f=>[f,v[f]])),theirs:Object.fromEntries(touched.map(f=>[f,rv[f]]))});}catch(e){}",
               "     else if(localChanged&&remoteChanged&&!v102DeepEqual(lf,rf)){/* V962: newest save wins, objects combined */const p=v962Pick(bf,lf,rf);if(p===undefined)delete merged[fld];else merged[fld]=p;touched.push(fld);}\n    }\n    if(touched.length)v962AutoLog(key,k,touched);")
    # ---- 2. newest wins (key/value maps such as mileage history) ----
    s = rep(s, "  else if(lc&&rc&&!v102DeepEqual(lv,rv)){touched.push(k);mine[k]=lv;theirs[k]=rv;}\n }\n if(touched.length)try{cloudFieldConflictEvents.push({id:'(entries)',fields:touched,mine,theirs,record:out,map:true});}catch(e){}",
               "  else if(lc&&rc&&!v102DeepEqual(lv,rv)){const p=v962Pick(bv,lv,rv);if(p===undefined)delete out[k];else out[k]=p;touched.push(k);}\n }\n if(touched.length)v962AutoLog(key,'(entries)',touched);")
    # ---- 1. never delete a whole db: list because it is missing here ----
    s = rep(s, "for(const bid of Object.keys(cloud.base)){const sl=bid.indexOf('/');if(bid.slice(0,sl)!==cloud.company)continue;const kk=bid.slice(sl+1);if(kk.indexOf(pre)===0&&!now.has(kk)){cloud.pending.set(bid,",
               "for(const bid of Object.keys(cloud.base)){const sl=bid.indexOf('/');if(bid.slice(0,sl)!==cloud.company)continue;const kk=bid.slice(sl+1);if(kk.indexOf(pre)===0&&!now.has(kk)&&pre==='db:'){v962Restore(bid,kk);continue;}if(kk.indexOf(pre)===0&&!now.has(kk)){cloud.pending.set(bid,")
    s = rep(s, "   if(it.isLock){\n    if(it.del){const r=await cloud.sb.from('kv_store').delete()",
               "   if(it.isLock&&it.del&&/^db:/.test(String(it.key))){/* V962: a whole db: list is never deleted from here (e.g. waiting since an earlier session) */cloud.pending.delete(id);delete cloud.fails[id];v962Restore(id,it.key,'a waiting request to delete this whole list was dropped');continue;}\n"
               "   if(it.isLock){\n    if(it.del){const r=await cloud.sb.from('kv_store').delete()")
    s = rep(s, "  }catch(err){cloud.lastErr=(err&&err.message)||String(err);cloud.fails[id]=(cloud.fails[id]||0)+1;",
               "  }catch(err){cloud.lastErr=(err&&err.message)||String(err);(cloud.errBy||(cloud.errBy={}))[id]=cloud.lastErr;\n"
               "   if(it&&it.del&&/^Blocked:/.test(cloud.lastErr)){/* V962: the server guard refused a mass deletion: drop it, put the server copy back */cloud.pending.delete(id);delete cloud.fails[id];v962Restore(id,it.key,'the server refused to delete it');try{cloud.inflight.delete(id);}catch(e){}continue;}\n"
               "   cloud.fails[id]=(cloud.fails[id]||0)+1;")
    s = rep(s, "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);delete cloud.fails[id];",
               "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);delete cloud.fails[id];if(cloud.errBy)delete cloud.errBy[id];")
    # ---- 2b. close review items of the "changed on two computers" kind once (server copy stays) ----
    s = rep(s, "const V955R={k:()=>'tms_sync_review_v1_'+String(cloud.company||activeCompany||''),",
               "function v962CloseFieldItems(){try{const L=V955R.all();let n=0;for(const c of L)if(c.open&&c.kind==='field'){c.open=false;c.done='auto';c.doneAt=new Date().toISOString();n++;}if(n){V955R.put(L);cloud.reviewN=null;try{cloudSyncLog({key:'(review)',note:n+' \"changed on two computers\" item(s) closed automatically; the saved version stays'});}catch(e){}}}catch(e){}}\n"
               "const V955R={k:()=>'tms_sync_review_v1_'+String(cloud.company||activeCompany||''),")
    s = rep(s, "function cloudReport(){\n const old=document.getElementById('v955Sync');if(old)old.remove();", "function cloudReport(){\n v962CloseFieldItems();\n const old=document.getElementById('v955Sync');if(old)old.remove();")
    s = rep(s, "function cloudStatusPaint(){\n if(!cloud.on)return;",
               "function cloudStatusPaint(){\n if(!cloud.on)return;\n if(!cloud._v962c&&cloud.company){cloud._v962c=1;v962CloseFieldItems();}")
    # ---- 3. buttons that work ----
    s = rep(s, "<button type=\"button\" onclick=\"v955Resolve('${c.n}','mine')\">Restore my copy</button><button type=\"button\" onclick=\"v955Resolve('${c.n}','theirs')\">Leave it deleted</button>",
               "<button type=\"button\" data-v955=\"${c.n}\" data-how=\"mine\">Restore my copy</button><button type=\"button\" data-v955=\"${c.n}\" data-how=\"theirs\">Leave it deleted</button>")
    s = rep(s, "<button type=\"button\" onclick=\"v955Resolve('${c.n}','mine')\">Use my change</button><button type=\"button\" onclick=\"v955Resolve('${c.n}','theirs')\">Keep what is saved</button>",
               "<button type=\"button\" data-v955=\"${c.n}\" data-how=\"mine\">Use my change</button><button type=\"button\" data-v955=\"${c.n}\" data-how=\"theirs\">Keep what is saved</button>")
    s = rep(s, " o.querySelector('.dd-x').onclick=()=>o.remove();document.body.appendChild(o);\n}",
               " o.querySelector('.dd-x').onclick=()=>o.remove();\n"
               " /* V962: the buttons call the app directly (inline onclick could not reach it) and the panel refreshes */\n"
               " o.querySelectorAll('[data-v955]').forEach(b=>b.addEventListener('click',()=>{try{v955Resolve(b.dataset.v955,b.dataset.how);}catch(e){console.warn(e);}cloud.reviewN=null;try{cloudStatusPaint();}catch(e){}if(document.getElementById('v955Sync'))cloudReport();}));\n"
               " const rt=o.querySelector('[data-v962retry]');if(rt)rt.addEventListener('click',()=>{cloud.fails={};try{cloudFlushNow();}catch(e){try{cloudFlush();}catch(x){}}setTimeout(()=>{if(document.getElementById('v955Sync'))cloudReport();},1500);});\n"
               " document.body.appendChild(o);\n}")
    # ---- 4. clear wording ----
    s = rep(s, " else if(pend){t='☁ Saving…'+(cloud.contended?' (busy, retrying)':'');c=1;}",
               " else if(pend){t='☁ Uploading '+pend+' change'+(pend===1?'':'s')+'…'+(cloud.contended?' (others are saving the same list, retrying)':'');c=1;}")
    s = rep(s, " if(bad){t='☁ Some changes did not save — click here';c=2;}",
               " if(bad){t='☁ '+bad+' change'+(bad===1?'':'s')+' could not be saved — click for details';c=2;}")
    s = rep(s, ":pend.length?row('Your changes',pend.length+' waiting to be confirmed by the server'+(cloud.contended?' · other computers are saving the same list, retrying':''),'Saving','w'):row('Your changes','All confirmed by the server','Saved','g');",
               ":pend.length?row('Your changes',(()=>{const nm=k=>esc(String(k).replace(/^[^/]*\\//,'').replace(/^db:/,''));const bad=pend.filter(([k])=>(cloud.fails[k]||0)>=4);"
               "if(bad.length)return 'Could not be saved: '+bad.map(([k])=>nm(k)+((cloud.errBy&&cloud.errBy[k])?' — '+esc(String(cloud.errBy[k]).slice(0,140)):'')).join('; ')+'. Your copy is kept on this computer and is tried again automatically. <button type=\"button\" data-v962retry=\"1\">Try again now</button>';"
               "return 'Being sent to the server now: '+pend.map(([k])=>nm(k)).join(', ')+(cloud.contended?' · other computers are saving the same list, retrying':'')+'. This normally takes a second or two.';})(),"
               "pend.some(([k])=>(cloud.fails[k]||0)>=4)?'Not saved':'Uploading',pend.some(([k])=>(cloud.fails[k]||0)>=4)?'r':'w'):row('Your changes','All confirmed by the server','Saved','g');")
    return s
