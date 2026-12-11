"""1.0.977 - Mileage reports: Samsara history through the PCS server (read-only), on top of 1.0.976.

* Distance: a truck that shows N/A because PCS has no saved reading on one of the two boundary days gets its miles
  from Samsara's own odometer history (odometer at local midnight before the period and at the end of it). Both
  readings of such a row come from Samsara, never one saved and one fetched. The row is marked "S". Rows that
  already have two saved readings are not changed. A backwards reading or a jump stays N/A.
* By State: closed calendar months are read from Samsara's state-mileage (IFTA) report. Trucks that already have
  entered or imported state records in that month keep those; Samsara fills the others. Nothing is estimated.
* Nothing is written: not to the saved mileage history, not to the trucks, not to the Fuel store. Answers are kept
  on this computer for a while so the same question is not asked twice.
* The app calls the server function `samsara-mileage` with the signed-in user's own session. The Samsara token
  lives only in the server's secrets. When the function or the token is missing the views work as in 1.0.976.
* Ask AI gets a read-only "mileage reports" data source (same numbers as the views).
"""
import json


def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)


CSS = r""".v977-s{display:inline-block;margin-left:5px;font:700 9px/13px Tahoma,Arial,sans-serif;font-style:normal;width:13px;height:13px;text-align:center;border-radius:3px;background:#e6eefb;color:#1d4f91;border:1px solid #b7cbea;vertical-align:1px;cursor:help}
body.v14-dark .v977-s{background:#1f3350;color:#a9c8f5;border-color:#35527c}
.v977-n{display:inline-block;margin-left:6px;opacity:.9}
.v977-n.warn{color:#9a3412}
body.v14-dark .v977-n.warn{color:#fdba74}
@media print{.v977-s{border:0;background:none;color:inherit;width:auto}}"""

