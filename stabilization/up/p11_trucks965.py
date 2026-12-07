"""1.0.965 - Trucks fixes, on top of 1.0.964.

(1) Inactivate / Delete in a truck's (or trailer's) window did nothing or the wrong thing. Cause: the AAA Lease
    expenses module, added later in the file, also defines window.TMSV41 and replaces the equipment one, so the
    window's Inactivate button called TMSV41.toggle (no longer defined) and Delete called AAA's "remove expense".
    Fix: the equipment actions get their own name, window.TMSUNIT. AAA keeps TMSV41 unchanged.
(2) With the Google Sheet linked (mirror mode), a truck inactivated or deleted in the app came back at the next sync
    as long as its row was still in the sheet (production: 588295 six times in the inactive list). Fix: trucks that
    are Inactive in the Trucks list, or were deleted permanently, are left out of what the sheet brings in; the sync
    message says how many sheet rows were left out, so they can be removed from the sheet. Reactivating a truck (or
    adding it again) brings it back as before.
(3) One truck under several names (273006, "273006 SUB", "SUBUNIT 273006", "273006 SUB-2"): a stored list of
    alternate names (db.truckAlias, seeded with the 273006 names) maps every name to one truck number, and an
    Admin/Master computer merges the records into it everywhere: Trucks list (the record keeps its own values, fills
    empty ones from the others, keeps the higher odometer, joins the service history), fleet database, inactive /
    out-of-sheet lists, PTI (one row per truck per week), work orders, ownership snapshot, last odometer, and the
    sheet-sync state. Alternate names coming from the Google Sheet or from an Excel import are mapped too, so the
    duplicates do not come back. Idempotent: a second run finds nothing to do.
(4) After Inactivate / Reactivate the fleet windows update at once (a linked computer reads the sheet again).
(4b) Repeated entries of one truck in the inactive list are reduced to one (the most recent).
(5) The last row of the Trucks list (and of every list window with a toolbar above the grid) was cut off by the
    toolbar's height: the grid area had height:100% inside a column that also holds the toolbar.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

JS = r"""
/* ===== V965: Trucks - equipment actions under their own name, one truck per number, inactive/deleted trucks stay out ===== */
const V965={sheetSkip:[],last:null};
const V965_ALIAS_SEED={'273006 SUB':'273006','SUBUNIT 273006':'273006','273006 SUB-2':'273006'};
function v965Alias(){const a=(typeof db!=='undefined'&&db&&db.truckAlias&&typeof db.truckAlias==='object'&&!Array.isArray(db.truckAlias))?db.truckAlias:{};return Object.assign({},V965_ALIAS_SEED,a);}
function v965Canon(id){const s=String(id==null?'':id).trim();if(!s)return s;const a=v965Alias();let c=a[s];if(c===undefined){const lo=s.toLowerCase(),k=Object.keys(a).find(x=>x.toLowerCase()===lo);if(k!==undefined)c=a[k];}return c?String(c):s;}
const v965Blank=v=>v==null||v===''||(Array.isArray(v)&&!v.length);
const v965Num=v=>{const n=parseFloat(String(v==null?'':v).replace(/,/g,''));return isFinite(n)?n:0;};
function v965Fill(keep,o,skip){for(const k of Object.keys(o)){if(skip.includes(k))continue;if(v965Blank(keep[k])&&!v965Blank(o[k]))keep[k]=o[k];}}
function v965Normalize(){
 if(typeof db==='undefined'||!db)return null;
 const isA=id=>{const s=String(id==null?'':id).trim();return !!s&&v965Canon(s)!==s;};
 const out={list:0,fleet:0,off:0,pti:0,wo:0,own:0,last:0,sheet:0},touched=new Set();let ch=false;
 /* Trucks list */
 const L=(typeof v5TruckList==='function'&&v5TruckList())||null;
 if(Array.isArray(L))for(const x of L.slice()){if(!x||!isA(x.truck))continue;const c=v965Canon(x.truck),k=L.find(y=>y!==x&&String(y.truck)===c);touched.add(c);ch=true;out.list++;
  if(!k){x.truck=c;continue;}
  if(v965Num(x.odom)>v965Num(k.odom)){k.odom=x.odom;if(x.odomDate)k.odomDate=x.odomDate;}
  v965Fill(k,x,['truck','odom','odomDate','status','down','inactivatedAt','inactivatedBy','inactivatedDate','stopLocation','completed','scheduled']);
  for(const f of ['completed','scheduled']){if(!Array.isArray(k[f]))k[f]=[];const seen=new Set(k[f].map(e=>JSON.stringify(e)));for(const e of (x[f]||[])){const j=JSON.stringify(e);if(!seen.has(j)){k[f].push(e);seen.add(j);}}}
  L.splice(L.indexOf(x),1);}
 /* fleet database, inactive list, trucks no longer in the sheet */
 for(const key of ['fleet','fleetOff','fleetSheetOut']){const F=db[key];if(!Array.isArray(F))continue;
  for(const x of F.slice()){if(!x||!isA(x.id))continue;const c=v965Canon(x.id);touched.add(c);ch=true;out.fleet++;
   const k=(Array.isArray(db.fleet)?db.fleet:[]).find(y=>y!==x&&String(y.id)===c)||F.find(y=>y!==x&&String(y.id)===c);
   if(!k){x.id=c;continue;}
   v965Fill(k,x,['id','hist','drv','chain','ready','status','newSheet']);
   for(const d of (x.drv||[])){if(!Array.isArray(k.drv))k.drv=[];if(!k.drv.some(e=>(d.hid&&e.hid===d.hid)||(!d.hid&&!e.hid&&String(e.name||'').toUpperCase()===String(d.name||'').toUpperCase())))k.drv.push(d);}
   if(x.chain&&x.chain.has&&!(k.chain&&k.chain.has))k.chain=x.chain;if(!k.ready&&x.ready)k.ready=x.ready;
   k.hist=(k.hist||[]).concat(x.hist||[]).sort((p,q)=>String(q.ts||'').localeCompare(String(p.ts||''))).slice(0,299);
   try{v92H(k,'Merged with "'+x.id+'" (same truck)');}catch(e){}
   F.splice(F.indexOf(x),1);}}
 /* one entry per truck in the inactive list (the most recent one) */
 if(Array.isArray(db.fleetOff)){const seen=new Set(),n0=db.fleetOff.length,keep=[];for(let i=n0-1;i>=0;i--){const x=db.fleetOff[i],id=String(x&&x.id);if(seen.has(id))continue;seen.add(id);keep.unshift(x);}
  if(keep.length!==n0){db.fleetOff=keep;out.off+=n0-keep.length;ch=true;}}
 /* PTI: the alternate names become the truck number, then one row per truck per week */
 if(Array.isArray(db.pti)){for(const r of db.pti){if(r&&isA(r.t)){r.t=v965Canon(r.t);touched.add(r.t);out.pti++;ch=true;}}
  if(touched.size){const by=new Map(),keep=[];for(const r of db.pti){if(!r||!touched.has(String(r.t))){keep.push(r);continue;}const kk=(r.k||'truck')+'|'+r.w+'|'+r.t,e=by.get(kk);
    if(!e){by.set(kk,r);keep.push(r);continue;}e.ok=Math.max(+e.ok||0,+r.ok||0);e.asked=Math.max(+e.asked||0,+r.asked||0);for(const f of ['d','n','dt','req'])if(!e[f]&&r[f])e[f]=r[f];ch=true;}
   db.pti=keep;}}
 /* work orders */
 for(const w of (Array.isArray(db.workorders)?db.workorders:[])){if(!w)continue;let t='';try{t=v9WoUnitType(w);}catch(e){t=w.unitType||'';}if(t&&t!=='Truck')continue;
  let hit=false;for(const f of ['unit','truck'])if(isA(w[f])){w[f]=v965Canon(w[f]);hit=true;}if(hit){out.wo++;ch=true;}}
 /* ownership snapshot and last odometer (keep the higher reading) */
 for(const key of ['ownSnap','truckLast']){const o=db[key];if(!o||typeof o!=='object'||Array.isArray(o))continue;
  for(const id of Object.keys(o)){if(!isA(id))continue;const c=v965Canon(id);
   if(key==='ownSnap'){if(!o[c]&&o[id])o[c]=o[id];out.own++;}else{const A=o[c],B=o[id];if(!A||(B&&v965Num(B.odom)>v965Num(A.odom)))o[c]=B;out.last++;}
   delete o[id];ch=true;}}
 /* Google Sheet sync state */
 const S=db.sheetSync;if(S&&typeof S==='object'){for(const p of ['loc','base','rem'])if(S[p]&&typeof S[p]==='object')for(const id of Object.keys(S[p]))if(isA(id)){delete S[p][id];out.sheet++;ch=true;}
  if(Array.isArray(S.ids)){const n=[...new Set(S.ids.map(v965Canon))];if(n.length!==S.ids.length||n.some((v,i)=>v!==S.ids[i])){S.ids=n;out.sheet++;ch=true;}}}
 return ch?Object.assign(out,{trucks:[...touched]}):null;
}
function v965Run(){
 if(typeof db==='undefined'||!db||typeof v5TruckList!=='function'||!Array.isArray(v5TruckList()))return null;
 let adm=false;try{adm=!!v9IsAdm();}catch(e){}if(!adm)return null; /* other computers only map names on the way in */
 let seeded=false;if(!db.truckAlias||typeof db.truckAlias!=='object'||Array.isArray(db.truckAlias)){db.truckAlias=Object.assign({},V965_ALIAS_SEED);seeded=true;}
 const r=v965Normalize();if(!r&&!seeded)return null;
 V965.last=r;if(!save())return r;try{cloudFlushNow();}catch(e){}
 if(r){try{['trucks','listtrucks','workorders'].forEach(k=>{if(mdiWindows.has(k))v5Rerender(k);});v92Refresh();}catch(e){}
  try{if(r.list||r.fleet||r.pti||r.wo)v80CopyToast('✓ Truck '+r.trucks.join(', ')+' is now one truck everywhere'+(r.wo?' ('+r.wo+' work order'+(r.wo===1?'':'s')+' moved)':''));}catch(e){}}
 return r;
}
/* what the Google Sheet brings in: alternate names become the truck number; trucks Inactive or deleted here stay out */
function v965SheetRemote(remote){const skip=[];
 for(const [id,r] of [...remote]){const c=v965Canon(id);if(c!==id){remote.delete(id);if(!remote.has(c))remote.set(c,Object.assign({},r,{Truck:c}));}}
 const L=(typeof v5TruckList==='function'&&v5TruckList())||[],del=new Set((Array.isArray(db.fleetDeleted)?db.fleetDeleted:[]).map(String));
 for(const id of [...remote.keys()]){const t=L.find(x=>x&&String(x.truck)===id);if((!t&&del.has(id))||(t&&t.status==='Inactive')){remote.delete(id);skip.push(id);}}
 V965.sheetSkip=skip;return skip;}
