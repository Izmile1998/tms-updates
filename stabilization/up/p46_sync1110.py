"""1.1.10 - Sync: a save that the database REFUSES (a protection rule, a permission) is not a lost connection.
It is tried once, then waits for a person: shown under "Changes that need you" with the list in plain words and the
server's reason. The change stays on this computer. Network failures behave as before (kept, retried by themselves)."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:90], s.count(a))
    return s.replace(a, b)

HELP = r"""
/* ---------- 1.1.10: refused saves ---------- */
function v1110Refusal(err,msg){const c=String((err&&err.code)||'');return /^(Blocked:|Fuel data not saved)/.test(String(msg||''))||c==='42501'||c==='22023';}
function v1110Name(id){const k=String(id).replace(/^[^/]*\//,''),m=k.match(/^fuel:(led|mdy|mil|wk)(\d{4})-(\d\d)-(\d\d)$/);
 if(m){const a=new Date(Date.UTC(+m[2],+m[3]-1,+m[4])),b=new Date(a.getTime()+6*864e5),f=(d,y)=>d.toLocaleDateString('en-US',Object.assign({month:'short',day:'numeric',timeZone:'UTC'},y?{year:'numeric'}:{}));
  return ({led:'Fuel purchases',mdy:'Fuel miles per day',mil:'Fuel mileage',wk:'Fuel weekly summaries'})[m[1]]+' · week of '+(a.getUTCMonth()===b.getUTCMonth()?f(a)+' – '+b.getUTCDate()+', '+b.getUTCFullYear():f(a)+' – '+f(b,1));}
 if(/^fuel:/.test(k))return 'Fuel · '+v963Name(k);return v963Name(k);}
function v1110Cards(C){return C.refused.map(id=>{const r=cloud.refused[id]||{};
 return `<div class="v955-c v1110-c"><div class="v955-ch"><b>${esc(v1110Name(id))}</b><em class="v963-chip r">Refused by the database</em></div><div class="v955-cv">The database did not accept this save. It was tried <b>${r.tries>1?r.tries+' times':'once'}</b> and is <b>not</b> tried again by itself.</div><div class="v1110-why">${esc(String(r.msg||'').slice(0,300))}</div><div class="v955-cv">Your version${r.n!=null?' ('+r.n+' lines)':''} is ${cloud.outboxErr?'<b>only in this window</b> (computer storage is full) — keep the app open':'kept on this computer'} and stays visible in its window. Nothing was changed in the database.</div><div class="v955-cb"><button type="button" data-v1110retry="${esc(id)}">Try again</button><button type="button" data-v1110copy="1">Copy details</button></div></div>`;}).join('');}
"""

def patch(s):
    # 1. a refused item is skipped until it changes or a person presses Try again
    s = rep(s, "{const cur0=cloud.pending.get(id);if(!cur0)continue;it=cur0;}",
            "{const cur0=cloud.pending.get(id);if(!cur0)continue;it=cur0;}\n  {const rf=cloud.refused&&cloud.refused[id];if(rf){if(rf.it===it&&rf.t===it.t&&!rf.go)continue;if(!(rf.it===it&&rf.t===it.t))delete cloud.refused[id];else rf.go=0;}}")
    # 2. refusal: no offline, no automatic retry
    a = "cloud.fails[id]=(cloud.fails[id]||0)+1;failed=true;try{cloudSyncLog({key:it.key,baseN,localN,err:cloud.lastErr});}catch(e){}}"
    s = rep(s, a, "if(it&&!it.isLock&&v1110Refusal(err,cloud.lastErr)){const pr=cloud.refused&&cloud.refused[id];(cloud.refused||(cloud.refused={}))[id]={it,t:it.t,msg:cloud.lastErr,at:Date.now(),n:localN,tries:((pr&&pr.tries)||0)+1};delete cloud.fails[id];try{cloudSyncLog({key:it.key,baseN,localN,err:cloud.lastErr,refused:true});}catch(e){}continue;}\n   " + a)
    s = rep(s, "delete cloud.fails[id];if(cloud.errBy)delete cloud.errBy[id];cloud.failN=0;", "delete cloud.fails[id];if(cloud.refused)delete cloud.refused[id];if(cloud.errBy)delete cloud.errBy[id];cloud.failN=0;")
    # 3. counts and status line
    s = rep(s, "const pend=[...cloud.pending.keys()].filter(k=>k.indexOf('/lock:')<0);\n const bad=pend.filter(k=>(cloud.fails[k]||0)>=4);",
            "const pendAll=[...cloud.pending.keys()].filter(k=>k.indexOf('/lock:')<0),refused=pendAll.filter(k=>cloud.refused&&cloud.refused[k]),pend=pendAll.filter(k=>!(cloud.refused&&cloud.refused[k]));\n const bad=pend.filter(k=>(cloud.fails[k]||0)>=4);")
    s = rep(s, "return {pend,bad,need,ref,saving,cache:Object.keys(cloud.cacheOnly||{})};", "return {pend,bad,need,ref,saving,refused,cache:Object.keys(cloud.cacheOnly||{})};")
    s = rep(s, " else if(C.bad.length){t='☁ '+pl(C.bad.length)+' could not be saved — click for details';col='#c00';}",
            " else if(C.refused.length){t='☁ '+pl(C.refused.length)+(C.refused.length===1?' was':' were')+' refused by the database — click for details'+(p?' · uploading '+pl(p):'');col='#c00';}\n else if(C.bad.length){t='☁ '+pl(C.bad.length)+' could not be saved — click for details';col='#c00';}")
    # 4. Sync details
    s = rep(s, "row('Your changes','All confirmed by the database.','Saved','g');\n const bad=", "row(C.refused.length?'Your other changes':'Your changes','All confirmed by the database.','Saved','g');\n const bad=")
    s = rep(s, "<em>${C.need.length||'none'}</em></div>${needI.map(item).join('')||", "<em>${(C.need.length+C.refused.length)||'none'}</em></div>${(v1110Cards(C)+needI.map(item).join(''))||")
    s = rep(s, "savedCopyOnly:C.cache.map(", "refused:C.refused.map(k=>({key:keyOf(k),tries:(cloud.refused[k]||{}).tries,error:String((cloud.refused[k]||{}).msg||'').slice(0,200)})),savedCopyOnly:C.cache.map(")
    s = rep(s, " const rt=o.querySelector('[data-v962retry]');if(rt)rt.addEventListener('click',()=>{cloud.fails={};cloud.failN=0;",
            " o.querySelectorAll('[data-v1110retry]').forEach(b=>b.addEventListener('click',()=>{const r=cloud.refused&&cloud.refused[b.dataset.v1110retry];if(r)r.go=1;b.disabled=true;b.textContent='Trying…';try{cloudFlushNow();}catch(e){try{cloudFlush();}catch(x){}}setTimeout(()=>{if(document.getElementById('v955Sync'))cloudReport();},1800);}));\n"
            " o.querySelectorAll('[data-v1110copy]').forEach(b=>b.addEventListener('click',()=>{const c=o.querySelector('[data-v963copy]');if(c)c.click();}));\n"
            " const rt=o.querySelector('[data-v962retry]');if(rt)rt.addEventListener('click',()=>{cloud.fails={};cloud.failN=0;")
    s = rep(s, "function v963Counts(){", HELP.strip('\n') + "\nfunction v963Counts(){")
    s = rep(s, ".v963-hd{display:flex;", ".v1110-c{border-color:#e3b4b4!important;background:#fff8f8}.v1110-c .v955-ch{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}.v1110-why{margin:4px 0;padding:5px 7px;border:1px solid #e6d3d3;border-radius:4px;background:#fff;color:#7a1f1f;font:11px/1.35 Consolas,'Courier New',monospace;word-break:break-word}body.v14-dark .v1110-c{background:#2a1f20!important;border-color:#7a3b3b!important}body.v14-dark .v1110-why{background:#1d1718;border-color:#5a3434;color:#ffb4b4}.v963-hd{display:flex;")
    return s