SAM = r""" /* ---------- Samsara through the PCS server (read-only): odometer at a past midnight, state miles of a closed month ---------- */
 const SAM={odo:{},ifta:{},busy:{},fail:{},msg:'',warn:false,calls:0,co:''};
 const samCo=()=>{try{return (typeof cloud!=='undefined'&&cloud.on&&cloud.sb&&cloud.company)?String(cloud.company):'';}catch(e){return '';}};
 /* answers belong to one company: after a company switch nothing of the previous company is kept in memory */
 const samOn=()=>{try{const co=samCo();if(co!==SAM.co){SAM.co=co;SAM.odo={};SAM.ifta={};SAM.busy={};SAM.fail={};SAM.msg='';SAM.warn=false;}return !!(co&&cloud.sb.functions&&typeof cloud.sb.functions.invoke==='function');}catch(e){return false;}};
 /* answers are kept in this browser's own small database (not in the space PCS uses for its data), so the same
    question is not asked twice */
 const samDb=()=>new Promise((res,rej)=>{try{const r=indexedDB.open('pcsSamCache',1);r.onupgradeneeded=()=>r.result.createObjectStore('c',{keyPath:'k'});r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error);}catch(e){rej(e);}});
 async function samGet(k){try{const d=await samDb();const x=await new Promise(res=>{const q=d.transaction('c').objectStore('c').get(samCo()+':'+k);q.onsuccess=()=>res(q.result||null);q.onerror=()=>res(null);});d.close();return x&&x.t&&Date.now()-x.t<x.ttl?x.v:null;}catch(e){return null;}}
 async function samPut(k,v,ttl){try{const d=await samDb();await new Promise(res=>{const t=d.transaction('c','readwrite'),s=t.objectStore('c');s.put({k:samCo()+':'+k,t:Date.now(),ttl,v});
   const c=s.openCursor();c.onsuccess=()=>{const cur=c.result;if(!cur)return;const x=cur.value;if(!x||!x.t||Date.now()-x.t>=x.ttl)cur.delete();cur.continue();};t.oncomplete=res;t.onerror=res;t.onabort=res;});d.close();}catch(e){}}
 async function samCall(body){if(!samOn())return {ok:false,reason:'off'};SAM.calls++;
  try{const r=await Promise.race([cloud.sb.functions.invoke('samsara-mileage',{body:Object.assign({company:samCo()},body)}),new Promise(res=>setTimeout(()=>res(null),45000))]);
   if(r&&r.data&&typeof r.data==='object')return r.data;
   let j=null;try{j=await r.error.context.json();}catch(e){}
   return (j&&typeof j==='object'&&j.reason)?j:{ok:false,reason:'net',why:'The Samsara history service could not be reached.'};}
  catch(e){return {ok:false,reason:'net',why:'The Samsara history service could not be reached.'};}}
 const samShown=()=>!!document.querySelector('.v976m');
 const samDone=()=>{SAM.rev=(SAM.rev||0)+1;if(samShown())rr();try{if(mdiWindows.has('fuelpurchases')&&window.FA9&&FA9.cur)FA9.cur.reload(false);}catch(e){}};   /* the Fuel report shows the same miles */
 const samTry=k=>!SAM.busy[k]&&!(SAM.fail[k]&&Date.now()-SAM.fail[k]<300000);
 const samWhy=r=>{SAM.warn=true;SAM.msg=r.reason==='not-configured'?((()=>{try{return v9IsAdm();}catch(e){return false;}})()?'Samsara history is not switched on for this company yet.':''):r.reason==='off'?'':(r.why||'Samsara history is not available right now.');};
 /* a Samsara vehicle -> the PCS truck. The same rule as the live map (stored Samsara id first, then the unit number in
    the vehicle's name), but nothing is stored or linked here. false = that truck belongs to another Samsara vehicle. */
 function samTruck(v){let L=[];try{L=trucksData||[];}catch(e){}const id=String(v.id||''),name=String(v.name||'');
  let t=id?L.find(x=>x&&String(x.samsaraId||'')===id):null;if(t)return t;
  try{const n=v969Num(name);if(n){const g=L.filter(x=>x&&v969Num(x.truck)===n&&!x.samsaraId);if(g.length)t=g.find(x=>String(x.truck)===v965Canon(name))||v969Keeper(g,'');}
   if(!t){t=v70Match(name);if(t&&t.samsaraId&&id&&String(t.samsaraId)!==id)return false;}}catch(e){t=null;}
  return t||null;}
 /* the unit a Samsara vehicle stands for: its PCS truck; without one, the unit number in its name when PCS knows that unit */
 function samUnit(v,K){const t=samTruck(v);if(t)return String(t.truck);if(t===false)return '';const name=String(v.name||'').trim();
  try{const c=v965Canon(name);if(K[c])return c;const n=String(v969Num(name)||'');if(n&&K[n])return n;}catch(e){}
  const toks=name.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean),hit=Object.keys(K).filter(u=>toks.includes(u.toLowerCase()));return hit.length===1?hit[0]:name;}
 const samKnown=()=>{const K={};try{Object.keys(index().by).forEach(u=>{K[u]=1;});(db.fleet||[]).forEach(t=>{if(t&&t.id!=null)K[String(t.id)]=1;});}catch(e){}return K;};
 /* the moment a day ends on this computer's clock; for today: now, to the last 10 minutes */
 const samAt=d=>{if(d>=today()){const n=new Date();n.setMinutes(Math.floor(n.getMinutes()/10)*10,0,0);return n.toISOString();}const m=ISO.exec(d);return new Date(+m[1],+m[2]-1,+m[3]+1,0,0,0,0).toISOString();};
 function samOdoLoad(days){if(!samOn())return;const need=[];
  days.forEach(d=>{const at=samAt(d);if(SAM.odo[at]||!samTry('o:'+at)||need.some(x=>x.at===at))return;need.push({d,at});});
  if(!need.length)return;const batch=need.slice(0,8);batch.forEach(x=>{SAM.busy['o:'+x.at]=1;});
  const co=SAM.co;(async()=>{try{const ask=[];for(const x of batch){const c=x.d<today()?await samGet('o:'+x.at):null;if(co!==samCo())return;if(c)SAM.odo[x.at]=c;else ask.push(x);}
    if(ask.length){const r=await samCall({op:'odo',at:ask.map(x=>x.at)});if(co!==samCo())return;
     if(r&&r.ok&&r.at){SAM.msg='';SAM.warn=false;ask.forEach(x=>{const L=(r.at[x.at]||[]).map(v=>({id:v.id,name:v.name,obd:v.obd,gps:v.gps,at:v.obdAt||v.gpsAt||''}));SAM.odo[x.at]=L;if(x.d<today())samPut('o:'+x.at,L,30*864e5);});}
     else{ask.forEach(x=>{SAM.fail['o:'+x.at]=Date.now();});samWhy(r||{});}}}
   catch(e){batch.forEach(x=>{SAM.fail['o:'+x.at]=Date.now();});}
   if(co!==samCo())return;batch.forEach(x=>{delete SAM.busy['o:'+x.at];});samDone();})();}
 /* unit -> every Samsara vehicle that stands for it at that moment (a replaced device can leave two) */
 function samOdoMap(d){const L=SAM.odo[samAt(d)];if(!L)return null;let sig='';try{sig=(trucksData||[]).length+':'+(trucksData||[]).filter(t=>t&&t.samsaraId).length+':'+index().days.length;}catch(e){}
  if(L.__m&&L.__n===sig)return L.__m;const m={};
  const K=samKnown();L.forEach(v=>{const u=samUnit(v,K);if(!u)return;(m[u]=m[u]||[]).push(v);});
  try{Object.defineProperty(L,'__m',{value:m,writable:true,enumerable:false});Object.defineProperty(L,'__n',{value:sig,writable:true,enumerable:false});}catch(e){}return m;}
 const SAMNA=/^no odometer reading/;
 /* one N/A row: both boundary readings from Samsara, or it stays N/A */
 function samFill(u,r,p,want){if(r.mi!=null||!SAMNA.test(r.why||'')||!samOn())return r;const t=today();if(p.start>t)return r;
  const before=plus(p.start,-1),e2=p.end>t?t:p.end;want[before]=1;want[e2]=1;
  const a=samOdoMap(before),b=samOdoMap(e2);if(!a||!b)return Object.assign(r,{samWait:!!(SAM.busy['o:'+samAt(before)]||SAM.busy['o:'+samAt(e2)])});
  /* both readings must come from the same Samsara vehicle; with several, the one that reported last */
  let x=null,y=null,k='';(b[u]||[]).slice().sort((p,q)=>String(q.at||'').localeCompare(String(p.at||''))).some(e=>{const s=(a[u]||[]).find(z=>z.id===e.id);if(!s)return false;const kk=(s.obd!=null&&e.obd!=null)?'obd':(s.gps!=null&&e.gps!=null)?'gps':'';if(!kk)return false;x=s;y=e;k=kk;return true;});
  if(!k)return r;
  const mi=Math.round((y[k]-x[k])*10)/10;if(!(mi>=0)||mi>MAXDAY*(gapD(before,e2)+1))return r;
  return {mi,from:Math.round(x[k]),to:Math.round(y[k]),partial:p.end>=t,sam:true,samKind:k};}
 /* state miles: whole calendar months inside the period */
 function samMonths(p){const out=[];let d=D(p.start);d=new Date(d.getFullYear(),d.getMonth(),1,12);
  for(let i=0;i<36;i++){const y=d.getFullYear(),m=d.getMonth(),s=y+'-'+P2(m+1)+'-01',e=isoOf(new Date(y,m+1,0,12));if(s>p.end)break;if(s>=p.start&&e<=p.end)out.push({k:y+'-'+P2(m+1),y,m:m+1,start:s,end:e});d=new Date(y,m+1,1,12);}
  return out;}
 function samIftaLoad(p){if(!samOn())return;const t=today();
  for(const mo of samMonths(p)){if(mo.end>=t){SAM.ifta[mo.k]=SAM.ifta[mo.k]||{open:true};continue;}
   if(SAM.ifta[mo.k]||SAM.busy['i:'+mo.k])continue;if(!samTry('i:'+mo.k))continue;SAM.busy['i:'+mo.k]=1;
   const co=SAM.co;(async()=>{try{const c=await samGet('i:'+mo.k);if(co!==samCo())return;if(c)SAM.ifta[mo.k]=c;
     else{const r=await samCall({op:'ifta',year:mo.y,month:mo.m});if(co!==samCo())return;
      if(r&&r.ok&&Array.isArray(r.vehicles)){SAM.msg='';SAM.warn=false;const v={start:mo.start,end:mo.end,vehicles:r.vehicles.map(x=>({id:x.id,name:x.name,st:x.st}))};SAM.ifta[mo.k]=v;samPut('i:'+mo.k,v,7*864e5);}
      else if(r&&r.reason==='not-ready'){SAM.ifta[mo.k]={open:true};}
      else{SAM.fail['i:'+mo.k]=Date.now();samWhy(r||{});}}}
    catch(e){SAM.fail['i:'+mo.k]=Date.now();}
    if(co!==samCo())return;delete SAM.busy['i:'+mo.k];samDone();})();
   return;}}   /* one month at a time; the next one is asked when this one has arrived */
 /* Samsara's records for the months already here; a truck with entered or imported records in a month keeps those */
 function samStateRecs(out){const have={};out.forEach(x=>{const d=x.span?x.span.start:x.date;let u=x.unit;try{const t=v969Find(x.unit);if(t)u=String(t.truck);}catch(e){}have[u+'|'+String(d||'').slice(0,7)]=1;});
  const K=samKnown();Object.keys(SAM.ifta).sort().forEach(k=>{const mo=SAM.ifta[k];if(!mo||!mo.vehicles)return;
   mo.vehicles.forEach(v=>{const u=samUnit(v,K)||String(v.name||v.id);if(have[u+'|'+k])return;
    Object.keys(v.st||{}).forEach(st=>{out.push({date:mo.start,span:{start:mo.start,end:mo.end},unit:u,state:st,miles:Number(v.st[st])||0,src:'Samsara'});});});});
  return out;}
 function samStateNote(p){if(!samOn())return '';const ms=samMonths(p);
  if(SAM.msg)return SAM.msg;
  if(!ms.length)return 'Samsara reports state miles by calendar month – choose Month, Quarter or Year to see them.';
  if(ms.some(m=>SAM.busy['i:'+m.k]))return 'Reading state miles from Samsara…';
  if(ms.some(m=>!SAM.ifta[m.k]))return ms.some(m=>SAM.fail['i:'+m.k])?'':'Reading state miles from Samsara…';
  const open=ms.filter(m=>SAM.ifta[m.k]&&SAM.ifta[m.k].open);
  if(open.length)return 'Samsara releases the state miles of a month after it ends'+(open.length<ms.length?' – '+open.map(m=>m.k).join(', ')+' not included.':'.');
  if(ms[0].start>p.start||ms[ms.length-1].end<p.end)return 'From Samsara only whole calendar months are included ('+ms[0].k+(ms.length>1?' to '+ms[ms.length-1].k:'')+').';
  return '';}
 /* for Ask AI: the last three months that have ended, asked once */
 function samPreload(){if(!samOn())return;const t=today();let p=shift(period('month',t),-1);for(let i=0;i<3;i++){if(!SAM.ifta[p.start.slice(0,7)]){samIftaLoad(p);}p=shift(p,-1);}}
 /* one truck, one period, for the Fuel report: the same fill the Distance view uses */
 function samFillOne(u,r,p){const want={},o=samFill(String(u),r,p,want),w=Object.keys(want);if(w.length)samOdoLoad(w);return o;}
 window.PCSSAM={state:SAM,on:samOn,months:samMonths,preload:samPreload,fill:samFillOne,rev:()=>SAM.rev||0};

"""