/* after Inactivate / Reactivate the fleet windows follow at once (a linked computer also reads the sheet again) */
function v965AfterStatus(){setTimeout(()=>{try{v92Archive();}catch(e){}try{const c=v92ShCfg();if(c&&c.url&&c.key&&c.on!==false)v92ShSync(false);}catch(e){}try{v92Refresh();}catch(e){}},300);}
try{const s0=window.TMSV43&&window.TMSV43.save;if(s0)window.TMSV43.save=function(){const r=s0.apply(this,arguments);v965AfterStatus();return r;};}catch(e){}
try{const r0=v33Reactivate;v33Reactivate=function(){const r=r0.apply(this,arguments);v965AfterStatus();return r;};}catch(e){}
setTimeout(function v965Tick(){try{if(typeof cloud!=='undefined'&&cloud&&cloud.on&&cloud.company)v965Run();}catch(e){}setTimeout(v965Tick,30000);},5000);
(()=>{const st=document.createElement('style');st.textContent='.ref-module>.ref-wide{flex:1 1 auto;min-height:0}';document.head.appendChild(st);})();
"""

def patch(s):
    # (1) equipment actions under their own name (AAA Lease expenses keeps window.TMSV41)
    s = rep(s, 'onclick="TMSV41.${fn}(${k},${q})"', 'onclick="TMSUNIT.${fn}(${k},${q})"')
    s = rep(s, "onclick=\"TMSV41.del('${kind}')\"", "onclick=\"TMSUNIT.del('${kind}')\"")
    s = rep(s, 'window.TMSV41={toggle:v41Toggle,del:v41DeleteUnit}', 'window.TMSUNIT={toggle:v41Toggle,del:v41DeleteUnit}')
    s = rep(s, 'window.TMSV41.toggle=v41Toggle;', 'window.TMSUNIT.toggle=v41Toggle;')
    # (3)(4)(5) the V965 block, declared before the fleet code that calls it
    s = rep(s, 'function v92Init(){', JS + 'function v92Init(){try{v965Run();}catch(e){}')
    # (2)(3) the Google Sheet read
    a = "const remote=new Map((res.rows||[]).filter(r=>{const id=String(r.Truck||'').trim();return id&&/\\d/.test(id)&&!/\\d{9,}/.test(id)&&id.length<=14;}).map(r=>[String(r.Truck).trim(),v92ShFix(r)]));"
    s = rep(s, a, a + "try{v965SheetRemote(remote);}catch(e){}")
    s = rep(s, "if(dirty)save();cloudFlushNow();if(applied||added||reac||removed||gone.length||back.length)v92Refresh();",
               "if(dirty)save();cloudFlushNow();if(applied||added||reac||removed||gone.length||back.length)v92Refresh();"
               "try{const n=V965.sheetSkip.length;if(n)setTimeout(()=>{if(!V92SH.err&&/^Synced/.test(V92SH.msg||''))v92ShSay(V92SH.msg+' · '+n+' truck'+(n===1?' is':'s are')+' inactive or deleted here, so '+(n===1?'its sheet row is':'their sheet rows are')+' not shown ('+V965.sheetSkip.slice(0,6).join(', ')+(n>6?', …':'')+')');},0);}catch(e){}")
    # (3) Excel import of trucks: alternate names become the truck number
    s = rep(s, "  const id=clean(g('id'));if(!id||/^total\\b/i.test(id))continue;",
               "  let id=clean(g('id'));if(!id||/^total\\b/i.test(id))continue;if(isT)id=v965Canon(id);")
    assert s.count('V965: Trucks') == 1 and 'TMSV41.${fn}' not in s
    return s
