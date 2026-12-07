"""Stage A (1.0.960): independently reported sync edge cases NEW-01 .. NEW-04.

NEW-01 invoice charge identity
  Charges were matched by unit number + occurrence order, so reordering two charges of the same unit could move a
  review onto the wrong charge. Each charge now has a permanent id (`lid`):
  - new imports get it when the invoice is added;
  - a charge without one (all historical rows) gets an id computed only from its own billed content
    (unit, dates, time, description, amount, days, location) plus a counter among charges that are identical in all of
    those fields. Every computer computes the same id for the same row, in any order, so nothing random is generated
    for historical rows and no bulk migration is written;
  - the computed id is stored on the invoice's rows the first time anyone reviews or disputes a charge on it, so the
    identity of reviewed charges no longer depends on their content afterwards.
  Review fields (stOv, dispId), substitute-unit fields (sub, subOk) and the type label are not part of the identity.
NEW-02 deleted charges coming back
  A charge deleted on one side and changed on the other is no longer brought back (local edit vs remote delete), and a
  local delete no longer silently discards a remote change (remote edit vs local delete). The changed copy goes to the
  existing review list (same list as deleted records, V955) where "Use mine" puts it back into that invoice.
NEW-03 records deleted on the server while the live feed missed it
  A complete full re-check now removes records this computer still has but the server no longer has. Only when:
  the request succeeded; the server reported how many rows matched and all of them arrived (no paging cut-off);
  the answer includes this company's rows and the shared user list (an account without access gets an empty answer,
  never a deletion); the record has no unsent or in-flight change here and was not changed here after the check began;
  it is not one of the keys the re-check deliberately leaves out (locks, files, estimates, sync logs); and the share
  removed at once is small (more than 3 records and more than a quarter of them -> nothing is removed, a log entry is
  written instead).
NEW-04 timestamp precision
  The last-seen version of each record is kept as an exact token (whole seconds + 6 fraction digits, UTC) instead of a
  millisecond Date, so two server versions within the same millisecond stay different, and "...542Z" and
  "...542+00:00" are recognised as the same version. Versions are compared for equality only, never for order:
  updated_at is written by each computer's own clock, so ordering by it would trust clock settings."""
from p1_sync import rep

HELPERS = r"""/* ===== V960 (NEW-01): permanent invoice charge identity ===== */
function v960Fnv(s){let h=0x811c9dc5;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0;}return h.toString(36);}
function v960LineFp(l){if(!l||typeof l!=='object')return String(l);return ['unit','from','to','time','desc','total','days','loc'].map(f=>l[f]==null?'':String(l[f])).join('\u241f');}
/* ids for every row of one invoice: the stored lid, or one computed from the row's billed content (+ a counter among identical rows) */
function v960LineKeys(a){const n={},used=new Set();return a.map(x=>{const fp=v960LineFp(x);n[fp]=(n[fp]||0)+1;let k=(x&&x.lid)?String(x.lid):'c'+v960Fnv(fp)+'.'+String(x&&x.unit)+'.'+n[fp];let k0=k,j=1;while(used.has(k))k=k0+'~'+(++j);used.add(k);return k;});}
/* store the ids on an invoice's rows (same values every computer would compute) */
function v960StampInv(inv){try{if(!inv||!Array.isArray(inv.lines)||(typeof liIsNC==='function'&&liIsNC(inv.kind)))return false;if(inv.lines.every(l=>!l||typeof l!=='object'||l.lid))return false;const ks=v960LineKeys(inv.lines);let ch=false;inv.lines.forEach((l,i)=>{if(l&&typeof l==='object'&&!l.lid){l.lid=ks[i];ch=true;}});return ch;}catch(e){return false;}}
/* ===== V960 (NEW-04): exact version token for updated_at ===== */
function v960Ts(at){if(at==null||at==='')return null;const m=/^(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:\d\d)(?:\.(\d+))?(Z|[+-]\d\d(?::?\d\d)?)?$/.exec(String(at).trim());if(!m)return 'x'+String(at);let tz=m[4]||'Z';if(/^[+-]\d\d$/.test(tz))tz+=':00';else if(/^[+-]\d{4}$/.test(tz))tz=tz.slice(0,3)+':'+tz.slice(3);const ms=Date.parse(m[1]+'T'+m[2]+tz);if(isNaN(ms))return 'x'+String(at);return String(ms/1000)+'.'+((m[3]||'')+'000000').slice(0,6);}
"""