ASK = r"""
/* ===== V977: Ask AI can read the mileage reports (read-only data sets; it cannot change any mileage) ===== */
(function(){const X=(window.AIW_X=window.AIW_X||{ds:[]});X.ds=X.ds||[];
 X.ds.push(function(D,add){const P=window.PCSMILE;if(!P)return;
  const title=g=>{try{return v33mTitle(g);}catch(e){return g;}};
  const r1=v=>Math.round(v*10)/10;
  const rowsFor=(mode,maxBack)=>{const ix=P.index(),days=ix.days;if(!days.length)return [];const out=[],t=P.today();let p=P.period(mode,t);
   for(let i=0;i<maxBack&&p.end>=days[0];i++){const d=P.distance(p,{noLoad:true});
    d.gs.forEach(g=>d.groups[g].forEach(r=>out.push({period_start:p.start,period_end:p.end,unit:r.unit,leasing:title(g),miles:r.mi==null?'N/A':r1(r.mi),available:r.mi==null?'no':'yes',reason_not_available:r.mi==null?String(r.why||''):'',start_odometer:r.from==null?'':r.from,end_odometer:r.to==null?'':r.to,period_finished:d.partial?'no (miles to date)':'yes',source:r.sam?'Samsara odometer history':'PCS saved odometer readings'})));
    p=P.shift(p,-1);}
   return out;};
  const how=' Miles = odometer at the end of the period minus odometer at the end of the day before it. miles is "N/A" when it cannot be verified (see reason_not_available); never guess or estimate an N/A value, and say how many trucks are N/A when giving a total. Read-only.';
  add('miles_driven_by_week',()=>rowsFor('week',160),'Miles driven per truck per week (Monday to Sunday), newest week first; same numbers as Maintenance Reports > Mileage > Distance.'+how);
  add('miles_driven_by_month',()=>rowsFor('month',40),'Miles driven per truck per calendar month, newest first.'+how);
  add('miles_driven_by_day',()=>rowsFor('day',62),'Miles driven per truck per day for the last 62 days, newest first.'+how);
  add('odometer_readings',()=>{const ix=P.index(),out=[];Object.keys(ix.by).forEach(u=>ix.by[u].forEach(x=>out.push({date:x.d,unit:u,leasing:title(x.g),odometer:x.mi})));out.sort((a,b)=>a.date<b.date?1:a.date>b.date?-1:0);return out;},'Saved odometer reading per truck per day (the last reading PCS saved that day), newest first. Read-only: readings are changed only in PCS by a user.');
  add('miles_by_state',()=>{try{const S=window.PCSSAM;if(S&&S.preload)S.preload();}catch(e){}return P.stateRecs().map(x=>({period_start:x.span?x.span.start:x.date,period_end:x.span?x.span.end:x.date,unit:x.unit,state:x.state,miles:r1(x.miles),source:x.src}));},'Miles per truck per state from real state-mileage records only (entered or imported under Fuel > State Mileage, and Samsara\'s state-mileage report for calendar months that have ended). A period with no rows has no data: never estimate state miles. Read-only.');
 });
})();
"""


