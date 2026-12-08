"""1.0.969 - One truck per truck number, on top of 1.0.968.

(1) The truck NUMBER decides which truck it is. Sub-unit words (SUB, SUBUNIT, SUB UNIT, Sub-, SUBSTITUTE, in any
    letter case, with or without a space or dash, before or after the number) are ignored when matching; the whole
    number must match (273006 never matches 2730061 or 73006). Names with any other word in them are left alone.
(2) Sub-units are named "123456 Sub". A number that has any sub-unit name anywhere (Trucks list, fleet database,
    inactive / out-of-sheet lists) is a sub-unit; its records are renamed to that template and merged into one.
    The 1.0.965 merge (Trucks list, fleet database, inactive lists, PTI, work orders, ownership snapshot, last odometer,
    sheet-sync state) now uses this rule, so every source maps onto the one truck: Google Sheet sync, Excel import,
    fleet "Add to Truck list", Lists > Trucks Add, the new-truck form, the unit picker, the document intake, the
    mileage import, Samsara.
    In the Trucks list the kept record is the Samsara-linked one, else the one with the most recent odometer
    reading; it fills its empty fields from the others, joins their service history and notes.
(3) Every number's name variants merge automatically (owner's OK of 8 Dec 2026, 489872 included). V969_HOLD is
    empty; a number put in it would be left alone until added to db.truckMergeOK.
(4) Samsara: the truck keeps the Samsara vehicle id (samsaraId) and is matched by it first, so renaming does not
    break the link. For a linked truck the odometer is whatever Samsara shows (also a lower reading); the Google
    Sheet, imports and other copies do not override it (a 10-second check puts the Samsara reading back).
(5) A deleted truck number is not offered again by Samsara; deleted / inactive trucks stay out of the sheet sync
    whatever name variant the sheet uses.
(7) Inactivate / Delete in a truck's window act on the truck as it is when Yes is clicked. Before, a live update
    arriving while the question was open made Inactivate change an old copy (nothing happened) and could make Delete
    remove the last truck of the list instead.
(8) A truck change from another computer now updates this computer's truck list in memory at once. Before, only
    the stored copy changed, and the next save on this computer (any save) wrote its older truck records back - e.g. an
    Inactivate done on another computer came back as Active.
(6) Lease / toll invoice lines keep the unit number as printed (dispute keys use it); the invoice audit and the
    fleet lookup find the truck by number.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

JS = r"""
/* ===== V969: one truck per truck number; sub-units are "123456 Sub"; Samsara link by id ===== */
const V969={last:null,odomFix:0};
const V969_HOLD=[];   // owner, 8 Dec 2026: every number's name variants merge automatically (489872 included); none held
const V969_MK=/(?<![a-z])(sub[\s\-_.]*unit|subunit|substitute|sub)(?![a-z])(?:[\s\-_.]*\d(?!\d))?/gi;
function v969Hold(){const ok=new Set(((typeof db!=='undefined'&&db&&Array.isArray(db.truckMergeOK))?db.truckMergeOK:[]).map(String));return new Set(V969_HOLD.filter(n=>!ok.has(n)));}
function v969Mark(s){V969_MK.lastIndex=0;const r=V969_MK.test(String(s==null?'':s));V969_MK.lastIndex=0;return r;}
/* {n:'273006',sub:true} or null when the name is not "a number plus sub-unit words" */
function v969Parse(id){const s0=String(id==null?'':id).trim();if(!s0)return null;
 const s=s0.toLowerCase().replace(V969_MK,' ');V969_MK.lastIndex=0;
 const tk=s.split(/[\s\-_.#:\/()\[\],]+/).filter(Boolean);if(tk.length!==1||!/^\d+$/.test(tk[0]))return null;
 const n=tk[0].replace(/^0+(?=\d)/,'');if(n.length<2||n.length>8)return null;return {n,sub:v969Mark(s0)};}
function v969Num(id){const p=v969Parse(id);if(p)return p.n;try{const a=v969Old(String(id==null?'':id).trim());const q=v969Parse(a);return q?q.n:'';}catch(e){return '';}}
let v969SubMemo={at:0,set:null};
function v969SubNums(){const now=Date.now();if(v969SubMemo.set&&now-v969SubMemo.at<400)return v969SubMemo.set;const out=new Set();
 const add=nm=>{const s=String(nm==null?'':nm);if(!v969Mark(s))return;const n=v969Num(s);if(n)out.add(n);};
 try{for(const t of (trucksData||[]))if(t)add(t.truck);}catch(e){}
 try{for(const k of ['fleet','fleetOff','fleetSheetOut'])for(const t of (Array.isArray(db[k])?db[k]:[]))if(t)add(t.id);}catch(e){}
 v969SubMemo={at:now,set:out};return out;}
const v969Old=v965Canon;
v965Canon=function(id){const s=String(id==null?'':id).trim();if(!s)return s;
 let p=v969Parse(s);if(!p){const a=v969Old(s);p=v969Parse(a);if(!p)return a;}
 if(v969Hold().has(p.n))return v969Old(s);
 return p.n+((p.sub||v969Mark(s)||v969SubNums().has(p.n))?' Sub':'');};
function v969Same(a,b){if(String(a)===String(b))return true;const x=v969Num(a);if(!x||v969Hold().has(x))return false;return x===v969Num(b);}
const v969Dt=s=>{const m=/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/.exec(String(s||'').trim());if(!m)return 0;const y=+m[3]<100?2000+(+m[3]):+m[3];return y*10000+(+m[1])*100+(+m[2]);};
/* the record kept when several records are one truck: Samsara-linked, else the latest odometer reading, else the plain name */
function v969Keeper(g,c){return g.find(x=>x&&x.samsaraId)||g.slice().filter(x=>x&&v965Num(x.odom)>0).sort((p,q)=>v969Dt(q.odomDate)-v969Dt(p.odomDate))[0]||g.find(x=>String(x.truck)===c)||g[0];}
/* the Trucks-list record for a name or number (exact name first) */
function v969Find(id){const L=(typeof trucksData!=='undefined'&&trucksData)||[];const s=String(id==null?'':id).trim();if(!s)return null;
 const ex=L.find(t=>t&&String(t.truck)===s);if(ex)return ex;const n=v969Num(s);if(!n||v969Hold().has(n)){const a=v969Old(s);return a!==s?(L.find(t=>t&&String(t.truck)===a)||null):null;}
 const g=L.filter(t=>t&&v969Num(t.truck)===n);if(!g.length)return null;if(g.length===1)return g[0];const c=v965Canon(s);return g.find(t=>String(t.truck)===c)||v969Keeper(g,c);}
function v969Deleted(id){const n=v969Num(id);return (Array.isArray(db.fleetDeleted)?db.fleetDeleted:[]).some(x=>String(x)===String(id)||(n&&v969Num(x)===n));}
/* Samsara: matched by the stored vehicle id first; a truck matched by number gets the id stored */
function v969Match(v){const L=(typeof trucksData!=='undefined'&&trucksData)||[];if(!v)return null;const id=v.id!=null?String(v.id):'';
 let t=id?L.find(x=>x&&String(x.samsaraId||'')===id):null;if(t)return t;
 const n=v969Num(v.name);if(n){const g=L.filter(x=>x&&v969Num(x.truck)===n&&!x.samsaraId);if(g.length)t=g.find(x=>String(x.truck)===v965Canon(v.name))||v969Keeper(g,'');}
 if(!t){t=v70Match(String(v.name||""));if(t&&t.samsaraId&&id&&String(t.samsaraId)!==id)t=null;}
 if(t&&id&&!t.samsaraId&&n&&v969Num(t.truck)===n){t.samsaraId=id;t.samsaraName=String(v.name||'');V969.linked=(V969.linked||0)+1;}
 return t||null;}
function v969Linked(v){return !!(v&&v.t&&v.id!=null&&String(v.t.samsaraId||'')===String(v.id));}
/* the odometer of a Samsara-linked truck is the Samsara reading */
function v969Enforce(){let n=0;for(const t of ((typeof trucksData!=='undefined'&&trucksData)||[])){if(!t||!t.samsaraId||t.samsaraOdom==null||t.samsaraOdom==='')continue;
  const s=Number(t.samsaraOdom);if(!isFinite(s))continue;if(v965Num(t.odom)!==s||(t.samsaraAt&&t.odomDate!==t.samsaraAt)){t.odom=v65Fmt(s);if(t.samsaraAt)t.odomDate=t.samsaraAt;n++;}}
 if(n){V969.odomFix+=n;try{if(save()){cloudFlushNow();try{v5Rerender('trucks');v5Rerender('listtrucks');}catch(e){}}}catch(e){}}return n;}
/* unit files kept on this computer follow the truck's new name */
function v969LocalFiles(){try{const all=v16ReadUnitStore();let ch=false;for(const k of Object.keys(all)){if(!k.startsWith('Truck:'))continue;const id=k.slice(6),c=v965Canon(id);if(c===id||!c)continue;
  const dst='Truck:'+c,a=Array.isArray(all[dst])?all[dst]:[],b=Array.isArray(all[k])?all[k]:[];all[dst]=a.concat(b.filter(x=>!a.some(y=>y&&x&&y.name===x.name&&String(y.hash||'')===String(x.hash||''))));delete all[k];ch=true;}
 if(ch)localStorage.setItem(v16StorageKey(),JSON.stringify(all));}catch(e){}}
setTimeout(function v969Tick(){try{v969Enforce();}catch(e){}try{v969LocalFiles();}catch(e){}try{if(typeof cloud!=='undefined'&&cloud&&cloud.on&&cloud.company)v965Run();}catch(e){}setTimeout(v969Tick,10000);},4000);
/* a truck change from another computer reaches this computer's truck list in memory at once (before, only its stored
   copy changed, so the next save on this computer - any save - wrote its older truck records back over the change).
   Records are updated in place, so open questions and the Samsara list keep pointing at the right truck. */
function v969TrucksApply(value){if(!Array.isArray(value)||typeof trucksData==='undefined'||!Array.isArray(trucksData))return;
 const by=new Map();for(const t of trucksData)if(t&&typeof t==='object')by.set(String(t.truck),t);
 const out=value.map(r=>{const c=JSON.parse(JSON.stringify(r));const o=r&&by.get(String(r.truck));if(o){by.delete(String(r.truck));for(const k of Object.keys(o))if(!(k in c))delete o[k];return Object.assign(o,c);}return c;});
 trucksData.splice(0,trucksData.length,...out);}
window.TMSTRUCK={parse:v969Parse,canon:id=>v965Canon(id),find:v969Find,same:v969Same,hold:()=>[...v969Hold()],run:()=>v965Run(),enforce:v969Enforce,state:V969};
"""

# Trucks-list part of the 1.0.965 merge, replaced
OLD_LIST = """ const L=(typeof v5TruckList==='function'&&v5TruckList())||null;
 if(Array.isArray(L))for(const x of L.slice()){if(!x||!isA(x.truck))continue;const c=v965Canon(x.truck),k=L.find(y=>y!==x&&String(y.truck)===c);touched.add(c);ch=true;out.list++;
  if(!k){x.truck=c;continue;}
  if(v965Num(x.odom)>v965Num(k.odom)){k.odom=x.odom;if(x.odomDate)k.odomDate=x.odomDate;}
  v965Fill(k,x,['truck','odom','odomDate','status','down','inactivatedAt','inactivatedBy','inactivatedDate','stopLocation','completed','scheduled']);
  for(const f of ['completed','scheduled']){if(!Array.isArray(k[f]))k[f]=[];const seen=new Set(k[f].map(e=>JSON.stringify(e)));for(const e of (x[f]||[])){const j=JSON.stringify(e);if(!seen.has(j)){k[f].push(e);seen.add(j);}}}
  L.splice(L.indexOf(x),1);}"""
NEW_LIST = """ const L=(typeof v5TruckList==='function'&&v5TruckList())||null;
 if(Array.isArray(L)){const grp=new Map();for(const x of L){if(!x)continue;const c=v965Canon(x.truck);if(!grp.has(c))grp.set(c,[]);grp.get(c).push(x);}
  for(const [c,g] of grp){if(g.length===1&&String(g[0].truck)===c)continue;
   const k=v969Keeper(g,c);touched.add(c);ch=true;out.list+=g.length;
   const od=k.samsaraId?null:g.filter(x=>v965Num(x.odom)>0).sort((p,q)=>v969Dt(q.odomDate)-v969Dt(p.odomDate))[0];
   if(od&&od!==k&&!(v965Num(k.odom)>0)){k.odom=od.odom;if(od.odomDate)k.odomDate=od.odomDate;}
   for(const x of g){if(x===k)continue;
    v965Fill(k,x,['truck','odom','odomDate','status','down','inactivatedAt','inactivatedBy','inactivatedDate','stopLocation','completed','scheduled','notes','samsaraId','samsaraName','samsaraOdom','samsaraAt']);
    if(!k.samsaraId&&x.samsaraId){k.samsaraId=x.samsaraId;k.samsaraName=x.samsaraName;k.samsaraOdom=x.samsaraOdom;k.samsaraAt=x.samsaraAt;}
    const nx=String(x.notes||'').trim();if(nx&&!String(k.notes||'').includes(nx))k.notes=(String(k.notes||'').trim()?String(k.notes).trim()+'\\n':'')+nx;
    for(const f of ['completed','scheduled']){if(!Array.isArray(k[f]))k[f]=[];const seen=new Set(k[f].map(e=>JSON.stringify(e)));for(const e of (x[f]||[])){const j=JSON.stringify(e);if(!seen.has(j)){k[f].push(e);seen.add(j);}}}
    if(!k.mergedFrom)k.mergedFrom=[];if(!k.mergedFrom.includes(String(x.truck)))k.mergedFrom.push(String(x.truck));
    L.splice(L.indexOf(x),1);}
   if(String(k.truck)!==c){if(!k.mergedFrom)k.mergedFrom=[];if(!k.mergedFrom.includes(String(k.truck)))k.mergedFrom.push(String(k.truck));k.truck=c;}}}
 if(Array.isArray(db.fleetDeleted)){const n=[...new Set(db.fleetDeleted.map(x=>v965Canon(x)))];if(n.length!==db.fleetDeleted.length||n.some((v,i)=>v!==db.fleetDeleted[i])){db.fleetDeleted=n;ch=true;}}"""

def patch(s):
    # the V969 block right after the 1.0.965 block (it replaces v965Canon)
    s = rep(s, "/* what the Google Sheet brings in: alternate names become the truck number;", JS + "/* what the Google Sheet brings in: alternate names become the truck number;")
    s = rep(s, OLD_LIST, NEW_LIST)
    # the sheet: deleted trucks are matched by number
    s = rep(s, "const t=L.find(x=>x&&String(x.truck)===id);if((!t&&del.has(id))||(t&&t.status==='Inactive')){remote.delete(id);skip.push(id);}",
               "const t=L.find(x=>x&&String(x.truck)===id)||v969Find(id);if((!t&&(del.has(id)||v969Deleted(id)))||(t&&t.status==='Inactive')){remote.delete(id);skip.push(id);}")
    # a 10-second check replaces the 30-second one
    s = rep(s, "setTimeout(function v965Tick(){try{if(typeof cloud!=='undefined'&&cloud&&cloud.on&&cloud.company)v965Run();}catch(e){}setTimeout(v965Tick,30000);},5000);", "")
    # lookups by number
    s = rep(s, "const getTruck=(id)=>trucksData.find(t=>t.truck===id);",
               "const getTruck=(id)=>trucksData.find(t=>t.truck===id)||(typeof v969Find==='function'?(v969Find(id)||undefined):undefined);")
    s = rep(s, "v92T=id=>(db.fleet||[]).find(t=>t.id===String(id));",
               "v92T=id=>(db.fleet||[]).find(t=>t.id===String(id))||(typeof v969Same==='function'?(db.fleet||[]).find(t=>t&&v969Same(t.id,id)):undefined);")
    s = rep(s, "const tr=(v5TruckList()||[]).find(x=>String(x.truck)===String(l.unit)),ft=v92T(l.unit);",
               "const tr=(v5TruckList()||[]).find(x=>String(x.truck)===String(l.unit))||v969Find(l.unit),ft=v92T(l.unit);", 2)
    s = rep(s, "function v65FindTruck(u){const key=String(u).trim().toLowerCase();return ",
               "function v65FindTruck(u){const key=String(u).trim().toLowerCase();return (typeof v969Find==='function'&&v969Find(u))||")
    s = rep(s, "function v70Match(name){const n=v70Norm(name);if(!n)return null;",
               "function v70Match(name){const n=v70Norm(name);if(!n)return null;try{const f=v969Find(name);if(f)return f;}catch(e){}")
    # new trucks: the canonical name, and never a second truck with the same number
    s = rep(s, "let id=String(f.get('truck')||'').trim();if(!id||getTruck(id)){",
               "let id=String(f.get('truck')||'').trim();id=v965Canon(id);if(!id||getTruck(id)){")
    s = rep(s, " const list=v5Collection(kind),found=list.find(v=>v5Id(v,kind)===id);\n if(!editing&&found){alert(id+' already exists.');return;}",
               " if(isTruck&&!editing)id=v965Canon(id);\n const list=v5Collection(kind),found=list.find(v=>v5Id(v,kind)===id);\n if(!editing&&found){alert(id+' already exists.');return;}\n if(!editing&&isTruck){const ex=v969Find(id);if(ex){alert('Truck '+ex.truck+' already has number '+v969Num(id)+'. One truck per number: open '+ex.truck+' instead.');return;}}")
    s = rep(s, "btn.addEventListener('click',()=>{const id=inp.value.trim();if(!id||find(id))return;",
               "btn.addEventListener('click',()=>{const id=kind==='truck'?v965Canon(inp.value.trim()):inp.value.trim();if(!id||find(id)||(kind==='truck'&&v969Find(id)))return;")
    s = rep(s, "  if(!v92NoList(t))return;const L=v5Collection('trucks');\n  L.push({truck:String(id),",
               "  if(!v92NoList(t)||v969Find(id))return;const L=v5Collection('trucks');\n  L.push({truck:v965Canon(String(id)),")
    s = rep(s, "const addUnit=(k,c)=>{if(k==='trucks'){trucksData.push({truck:c.id,",
               "const addUnit=(k,c)=>{if(k==='trucks'){if(v969Find(c.id))return;trucksData.push({truck:v965Canon(c.id),")
    s = rep(s, "trucksData.push({truck:String(r.unit).trim(),", "trucksData.push({truck:v965Canon(String(r.unit).trim()),")
    s = rep(s, "if(seen.has(k)||v65FindTruck(r.unit))continue;", "if(seen.has(k)||v65FindTruck(r.unit)||v969Deleted(r.unit))continue;")
    s = rep(s, "if(!c||v70Match(num))return;", "if(!c||v70Match(num)||v969Deleted(num))return;")
    # fleet database -> Trucks list: the truck with that number, the canonical name for a new one, Samsara odometer kept
    s = rep(s, "function v92Sync(t,force,explicit){const l=v5TruckList();if(!Array.isArray(l))return;let r=l.find(x=>String(x.truck)===t.id);if(!r){l.push({truck:t.id,",
               "function v92Sync(t,force,explicit){const l=v5TruckList();if(!Array.isArray(l))return;let r=l.find(x=>String(x.truck)===t.id)||v969Find(t.id);if(!r){if(v969Deleted(t.id))return;l.push({truck:v965Canon(t.id),")
    s = rep(s, "if(t.dotDue)r.dotDue=t.dotDue;else if(explicit)r.dotDue='';if(t.odom)r.odom=t.odom;",
               "if(t.dotDue)r.dotDue=t.dotDue;else if(explicit)r.dotDue='';if(t.odom&&!r.samsaraId)r.odom=t.odom;")
    s = rep(s, "try{const q=l.find(x=>String(x.truck)===t.id);if(q)v21UnitCompliance(",
               "try{const q=l.find(x=>String(x.truck)===t.id)||v969Find(t.id);if(q)v21UnitCompliance(")
    # Samsara: match by vehicle id, odometer from Samsara for linked trucks (also lower), deleted numbers not offered
    s = rep(s, "v70Match(v.name)", "v969Match(v)", 5)
    s = rep(s, "if(!master||ign.has(num)||v70Match(nm)||v70Match(num))continue;",
               "if(!master||ign.has(num)||v969Deleted(num)||v969Match(v)||v70Match(nm)||v70Match(num))continue;")
    s = rep(s, "for(const v of list){if(v.kind!=='truck'||!v.t||v.miles==null)continue;const cur=v65Num(v.t.odom);if(isNaN(cur)||v.miles>cur){v.t.odom=v65Fmt(v.miles);v.t.odomDate=day;n++;}}",
               "for(const v of list){if(v.kind!=='truck'||!v.t||v.miles==null)continue;const cur=v65Num(v.t.odom),lk=v969Linked(v);"
               "if(lk&&(Number(v.t.samsaraOdom)!==Number(v.miles)||v.t.samsaraAt!==day)){v.t.samsaraOdom=Number(v.miles);v.t.samsaraAt=day;n++;}"
               "if(isNaN(cur)||v.miles>cur||(lk&&v.miles!==cur)){v.t.odom=v65Fmt(v.miles);v.t.odomDate=day;n++;}}"
               "if(V969.linked){V969.linked=0;n++;}")
    # Inactivate / Delete act on the truck as it is when Yes is clicked (a live update while the question is open
    # replaced the record: Inactivate then changed a stale copy, Delete removed the last truck of the list)
    s = rep(s, "item.status='Inactive';item.inactivatedAt=new Date().toISOString();item.inactivatedBy=activeUser||'';",
               "const it=v5Collection(kind).find(t=>v5Id(t,kind)===id);if(!it)return;it.status='Inactive';it.inactivatedAt=new Date().toISOString();it.inactivatedBy=activeUser||'';")
    s = rep(s, " db.workorders=db.workorders.filter(w=>!wos.includes(w));\n list.splice(list.indexOf(item),1);",
               " db.workorders=db.workorders.filter(w=>!(v9WoUnitType(w)===type&&String(w.unit)===id));\n {const cur=list.find(t=>String(v5Id(t,kind))===id);if(!cur)return;list.splice(list.indexOf(cur),1);}")
    # a truck change from another computer updates the truck list in memory too (see v969TrucksApply)
    s = rep(s, "else if(key==='trucks'){cloudRawSet.call(localStorage,S+'_trucks',JSON.stringify(isDelete?[]:value));}",
               "else if(key==='trucks'){cloudRawSet.call(localStorage,S+'_trucks',JSON.stringify(isDelete?[]:value));try{if(!isDelete&&typeof STORE!=='undefined'&&STORE===S&&typeof v969TrucksApply==='function')v969TrucksApply(value);}catch(e){}}")
    assert s.count('V969: one truck per truck number') == 1
    return s