RECONCILE = r"""/* ===== V960 (NEW-03): records the server no longer has, found by a complete full re-check ===== */
function v960Reconcile(co,rows,t0,count){
 try{
  if(count==null||count!==rows.length){cloudSyncLog({key:'(re-check)',note:'full check incomplete ('+rows.length+' of '+count+' rows); nothing removed'});return 0;}
  const have=new Set(rows.map(r=>r.company+'/'+r.key));
  if(!rows.some(r=>r.company===co)||!have.has('_global/users'))return 0;
  const skip=/^(lock|media|est|elock|synclog):/;
  const mine=Object.keys(cloud.base).filter(id=>{const i=id.indexOf('/'),c=id.slice(0,i),k=id.slice(i+1);return (c===co||c==='_global')&&!skip.test(k);});
  const gone=mine.filter(id=>!have.has(id)&&!cloud.pending.has(id)&&!(cloud.inflight&&cloud.inflight.has(id))&&!((cloud.baseAt&&cloud.baseAt[id]||0)>t0));
  if(!gone.length)return 0;
  if(gone.length>3&&gone.length>mine.length*0.25){cloudSyncLog({key:'(re-check)',err:'the server no longer has '+gone.length+' of '+mine.length+' records this computer has; too many to remove automatically, nothing removed'});return 0;}
  for(const id of gone){const i=id.indexOf('/'),c=id.slice(0,i),k=id.slice(i+1);cloudApply(c,k,null,true);delete cloud.base[id];if(cloud.seenUa)delete cloud.seenUa[id];if(cloud.baseAt)delete cloud.baseAt[id];
   cloudSyncLog({key:k,note:'removed on this computer: deleted on the server while the live feed missed it'});
   if(c==='_global'){try{v9Accounts=v9Read(v9Storage.users,[]);v9ProfilesFromStorage();v9TabUi();}catch(e){}}}
  cloud.uiData=true;return gone.length;
 }catch(e){return 0;}
}
"""