def patch(s):
    # --- Distance: N/A rows filled from Samsara (both readings), marked ---
    s = rep(s, " /* ---------- Distance ---------- */\n function distance(p){", SAM + " /* ---------- Distance ---------- */\n function distance(p,o){")
    s = rep(s, "const groups={};Object.keys(units).sort(unitSort).forEach(u=>{const r=calc(ix.by[u],p.start,p.end);(groups[units[u]]=groups[units[u]]||[]).push(Object.assign({unit:u},r));});",
            "const groups={},want={};Object.keys(units).sort(unitSort).forEach(u=>{const r=samFill(u,calc(ix.by[u],p.start,p.end),p,want);(groups[units[u]]=groups[units[u]]||[]).push(Object.assign({unit:u},r));});\n  {const w=Object.keys(want);if(w.length&&!(o&&o.noLoad))samOdoLoad(w);}")
    s = rep(s, "return {p,gs,groups,tot:g=>sum(groups[g]||[]),fleet:sum(all),partial:p.end>=t&&p.start<=t,future:p.start>t,days:ix.days};}",
            "return {p,gs,groups,tot:g=>sum(groups[g]||[]),fleet:sum(all),partial:p.end>=t&&p.start<=t,future:p.start>t,days:ix.days,sam:all.filter(r=>r.sam).length,samWait:all.some(r=>r.samWait)};}")
    s = rep(s, """ const cell=r=>r.mi==null?`<span class="v976m-na" title="${esc('Not available – '+r.why)}">N/A</span>`:N(r.mi);""",
            """ const cell=r=>r.mi==null?`<span class="v976m-na" title="${esc('Not available – '+r.why)}">N/A</span>`:N(r.mi)+(r.sam?'<i class="v977-s" title="From Samsara: odometer at the start and at the end of the period. PCS had no saved reading on one of those days.">S</i>':'');""")
    s = rep(s, """ · ${d.gs.map(g=>esc(v33mTitle(g))+' <b>'+(d.tot(g).ok?N(d.tot(g).mi):'N/A')+'</b>').join(' · ')}`;""",
            """ · ${d.gs.map(g=>esc(v33mTitle(g))+' <b>'+(d.tot(g).ok?N(d.tot(g).mi):'N/A')+'</b>').join(' · ')}${d.sam?` <span class="v977-n">· ${d.sam} from Samsara <i class="v977-s">S</i></span>`:''}${d.samWait?' <span class="v977-n">· checking Samsara…</span>':(f.na&&SAM.msg?` <span class="v977-n warn">· ${esc(SAM.msg)}</span>`:'')}`;""")
    # exports say where a number came from
    s = rep(s, "r.mi==null?'Not available: '+r.why:(r.partial?'Period not finished (miles to date)':'Verified from two saved readings'),'PCS odometer history (Samsara readings)']",
            "r.mi==null?'Not available: '+r.why:(r.partial?'Period not finished (miles to date)':(r.sam?'From two Samsara readings':'Verified from two saved readings')),r.sam?'Samsara odometer history (through the PCS server)':'PCS odometer history (Samsara readings)']")
    s = rep(s, "const naTxt=r=>r.mi==null?'N/A':N(r.mi);", "const naTxt=r=>r.mi==null?'N/A':N(r.mi)+(r.sam?' S':'');")
    # --- By State: closed months from Samsara ---
    s = rep(s, "src:String(x.provider||x.batchName||'Imported file')});}));\n  return out;}", "src:String(x.provider||x.batchName||'Imported file')});}));\n  return samStateRecs(out);}")
    s = rep(s, " function byState(p){const recs=stateRecs().filter(x=>inPeriod(x,p)),rows={},jur={},live=fleetNow();",
            " function byState(p){samIftaLoad(p);const recs=stateRecs().filter(x=>inPeriod(x,p)),rows={},jur={},live=fleetNow();")
    s = rep(s, "return {p,list,jur,recs,any:recs.length>0};}", "return {p,list,jur,recs,any:recs.length>0,note:samStateNote(p)};}")
    s = rep(s, "(entered or imported), and later the Samsara state-mileage report once the connection is allowed to read it. Nothing is estimated",
            "(entered or imported), and Samsara's state-mileage report for calendar months that have ended.${d.note?' <b>'+esc(d.note)+'</b>':''} Nothing is estimated")
    s = rep(s, " · “—” means no record, 0 means a recorded zero</div>", " · “—” means no record, 0 means a recorded zero${d.note?` <span class=\"v977-n\">· ${esc(d.note)}</span>`:''}</div>")
    s = rep(s, "/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v976mCss';st.textContent=",
            "/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v977mCss';st.textContent=" + json.dumps(CSS) + ";document.head.append(st);})();\n(function(){const st=document.createElement('style');st.id='v976mCss';st.textContent=")
    # Fuel report: miles of a truck with a missing boundary reading come from the same Samsara fill
    s = rep(s, " mileCalc:(a,s,e,m)=>PCSMILE.calc(a,s,e,m),", " mileCalc:(a,s,e,m)=>PCSMILE.calc(a,s,e,m),\n mileFill:(u,r,p)=>{try{return window.PCSSAM&&PCSSAM.fill?PCSSAM.fill(u,r,p):r;}catch(e){return r;}},\n mileRev:()=>{try{return window.PCSSAM&&PCSSAM.rev?PCSSAM.rev():0;}catch(e){return 0;}},")
    a = "/* ===== Shared AI assistant window: chat with memory, files in/out, whole-app data ===== */"
    assert s.count(a) == 1, 'anchor'
    i = s.index(a)
    return s[:i] + ASK + "\n" + s[i:]