def patch(s):
    # ---------- NEW-04: exact version tokens ----------
    s = rep(s, "function cloudSeen(id,at){const t=at?Date.parse(at):NaN;if(isNaN(t))return;(cloud.seenUa||(cloud.seenUa={}))[id]=t;}",
        HELPERS + RECONCILE +
        "function cloudSeen(id,at){const t=v960Ts(at);if(t==null)return;(cloud.seenUa||(cloud.seenUa={}))[id]=t;}")
    s = rep(s, "return seen[id]!==Date.parse(x.updated_at)&&", "return seen[id]!==v960Ts(x.updated_at)&&")
    # ---------- NEW-03: full checks ask for the row count and reconcile missing keys ----------
    s = rep(s, "  const q=cols=>cloud.sb.from('kv_store').select(cols).in('company',[co,'_global'])",
               "  const q=(cols,o)=>cloud.sb.from('kv_store').select(cols,o).in('company',[co,'_global'])")
    s = rep(s, "  let rows;\n  if(full||!cloud.fullAt||t0-cloud.fullAt>900000){\n   const r=await q('company,key,value,updated_at');if(r.error){v959ResyncErr(r.error);return;}if(cloud.company!==co)return;\n   rows=r.data||[];cloud.fullAt=t0;st.full++;",
               "  let rows,fullCount=null,isFull=false;\n  if(full||!cloud.fullAt||t0-cloud.fullAt>900000){\n   const r=await q('company,key,value,updated_at',{count:'exact'});if(r.error){v959ResyncErr(r.error);return;}if(cloud.company!==co)return;\n   rows=r.data||[];fullCount=(typeof r.count==='number')?r.count:null;isFull=true;cloud.fullAt=t0;st.full++;")
    s = rep(s, "   if(want.length>60){const r2=await q('company,key,value,updated_at');if(r2.error){v959ResyncErr(r2.error);return;}if(cloud.company!==co)return;rows=r2.data||[];cloud.fullAt=t0;st.full++;}",
               "   if(want.length>60){const r2=await q('company,key,value,updated_at',{count:'exact'});if(r2.error){v959ResyncErr(r2.error);return;}if(cloud.company!==co)return;rows=r2.data||[];fullCount=(typeof r2.count==='number')?r2.count:null;isFull=true;cloud.fullAt=t0;st.full++;}")
    s = rep(s, "  if(any)cloudSchedUi();\n  st.okAt=Date.now();",
               "  if(isFull&&v960Reconcile(co,rows,t0,fullCount))any=true;\n  if(any)cloudSchedUi();\n  st.okAt=Date.now();")
    # ---------- NEW-01 / NEW-02: line identity and deletion protection ----------
    s = rep(s, "const merged2=liMergeLineArray(bf,lf,rf);", "const merged2=liMergeLineArray(bf,lf,rf,k);")
    s = rep(s, "function liMergeLineArray(base,local,remote){\n if(!Array.isArray(local)||!Array.isArray(remote))return local;\n const keyed=a=>{const c={};return a.map(x=>{const u=String(x&&x.unit);c[u]=(c[u]||0)+1;return [c[u]>1?u+'#'+c[u]:u,x];});};",
               "function liMergeLineArray(base,local,remote,invId){\n if(!Array.isArray(local)||!Array.isArray(remote))return local;\n /* V960: rows matched by their permanent id (lid, or the same id computed from the row's billed content), not by order */\n const keyed=a=>{const ks=v960LineKeys(a);return a.map((x,i)=>[ks[i],x]);};\n const lineConf=(k,rec)=>{try{cloudDeleteConflictEvents.push({id:String(invId||'')+' / charge '+String(rec&&rec.unit||'')+(rec&&rec.total!=null?' $'+rec.total:''),record:rec,line:{inv:String(invId||''),lid:k}});}catch(e){}};")
    s = rep(s, "  if(!bm.has(k)||!v102DeepEqual(bv,v))res.set(k,v);\n }\n for(const k of bm.keys())if(!lm.has(k))res.delete(k);",
               "  /* V960 (NEW-02): deleted on the server, changed here -> stays deleted, our copy goes to review */\n"
               "  if(bm.has(k)&&!rm.has(k)){if(!v102DeepEqual(bv,v))lineConf(k,v);continue;}\n"
               "  if(!bm.has(k)||!v102DeepEqual(bv,v))res.set(k,v);\n }\n"
               " /* deleted here: stays deleted; if the server changed it meanwhile, its changed copy goes to review instead of vanishing */\n"
               " for(const k of bm.keys())if(!lm.has(k)){if(rm.has(k)&&!v102DeepEqual(rm.get(k),bm.get(k)))lineConf(k,rm.get(k));res.delete(k);}")
    s = rep(s, "record:kind==='deleted'?ev.record:null,open:true});",
               "record:kind==='deleted'?ev.record:null,line:ev.line||null,open:true});")
    s = rep(s, "  else if(c.kind==='deleted'){const arr=v955Arr(c.key);",
               "  else if(c.kind==='deleted'&&c.line){/* V960: put a deleted invoice charge back into its invoice (only by this explicit choice) */\n"
               "   const inv=(Array.isArray(db.leaseInv)?db.leaseInv:[]).find(x=>x&&x.id===c.line.inv);if(!inv){v13Notice('That invoice no longer exists, so the charge cannot be put back. Its details are still listed here.','Sync details');return;}\n"
               "   if(!Array.isArray(inv.lines))inv.lines=[];v960StampInv(inv);if(v960LineKeys(inv.lines).includes(c.line.lid)){v13Notice('That charge is already on the invoice.','Sync details');return;}\n"
               "   const rec=JSON.parse(JSON.stringify(c.record));if(!rec.lid)rec.lid=c.line.lid;inv.lines.push(rec);}\n"
               "  else if(c.kind==='deleted'){const arr=v955Arr(c.key);")
    # store ids when invoices are added, and on an invoice when one of its charges is reviewed or disputed
    s = rep(s, "inv.uploaded=new Date().toISOString();INV().unshift(inv);",
               "inv.uploaded=new Date().toISOString();v960StampInv(inv);INV().unshift(inv);")
    s = rep(s, "const l=(inv.lines||[]).find(x=>LK(inv,x)===rk);if(!l)return;if(v)l.stOv=v;else delete l.stOv;n++;",
               "const l=(inv.lines||[]).find(x=>LK(inv,x)===rk);if(!l)return;v960StampInv(inv);if(v)l.stOv=v;else delete l.stOv;n++;")
    s = rep(s, "l.dispId=d.id;l.stOv=d.outcome==='Credited'",
               "v960StampInv(inv);l.dispId=d.id;l.stOv=d.outcome==='Credited'")
    return s
