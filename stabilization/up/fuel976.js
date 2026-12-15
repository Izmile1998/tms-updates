/* ===== PCS Fuel module 1.0.976 – built from the approved Fuel Audit V9 design =====
   One mount per open Fuel window. Everything is created inside mount() and released by unmount(). */
window.FA9=(function(){let CUR=null;
function mount(ROOT,HOST){
const CLEAN=[];let __d=null;
const onKey=(fn,cap)=>{const h=e=>{if(HOST.active())fn(e);};window.addEventListener('keydown',h,true);CLEAN.push(()=>window.removeEventListener('keydown',h,true));};
/* Fuel module (from the approved Fuel Audit V9 design). No sample records: everything shown is read from the company data. */
/* ---- review triggers: every threshold lives here. They start a review; they never change a total. ---- */
const RULES = { mpgMin:5.0, mpgMax:10.0, costPerMileMax:2.00, periodGallonsPerWeek:1500, singlePurchaseGallons:300, noFuelMinMiles:100, odoMaxMilesPerDay:1500 };
const REPORT_TZ = 'America/New_York';
const REASONS = { FILLED_END:'Filled up at end of week', HALF_TANK:'Ended week on half tank', OTHER_CARD:'Fuelled on another card / cash',
                  TRUCK_CHANGED:'Truck changed', DRIVER_LEFT:'Driver left / swapped', OTHER:'Other (see note)' };
const SEVERE = { LARGE_TXN:1, DUPLICATE:1, UNMAPPED:1 };   // transaction flags that stay open until verified with evidence

/* ---- helpers ---- */
const $=id=>ROOT.querySelector('#fa9-'+id), fid=el=>String(el&&el.id||'').replace(/^fa9-/,'');
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const NA='<span class="mut">–</span>', DASH='<span class="mut">—</span>';
const NF115={};const n=(x,d=0)=>x==null?null:typeof x!=='number'?x.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}):(NF115[d]||(NF115[d]=new Intl.NumberFormat('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}))).format(x);
const fN=(x,d=0)=>x==null?DASH:n(x,d);
const usdC=c=>c==null?DASH:(c<0?'−$':'$')+n(Math.abs(c)/100,2);       // integer cents -> $1,234.56
const usd=x=>x==null?NA:(x<0?'−$':'$')+n(Math.abs(x),2);
const GF115=new Intl.NumberFormat('en-US',{minimumFractionDigits:2,maximumFractionDigits:3});const galT=t=>t==null?'—':typeof t!=='number'?(t/1000).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:3}):GF115.format(t/1000);   // integer thousandths of a gallon (source precision kept)
const gal=t=>t==null?DASH:galT(t);
const miT=x=>x==null?'—':n(x,Math.abs(x-Math.round(x))<5e-7?0:2), miF=x=>x==null?DASH:miT(x);
const ratio=(a,b)=>(a!=null&&b>0)?a/b:null;                            // zero / missing denominator -> null (shown as N/A)
const sum=(a,f)=>a.reduce((s,x)=>s+(f(x)||0),0);
const D=s=>new Date(s+'T00:00:00Z'), iso=d=>d.toISOString().slice(0,10);
const plus=(s,k)=>iso(new Date(+D(s)+k*864e5)), days=p=>Math.round((D(p.end)-D(p.start))/864e5)+1;
const MD115=new Map();const md=s=>{let v=MD115.get(s);if(v===undefined){v=D(s).toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'});if(typeof s==='string'&&MD115.size<5000)MD115.set(s,v);}return v;};
const dow=s=>['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][D(s).getUTCDay()];
const monthOf=s=>{const d=D(s);return{start:iso(new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),1))),end:iso(new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)))}};
const weekOf=s=>{const a=plus(s,-((D(s).getUTCDay()+6)%7));return{start:a,end:plus(a,6)}};   // Monday–Sunday
const within=(x,p)=>x.date>=p.start&&x.date<=p.end;
const label=p=>md(p.start)+' – '+md(p.end);

/* ===================== SOURCE TABLES (filled from the PCS company data; read-only to every calculation) ===================== */
const VEHICLES=[], PURCHASES=[], MILEAGE=[], SUMMARIES=[], BATCHES=[], AUDIT=[];
const EXPLANATIONS={};   // 'vehicleKey|start|end' -> {reasons:[codes],note,by,at}      (user input)
const VERIFIED={};       // purchase id -> {evidence,by,at}                              (user input)
const CORRECTIONS={};    // purchase id -> [{qtyK,kind:'confirmed'|'estimate',reason,by,at}]  (user input; source line never edited)
/* ============================ CALCULATIONS (pure; never write to the source tables) ============================
   Rules carried over unchanged from V5:  billed dollars come from the source; retail − discount (+ known fees) is only an
   expectation; flags, filters, explanations, corrections and the truck's active setting never change a dollar total.
   V6 additions: gallons kept in thousandths (source precision), "not on the source" is null (never $0), and approved
   weekly summaries can fill a period that has no transaction lines – they are never added on top of transactions. */
/* V7: an expectation exists only when BOTH retail and discount are on the source. A missing discount is unknown, not $0.
   A missing fee is also unknown: the expectation is then "before unknown fees" and the line counts as incomplete (expFull). */
const expectedC=p=>p.retailC==null||p.discC==null?null:p.retailC-p.discC+(p.feeC==null?0:p.feeC);
const expFull=p=>p.retailC!=null&&p.discC!=null&&p.feeC!=null;
const diffC=p=>{const e=expectedC(p);return e==null?null:p.netC-e;};        // billed − expected (null when retail is not on the source)
const confirmed=p=>(CORRECTIONS[p.id]||[]).filter(c=>c.kind==='confirmed').slice(-1)[0]||null;
const effQtyK=p=>{if(p.summary)return p.qtyK;if(p.credit&&p.qtyK>0)return 0;   /* 1.1.9 */
  const c=confirmed(p);return c?c.qtyK:p.qtyK;}; // gallons used for MPG; dollars are never touched
const explKey=(key,p)=>key+'|'+p.start+'|'+p.end;
const live=x=>!x.void;
const overlaps=(a,b)=>a.start<=b.end&&a.end>=b.start, inside=(a,p)=>a.start>=p.start&&a.end<=p.end;
const inPeriod=(x,p)=>x.span?inside(x.span,p):within(x,p);                 // mileage given for a whole period counts only when that period is fully selected
const mKey=x=>x.vehicleId||('U:'+x.unitRaw);
const normUnit=u=>String(u??'').trim().toUpperCase();
const vehicleByUnit=u0=>{const k=normUnit(u0);if(!k)return null;const al=MARKS['A|'+k],u=al&&al.to?al.to:u0;const id=HOST.findVehicle(String(u).trim());return id?VEHICLES.find(v=>v.id===id)||null:null;};   /* PCS truck identity rules (one truck per number, Sub naming) */
const COMBINED='Combined weekly summary';
const nsum=(a,f)=>a.every(x=>f(x)!=null)&&a.length?sum(a,f):null;          // null-aware: unknown on any part = unknown total

/* Which approved summaries may feed a period. A summary supplies fuel figures only when the ledger has no purchase
   lines in its period, and mileage only when the ledger has no mileage there. Otherwise it is shown for reconciliation only. */
const WEEKLY_ON=false;   /* 1.1.3: see FINDINGS_113 (D17) before switching this on */
/* state miles of a period. A record of a whole month counts only when the whole month is selected. Records with a single
   date (a daily or weekly file) count by their date – but never on top of a monthly record: in a month that has monthly
   records the dated ones are left out, and the tab says so. */
const ymOf=x=>String((x.span&&x.span.start)||x.date||'').slice(0,7);
const isMonthRec=x=>!!(x.span&&x.span.start&&x.span.end&&x.span.start.slice(0,7)===x.span.end.slice(0,7)&&x.span.start.slice(8)==='01'&&x.span.end===monthOf(x.span.start).end);
let ST_LEFT=0;
function stRecs(p){const A=MILEAGE.filter(x=>live(x)&&!x.day&&inPeriod(x,p)),mm=new Set(A.filter(isMonthRec).map(ymOf));
  const out=A.filter(x=>isMonthRec(x)||!mm.has(ymOf(x)));ST_LEFT=A.length-out.length;return out;}
/* what is on file: every month that has state miles, and how it is recorded */
function stMonths(){const o={};MILEAGE.forEach(x=>{if(!live(x)||x.day)return;const k=ymOf(x);if(!k)return;const e=o[k]=o[k]||{ym:k,monthly:0,dated:0};if(isMonthRec(x))e.monthly++;else e.dated++;});return Object.values(o).sort((a,b)=>a.ym<b.ym?-1:1);}
const ymName=k=>{const d=D(k+'-01');return ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()]+' '+d.getUTCFullYear();};
const ymP=k=>monthOf(k+'-01');
function stPicks(){const M=stMonths().filter(m=>m.monthly),has=new Set(M.map(m=>m.ym)),out=M.map(m=>({l:ymName(m.ym),p:ymP(m.ym),k:'m'}));
  const ys=[...new Set(M.map(m=>m.ym.slice(0,4)))];
  ys.forEach(y=>{[1,2,3,4].forEach(q=>{const ks=[0,1,2].map(i=>y+'-'+String((q-1)*3+i+1).padStart(2,'0'));if(ks.every(k=>has.has(k)))out.push({l:'Q'+q+' '+y,p:{start:ks[0]+'-01',end:ymP(ks[2]).end},k:'q'});});
    const all=[...Array(12)].map((_,i)=>y+'-'+String(i+1).padStart(2,'0'));if(all.every(k=>has.has(k)))out.push({l:'Year '+y,p:{start:y+'-01-01',end:y+'-12-31'},k:'y'});});
  /* every run of months without a hole, when it is longer than one month */
  let run=[];const flush=()=>{if(run.length>1)out.push({l:ymName(run[0])+' – '+ymName(run[run.length-1])+' ('+run.length+' months)',p:{start:run[0]+'-01',end:ymP(run[run.length-1]).end},k:'r'});run=[];};
  M.forEach(m=>{if(run.length){const d=D(run[run.length-1]+'-01'),nx=iso(new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,1))).slice(0,7);if(nx!==m.ym)flush();}run.push(m.ym);});flush();
  return out;}
function stPicksHtml(){const P=stPicks(),cur=S.p.start+'|'+S.p.end;if(!P.length)return '';
  return `<div class="v114-av" id="fa9-stAvail"><span class="mut">On file:</span>${P.map((x,i)=>`<button class="v114-pk${x.p.start+'|'+x.p.end===cur?' on':''}" data-stpick="${i}" title="Show ${esc(x.l)}">${esc(x.l)}</button>`).join('')}</div>`;}
/* months of monthly records that the selected period only touches in part (they cannot be split) */
function stPartial(p){return stMonths().filter(m=>m.monthly).map(m=>({m,q:ymP(m.ym)})).filter(x=>overlaps(x.q,p)&&!inside(x.q,p)).map(x=>ymName(x.m.ym));}
function summaryPlan(p){
  const ok=SUMMARIES.filter(s=>s.status==='approved'&&overlaps(s.period,p));
  const partial=ok.filter(s=>!inside(s.period,p)), full=ok.filter(s=>inside(s.period,p));
  const periods=[...new Map(full.map(s=>[s.period.start+'|'+s.period.end,s.period])).values()].sort((a,b)=>days(a)-days(b)||(a.start<b.start?-1:1));
  const taken=[], entries=[];
  periods.forEach(q=>{
    const here=full.filter(s=>s.period.start===q.start&&s.period.end===q.end);
    const rowsS=here.filter(s=>s.kind==='weekly').slice(-1)[0]||null;
    const fl=here.flatMap(s=>s.kind==='fleet'?[{...s.fleet,source:s.source,sid:s.id}]:(s.blocks||[]).map(b=>({...b,sid:s.id})));
    const comb=fl.filter(f=>!f.source||f.source===COMBINED).slice(-1)[0];
    const figs=comb?[comb]:[...new Map(fl.filter(f=>f.source&&f.source!==COMBINED).map(f=>[f.source,f])).values()];
    const F=figs.length?{sources:figs.map(f=>f.source||COMBINED),retailC:nsum(figs,f=>f.retailC),discC:nsum(figs,f=>f.discC),billedC:nsum(figs,f=>f.billedC),qtyK:nsum(figs,f=>f.qtyK),feeC:nsum(figs,f=>f.feeC)}:null;
    const clash=taken.some(t=>overlaps(t,q));
    /* V7: a summary is never switched off as a whole. Ledger DIESEL lines for the same dates are treated as itemised detail
       of the summary (per truck for a per-truck report, per provider for provider figures); the summary then supplies only
       the remainder that is not itemised. Total = ledger lines + remainder: nothing disappears, nothing is counted twice.
       DEF / reefer / fee lines never displace a diesel summary. */
    const led=PURCHASES.filter(x=>live(x)&&within(x,q)&&x.product==='Diesel'), ledM=MILEAGE.filter(x=>live(x)&&(x.span?overlaps(x.span,q):within(x,q)));
    const uK=x=>x.vehicleId||('U:'+normUnit(x.unitRaw)), rem=(tot,part)=>tot==null?null:Math.max(0,tot-part);
    const ledgerFuel=led.length>0, ledgerMiles=ledM.length>0;
    const rowsBilledC=rowsS?sum(rowsS.rows,r=>r.costC):null, rowsQtyK=rowsS?sum(rowsS.rows,r=>r.qtyK):null, rowsMiles=rowsS?sum(rowsS.rows,r=>r.mi):null;
    let parts=[],remC=0,remQ=0,remMi=0,untouched=!ledgerFuel,useFuel=false,useMiles=false;
    if(rowsS){parts=rowsS.rows.map(r=>{const v=vehicleByUnit(r.unitRaw),k=v?v.id:'U:'+normUnit(r.unitRaw),L=led.filter(x=>uK(x)===k&&(!rowsS.source||rowsS.source===COMBINED||x.provider===rowsS.source)),M=ledM.filter(x=>uK(x)===k);
        const costC=rem(r.costC,sum(L,x=>x.netC)),qtyK=rem(r.qtyK,sum(L,effQtyK)),mi=rem(r.mi,sum(M,x=>x.miles));
        return {r,k,hasL:L.length>0,hasM:M.length>0,costC,qtyK,mi,fuel:!clash&&(!L.length||costC>0||qtyK>0),miles:!clash&&(!M.length||mi>0)};});
      remC=sum(parts.filter(x=>x.fuel),x=>x.costC);remQ=sum(parts.filter(x=>x.fuel),x=>x.qtyK);remMi=sum(parts.filter(x=>x.miles),x=>x.mi);
      useFuel=parts.some(x=>x.fuel);useMiles=parts.some(x=>x.miles);}
    else if(F&&!clash){figs.forEach(f=>{const sc=!f.source||f.source===COMBINED?led:led.filter(x=>x.provider===f.source);const c=rem(f.billedC,sum(sc,x=>x.netC)),g=rem(f.qtyK,sum(sc,effQtyK));
        if(!sc.length||c>0||g>0){useFuel=true;remC+=c||0;remQ+=g||0;}});}
    const ledgerC=ledgerFuel?sum(led,x=>x.netC):null;
    if(!clash)taken.push(q);
    entries.push({period:q,rowsS,F,clash,ledgerFuel,ledgerMiles,ledgerC,useFuel,useMiles,untouched,parts,remC,remQ,remMi,rowsBilledC,rowsQtyK,rowsMiles});
  });
  return {entries,partial};
}

/* 1.1.9: a purchase typed in PCS that has the same truck and day (±1) and nearly the same gallons as a Relay diesel line */
function manualDup119(lines){const R=lines.filter(x=>x.batch!=='pcs-live'&&x.product==='Diesel'&&!x.credit),out=[];
  lines.filter(x=>x.batch==='pcs-live').forEach(x=>{const k=pKey(x),y=R.find(y=>pKey(y)===k&&Math.abs(days({start:x.date<y.date?x.date:y.date,end:x.date<y.date?y.date:x.date})-1)<=1&&Math.abs((y.qtyK||0)-(x.qtyK||0))<=Math.max(1000,(y.qtyK||0)*0.01));if(y)out.push([x,y]);});return out;}
function derive(p){const W=wip(p);
  const lines=PURCHASES.filter(x=>live(x)&&within(x,p)&&!MARKS['N|'+x.id]), gone=[], st=stRecs(p), ms=MILEAGE.filter(x=>x.day&&!x.void&&x.vehicleId&&within(x,p)), diesel=lines.filter(x=>x.product==='Diesel');
  // transaction-level flags
  const tf={}, add=(id,code,text)=>(tf[id]=tf[id]||[]).push({code,text});
  // raised on the SOURCE quantity: a correction never clears a flag, only verification with evidence does
  diesel.forEach(x=>{ if(x.qtyK>RULES.singlePurchaseGallons*1000) add(x.id,'LARGE_TXN','Large single purchase: '+galT(x.qtyK)+' gal on the statement – verify against the statement'); });
  const groups={}; lines.forEach(x=>{if(x.credit)return;const k=[x.vehicleId||x.unitRaw,x.ts,x.product,x.qtyK,x.netC].join('|');(groups[k]=groups[k]||[]).push(x);});
  Object.values(groups).filter(g=>g.length>1).forEach(g=>g.forEach(x=>add(x.id,'DUPLICATE','Possible duplicate: same '+(x.ts.length>10?'time':'date')+', quantity and amount as '+g.filter(y=>y!==x).map(y=>y.txn||('line '+y.line)).join(', '))));
  lines.filter(x=>x.credit&&x.qtyK>0).forEach(x=>add(x.id,'CREDIT_QTY','Credit of '+usdC(x.netC)+' with '+galT(x.qtyK)+' gal on it: the money is counted, the gallons are not – check with Relay'));
  manualDup119(lines).forEach(([x,y])=>{if(!MARKS['K|'+x.id])add(x.id,'MANUAL_DUP','Typed in PCS and looks like the Relay purchase of '+md(y.date)+' ('+galT(y.qtyK)+' gal, '+usdC(y.netC)+')');});
  lines.filter(x=>!x.vehicleId&&!notOurs(x)&&normUnit(x.unitRaw)).forEach(x=>add(x.id,'UNMAPPED','Unit "'+x.unitRaw+'" on the statement is not matched to a truck'));
  const openFlags=id=>VERIFIED[id]?[]:(tf[id]||[]);
  // approved weekly summaries that fill gaps in the ledger
  const plan=summaryPlan(p), contrib={}, slines=[]; let sumMiles=0;
  plan.entries.forEach(e=>{
    if(e.rowsS) e.parts.forEach(pt=>{if(!(pt.fuel||pt.miles))return;(contrib[pt.k]=contrib[pt.k]||[]).push({...pt.r,costC:pt.costC,qtyK:pt.qtyK,mi:pt.mi,fuel:pt.fuel,miles:pt.miles,remainder:pt.hasL||pt.hasM,sid:e.rowsS.id,period:e.period});});
    if(e.useFuel){const whole=e.untouched&&e.F;   // retail / discount of the summary apply only when no part of it is itemised; otherwise they are unknown for the remainder
      slines.push({summary:true,product:'Diesel',provider:(e.F&&e.F.sources.length===1&&e.F.sources[0]!==COMBINED?e.F.sources[0]:'Weekly summary'),netC:e.remC||0,qtyK:e.remQ||0,
        retailC:whole?e.F.retailC:null,discC:whole?e.F.discC:null,feeC:whole?e.F.feeC:null,period:e.period,remainder:!e.untouched});}
  });
  // one row per vehicle with activity or on the roster, plus one row for unmatched purchase lines
  const keys=[...new Set([...VEHICLES.map(v=>v.id),...lines.map(x=>pKey(x)),...ms.map(mKey),...Object.keys(contrib)])];
  const lim=RULES.periodGallonsPerWeek*days(p)/7, fDays113=(()=>{const C=covDays();let k=0;for(let d=p.start;d<=p.end;d=plus(d,1))if(C.has(d))k++;return k;})();   /* days of the period that any miles file covers */
  const rows=keys.map(key=>{
    const v=VEHICLES.find(v=>v.id===key)||null, L=lines.filter(x=>(pKey(x))===key), f=L.filter(x=>x.product==='Diesel'), m=ms.filter(x=>mKey(x)===key);
    const Sx=contrib[key]||[], Sm=[], Sq=Sx.filter(r=>r.fuel&&r.qtyK!=null), Sc=Sx.filter(r=>r.fuel&&r.costC!=null);
    const unitLevel=!!v||key.startsWith('U:');
    let od=null, mi=m.length?r1(sum(m,x=>x.miles)):null;   /* 1.0.994: only the uploaded day figures of this truck */
    const mDays=new Set(m.map(x=>x.date)).size, pDays=fDays113, mPart=mDays>0&&mDays<pDays;   /* 1.1.3: a truck with miles on only some of the uploaded days has no final MPG */
    const fuelIn=lines.length>0||slines.length>0, odAct=!!(od&&od.mi>=RULES.noFuelMinMiles&&fuelIn), gK=(f.length||Sq.length)?sum(f,effQtyK)+sum(Sq,r=>r.qtyK):(Sx.some(r=>r.fuel)?null:0), /* no purchases = 0 gal (as V5); a summary row with an unreadable quantity = not available */
          costC=(f.length||Sc.length)?sum(f,x=>x.netC)+sum(Sc,r=>r.costC):null, otherC=sum(L.filter(x=>x.product!=='Diesel'),x=>x.netC), tracC=(costC||0)+sum(L.filter(x=>x.product==='DEF'||x.product==='Fee'),x=>x.netC);   /* 1.1.9 tractor cost = diesel + DEF + fees; reefer fuel and other charges are not tractor cost */
    const g=gK==null?null:gK/1000, mpg=ratio(mi,g), cpm=ratio(costC==null?null:costC/100,mi), cpmA=ratio((costC==null&&!L.length)?null:tracC/100,mi);   /* cpmA = the $/mi the table shows (diesel + DEF + fees) */
    const drivers=[...new Set([...[...m,...L].sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0).map(x=>x.driver),...Sx.map(r=>/^inactive$/i.test(r.name||'')?'':r.name)].filter(Boolean))];
    const findings=[], nO=!v&&key.startsWith('U:')&&!!MARKS['X|'+key.slice(2)];   /* 1.0.998 */
    L.forEach(x=>(tf[x.id]||[]).forEach(fl=>findings.push({...fl,txnId:x.id,open:!VERIFIED[x.id]})));
    if(unitLevel&&!nO){
      if(g>lim) findings.push({code:'PERIOD_GAL',text:'High diesel volume for the period: '+n(g,0)+' gal'});
      if(!W&&mi>=RULES.noFuelMinMiles&&!(g>0)&&(!od||odAct)) findings.push({code:'NO_FUEL',text:n(mi,0)+' miles recorded, no fuel purchases'});
      Sx.filter(r=>/check/i.test((r.raw&&r.raw.CONDITION)||'')).forEach(r=>findings.push({code:'REPORT_FLAG',text:'Marked “'+String(r.raw.CONDITION).replace(/[,\s]+$/,'')+'” on the weekly report'}));
      if(g>0&&mi==null) findings.push({code:'NO_MILES',text:'Diesel purchased, mileage not available'+(od&&od.why?': '+od.why:'')});
      {const ul=Object.keys(RDRV).length?[...new Set(L.filter(x=>x.drvId&&!(RDRV[x.drvId]&&RDRV[x.drvId].pcs)).map(x=>x.driver||x.drvId))]:[];if(ul.length)findings.push({code:'DRIVER_UNLINKED',info:true,text:'Relay driver not linked to a PCS driver: '+ul.join(', ')});}
      if(!W&&mPart) findings.push({code:'MILES_PART',text:'Miles recorded on '+mDays+' of the '+pDays+' uploaded days – MPG and $/mi are not checked'});
      if(!W&&!mPart&&mpg!=null&&mpg<RULES.mpgMin) findings.push({code:'MPG_LOW',text:'Purchase MPG below '+RULES.mpgMin.toFixed(1)+' (gallons bought ÷ miles of the same days, not measured consumption)'});
      if(!W&&!mPart&&mpg!=null&&mpg>RULES.mpgMax) findings.push({code:'MPG_HIGH',text:'Purchase MPG above '+RULES.mpgMax.toFixed(1)+' (gallons bought ÷ miles of the same days, not measured consumption)'});
      if(!W&&!mPart&&cpmA!=null&&cpmA>RULES.costPerMileMax) findings.push({code:'CPM_HIGH',text:'Total billed above $'+RULES.costPerMileMax.toFixed(2)+' per mile (diesel + DEF + other)'});
      if(v&&!v.active&&(L.length||m.length||Sx.length||mi>0)) findings.push({code:'INACTIVE_ACTIVITY',text:'Truck is marked inactive but has activity in this period'});
    }
    const active=findings.filter(x=>x.open!==false&&!x.info), ex=EXPLANATIONS[explKey(key,p)]||null, severeOpen=active.some(x=>SEVERE[x.code]);
    const status=(!L.length&&!m.length&&!Sx.length&&!odAct&&!(mi>0))?(v&&v.active?'No data':'Inactive'):!active.length?'OK':(ex&&ex.reasons.length&&!severeOpen)?'Explained':'Review';
    return {key,v,unitLevel,notOurs:nO,od,note:[...new Set(Sx.map(r=>String(r.note||'').trim()).filter(Boolean))].join('; '),rcond:[...new Set(Sx.map(r=>String((r.raw&&r.raw.CONDITION)||'').replace(/[,\s]+$/,'')).filter(Boolean))].join('; '),unit:v?v.unit:key.startsWith('U:')?key.slice(2):'Unassigned',driver:drivers.join(', ')||(v&&v.driver)||'',drivers,mi,mDays,pDays,mPart,gK,g,costC,otherC,tracC,mpg,cpm,cpmA,L,f,m,S:Sx,findings,active,ex,status,
            finding:status==='Explained'?ex.reasons.map(r=>REASONS[r]).join('; '):(active[0]||findings[0]||{}).text||(ex&&(ex.reasons.map(r=>REASONS[r]).join('; ')||ex.note))||''};
  });
  // ledger totals: every in-period line, whatever its status, flag, explanation or the truck's active setting
  const prod=k=>{const a=lines.filter(x=>k==='Credits'?x.credit:(!x.credit&&x.product===k));return{k,n:a.length,netC:sum(a,x=>x.netC),gK:sum(a,effQtyK)};};
  const products=[...new Set(lines.filter(x=>!x.credit).map(x=>x.product))].sort((a,b)=>a==='Diesel'?-1:b==='Diesel'?1:a.localeCompare(b)).map(prod); if(lines.some(x=>x.credit)) products.push(prod('Credits'));
  if(slines.length) products.push({k:'Fuel · weekly summary (product not itemised)',n:0,summary:true,netC:sum(slines,x=>x.netC),gK:sum(slines,x=>x.qtyK)});
  const dAll=diesel.concat(slines);
  const agg=(k,a)=>{const kn=a.filter(x=>x.retailC!=null), dk=a.filter(x=>x.discC!=null), ke=a.filter(x=>x.retailC!=null&&x.discC!=null);
    return{k,n:a.filter(x=>!x.summary).length,cnt:a.length,gK:sum(a,effQtyK),retailC:kn.length?sum(kn,x=>x.retailC):null,discC:dk.length?sum(dk,x=>x.discC):null,
      discOnRetailC:sum(ke,x=>x.discC),retailBothC:ke.length?sum(ke,x=>x.retailC):null,expN:ke.length,incomplete:a.length-a.filter(expFull).length,gDiscK:sum(dk,effQtyK),gRetailK:sum(ke,effQtyK),retailMiss:a.length-kn.length,feeC:sum(a,x=>x.feeC),feeMiss:a.filter(x=>x.feeC==null).length,
      netC:sum(a,x=>x.netC),expC:ke.length?sum(ke,expectedC):null,difC:ke.length?sum(ke,diffC):null};};
  const providers=[...new Set(dAll.map(x=>x.provider))].sort().map(k=>agg(k,dAll.filter(x=>x.provider===k))), dz=agg('All providers',dAll);
  // performance cohorts (same trucks in numerator and denominator)
  const cohort=(name,a)=>({name,n:a.length,mi:sum(a,r=>r.mi),gK:sum(a,r=>r.gK),costC:sum(a,r=>r.costC),allC:sum(a,r=>r.tracC),units:a.map(r=>r.unit),keys:a.map(r=>r.key)});
  /* 1.1.9 complete records only: a truck of the PCS list (not "not ours", not unassigned or unmatched) with miles for every uploaded day and diesel gallons */
  const both=rows.filter(r=>r.v&&!r.notOurs&&r.mi>0&&r.g>0&&!r.mPart), part119=rows.filter(r=>r.v&&!r.notOurs&&r.mPart&&r.g>0);
  const C={screened:cohort('Screened: OK trucks',both.filter(r=>r.status==='OK')),flagged:cohort('Review / Explained (both values present)',both.filter(r=>r.status!=='OK')),
           missing:cohort('Miles or diesel missing',rows.filter(r=>r.unitLevel&&(r.L.length||r.m.length||r.S.length)&&!(r.mi>0&&r.g>0))),unmatched:cohort('Not matched to a truck',rows.filter(r=>r.key==='UNMAPPED')),matched:cohort('All trucks with both values',both)};
  const flaggedLines=lines.filter(x=>openFlags(x.id).length);
  return {p,gone,lines,ms,st,diesel,rows,tf,openFlags,products,providers,dz,C,flaggedLines,plan,slines,
    spendC:sum(lines,x=>x.netC)+sum(slines,x=>x.netC),otherC:sum(lines.filter(x=>x.product!=='Diesel'),x=>x.netC),miles:r1(sum(rows,r=>r.mi||0)),mileTrucks:rows.filter(r=>r.mi!=null).length,odoTrucks:0,samTrucks:0,odoNA:ms.length?rows.filter(r=>r.v&&r.mi==null&&r.f.some(x=>x.qtyK>0)):[],
    mpg:ratio(C.screened.mi,C.screened.gK/1000),cpm:ratio(C.screened.costC/100,C.screened.mi),mpgAll:ratio(C.matched.mi,C.matched.gK/1000),cpmAll:ratio(C.matched.costC/100,C.matched.mi),cpmAllIn:ratio(C.matched.allC/100,C.matched.mi),part119:part119.length,
    notListed:rows.filter(r=>!r.v&&r.key.startsWith('U:')).length,
    corrected:diesel.filter(confirmed).length,mileDays:new Set(ms.map(x=>x.date)).size,hasData:lines.length>0||ms.length>0||slines.length>0};
}

function comparePeriod(){const p=S.p;
  if(S.compare==='off')return null;
  if(S.compare==='custom')return S.cmp.start&&S.cmp.end&&S.cmp.start<=S.cmp.end?S.cmp:null;
  if(S.compare==='avg4')return{start:plus(p.start,-28),end:plus(p.start,-1)};
  if(S.compare==='lastMonth'||S.mode==='month')return monthOf(plus(monthOf(p.start).start,-1));
  return{start:plus(p.start,-days(p)),end:plus(p.start,-1)};}

/* =================================== UI =================================== */
const PREF=HOST.prefs()||{}; let pref=PREF.compare||'off';   // per-user preference only, never shared data
const S={tab:'report',mode:'week',p:weekOf(iso(new Date())),compare:pref,cmp:PREF.cmp||{start:plus(weekOf(iso(new Date())).start,-7),end:plus(weekOf(iso(new Date())).start,-1)},filter:'all',q:'',
  drawer:null,sort:'priority',dir:1,child:null,dirty:false,pf:{provider:'all',product:'all',unit:'all',flag:'all'},mUnit:'all',demoBy:HOST.user()};
const stColor=s=>s==='Review'?'red':s==='Explained'?'amber':s==='OK'?'green':'mut';
const stat=s=>`<span class="state ${stColor(s)}"><i class="dot"></i>${s}</span>`;
const metric=(l,v,sub,cmp='')=>`<div class="metric"><label>${l}</label><b>${v}</b><small title="${esc(sub)}">${sub}</small>${cmp?`<small class="cmp" title="${esc(cmp)}">${cmp}</small>`:''}</div>`;
const th=(cols)=>`<thead><tr>${cols.map(([k,l,w,num,tip])=>`<th data-sort="${k}" ${w?`style="width:${w}"`:''} class="${num?'num':''}" ${tip?`title="${tip}"`:''} aria-sort="${S.sort===k?(S.dir===1?'ascending':'descending'):'none'}"><span class="v989-sl">${l}${S.sort===k?`<span class="v989-sa" aria-hidden="true">${S.dir===1?'↑':'↓'}</span>`:''}</span></th>`).join('')}</tr></thead>`;
const RANK={Review:0,Explained:1,OK:2,'No data':3,Inactive:4};
const now=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');};

const todayRT=()=>{try{return new Intl.DateTimeFormat('en-CA',{timeZone:REPORT_TZ,year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());}catch(e){return iso(new Date());}};
/* the newest period that may be shown is the one that holds today (week = Mon-Sun, so the current week may end a few days ahead) */
function capPeriod(){const t=todayRT(),lim=weekOf(t).end;
  if(S.mode==='month'){if(S.p.start>t)S.p=monthOf(t);}
  else if(S.mode==='week'){if(S.p.start>t)S.p=weekOf(t);}
  else{if(S.p.end>lim)S.p={start:S.p.start,end:lim};if(S.p.start>S.p.end)S.p=weekOf(t);}
  const nx=S.mode==='month'?plus(S.p.end,1):plus(S.p.start,days(S.p)),last=nx>t;
  $('next').disabled=last;$('next').title=last?'This is the current period – later dates are not available yet':'Next period';$('start').max=$('end').max=lim;}
/* a drop-down opens right under its own button */
function menuAt(m,b){const M=$(m),B=$(b);if(!M||!B||M.hidden)return;const r=B.getBoundingClientRect(),R=ROOT.getBoundingClientRect(),k=R.width/(ROOT.offsetWidth||R.width)||1;M.style.top=Math.round((r.bottom-R.top)/k+3)+'px';M.style.right=Math.max(4,Math.round((R.right-r.right)/k))+'px';M.style.left='auto';}
function drawPbar(){const on=S.pbar!==false;$('toolbar').hidden=!on;$('pbarBtn').classList.toggle('on',on);$('pbarBtn').setAttribute('aria-pressed',on);const f=$('filter'),o=f&&f.options[f.selectedIndex];
  $('pon').hidden=on;$('pon').textContent=(S.mode==='month'?$('date').textContent:label(S.p))+(o&&f.value!=='all'?' · '+o.textContent.replace(/ · \d+$/,''):'')+(S.q?' · “'+S.q+'”':'');$('pon').title='Period and filters in use – click the clock to change them';}
function render(){
  capPeriod();
  const keep=$('gridwrap').scrollTop, d=derive(S.p), cp=comparePeriod(), c=cp?derive(cp):null, cOK=c&&c.hasData;
  $('date').textContent=S.mode==='month'?D(S.p.start).toLocaleDateString('en-US',{month:'long',year:'numeric',timeZone:'UTC'}):label(S.p);
  $('start').value=S.p.start;$('end').value=S.p.end;$('cs').value=S.cmp.start;$('ce').value=S.cmp.end;
  $('custom').hidden=S.mode!=='custom';$('compare').hidden=!(S.tab==='report'&&(S.cmpOn||S.compare!=='off'));$('customCompare').hidden=S.compare!=='custom'||S.tab!=='report';$('compare').value=S.compare;
  $('addBtn').hidden=$('importBtn').hidden=false;$('addBtn').classList.toggle('off',!PERM.write);$('importBtn').classList.toggle('off',!PERM.write);
  ROOT.querySelectorAll('[data-mode]').forEach(b=>{b.classList.toggle('primary',b.dataset.mode===S.mode);b.setAttribute('aria-pressed',b.dataset.mode===S.mode);});
  ROOT.querySelectorAll('[data-tab]').forEach(b=>{b.classList.toggle('active',b.dataset.tab===S.tab);b.setAttribute('aria-selected',b.dataset.tab===S.tab);});
  $('printHead').textContent='Fuel · '+({report:'Report',purchases:'Purchases',mileage:'State mileage'}[S.tab])+' · '+label(S.p)+', '+D(S.p.end).getUTCFullYear();
  $('foot2').textContent='Week = Mon–Sun · '+REPORT_TZ+' · '+'miles file on '+d.mileDays+' of '+days(S.p)+' days'
  if(S.tab==='report') renderReport(d,c,cp,cOK); else if(S.tab==='purchases') renderPurchases(d); else renderMileage(d);
  $('gridwrap').scrollTop=keep;if(S.tab==='purchases')purDraw($('gridwrap').scrollTop,false);
  drawPbar();
  __d=d; v7after(); savePrefs();
}

function renderReport(d,c,cp,cOK){
  const same=cp&&days(cp)===days(S.p), dn=days(S.p), cn=cp?days(cp):1;
  // comparison text is neutral: actual totals when the spans match, otherwise clearly-labelled daily rates
  const cmpTot=(cur,old,fmt)=>!cp?'':!cOK?'vs '+label(cp)+': N/A':same?`${cur-old>=0?'+':'−'}${fmt(Math.abs(cur-old))} vs ${label(cp)} (${fmt(old)})`:`per day ${fmt(cur/dn)} vs ${fmt(old/cn)} (${label(cp)})`;
  const matched=cOK?d.rows.filter(r=>r.unitLevel&&r.status==='OK'&&r.mi>0&&r.g>0&&c.rows.some(o=>o.key===r.key&&o.status==='OK'&&o.mi>0&&o.g>0)):[];
  const mm=(rows,f)=>{const a=rows.map(f);return{mi:sum(a,r=>r.mi),g:sum(a,r=>r.gK)/1000,cost:sum(a,r=>r.costC)/100};}, A=mm(matched,r=>r), B=cOK?mm(matched,r=>c.rows.find(o=>o.key===r.key)):null;
  const cmpRatio=(x,y,fmt)=>!cp?'':(!cOK||x==null||y==null)?'vs '+label(cp)+': N/A':`${x-y>=0?'+':'−'}${fmt(Math.abs(x-y))} on the same ${matched.length} trucks (${fmt(y)})`;
  const s=d.C.screened, money0=v=>'$'+n(v,2), int=v=>miT(v), g1=v=>n(v,2);
  const z=d.dz, dif=z.difC, reviews=d.rows.filter(r=>r.status==='Review').length, gz=z.gK/1000;
  const sumNote=d.slines.length?(d.lines.length?' · part from weekly summary':' · from weekly summary'):'';
  const feeTxt=!z.cnt?'':z.feeMiss===z.cnt?'fees not on the source':z.feeMiss?'fees known for part of the lines':'includes billed fees';
  const pct=z.retailC?z.discOnRetailC/z.retailC*100:null, expDisc=z.retailC==null?null:z.retailC-z.discOnRetailC;
  // V6: four cards only – Discounted Price (billed), Quantity, DPPU, Discount
  let h=`<div class="summary v6">`+
    metric('Discounted Price · billed diesel',z.cnt?usdC(z.netC):NA,z.cnt?'Amount billed by providers · '+feeTxt+sumNote:'No diesel recorded for this period',cmpTot(z.netC/100,c?c.dz.netC/100:0,money0))+
    metric('Quantity · diesel gallons',z.cnt?gal(z.gK):NA,`${z.n} diesel line${z.n===1?'':'s'}${d.corrected?' · '+d.corrected+' corrected':''}${sumNote}`,cmpTot(gz,c?c.dz.gK/1000:0,g1))+
    metric('DPPU · billed $ per gallon',z.gK?usd(z.netC/100/gz):NA,'Billed diesel ÷ diesel gallons')+
    metric('Discount',z.discC==null?NA:usdC(z.discC),z.discC==null?(z.cnt?'Not on the source data':'No diesel recorded'):`${pct==null?'Discount % N/A':n(pct,2)+'% of retail'} · before fees${z.retailMiss&&z.retailC!=null?' · retail missing on '+z.retailMiss+' line(s)':''}`)+`</div>`;
  h+=`<div class="ops">`+
    metric('Total mileage',d.mileTrucks?miF(d.miles):NA,`${d.mileTrucks} truck${d.mileTrucks===1?'':'s'} reporting`,cmpTot(d.miles,c?c.miles:0,int))+
    metric('MPG · screened',d.mpg==null?NA:n(d.mpg,2),`${s.n} OK truck${s.n===1?'':'s'} · purchase-based`,cmpRatio(ratio(A.mi,A.g),B&&ratio(B.mi,B.g),v=>n(v,2)))+
    metric('PM · screened',d.cpm==null?NA:usd(d.cpm),`${s.n} OK truck${s.n===1?'':'s'} · cost per mile`,cmpRatio(ratio(A.cost,A.mi),B&&ratio(B.cost,B.mi),v=>usd(v)))+
    metric('Trucks to review',n(reviews),`${d.rows.length} row${d.rows.length===1?'':'s'}${d.rows.some(r=>r.key==='UNMAPPED')?' including unmatched':''}`)+`</div>`;
  h+=`<div class="finance"><span class="mut">Total recorded spend</span><b>${usdC(d.spendC)}</b><span class="mut">· all products</span>`+
    (dif?`<button class="linkbtn" id="fa9-reconBtn" title="Billed differs from retail − discount + known fees. This is a difference to check against the statements, not a confirmed overcharge.">${usdC(dif)} to reconcile${z.feeMiss?' · before unknown fees':''}</button>`:'')+
    (d.slines.length?`<span class="tag mut" title="No transaction lines exist for ${d.slines.length>1?'these weeks':'this week'}; the figures come from an approved weekly summary.">Weekly summary data</span>`:'')+
    (d.plan.entries.some(e=>!e.useFuel&&!e.useMiles)?`<span class="tag mut" title="Transaction lines exist for the same dates, so the approved weekly summary is not added to the totals. Open Financial details to compare.">Weekly summary: comparison only</span>`:'')+
    (d.notListed?`<span class="tag amber" title="These unit numbers are on the weekly report or mileage file but not in the truck list.">${d.notListed} unit${d.notListed>1?'s':''} not in truck list</span>`:'')+
    (d.plan.partial.length?`<span class="tag amber" title="A weekly summary covers only part of the selected dates, so it is left out rather than split.">${d.plan.partial.length} summary only partly inside these dates – not included</span>`:'')+
    `<span class="sp"></span><button id="fa9-cohortBtn" aria-expanded="${S.drawer==='cohort'}">MPG coverage ${S.drawer==='cohort'?'▴':'▾'}</button><button id="fa9-providerBtn" aria-expanded="${S.drawer==='providers'}">Financial details ${S.drawer==='providers'?'▴':'▾'}</button></div>`;
  if(d.flaggedLines.length) h+=`<div class="notice"><strong>${d.flaggedLines.length} purchase${d.flaggedLines.length>1?'s':''} to verify · ${usdC(sum(d.flaggedLines,x=>x.netC))}</strong><span>Included in totals.</span><span class="sp"></span><button id="fa9-reviewBtn">Open ${d.flaggedLines.length>1?'these purchases':'this purchase'} ›</button></div>`;
  const fv=(l,v,cls='',tip='')=>`<div ${tip?`title="${tip}"`:''}><small>${l}</small><b class="${cls}">${v}</b></div>`, part=z.retailMiss&&z.retailC!=null?' · lines with retail':'';
  h+=`<div class="drawer" id="fa9-provDrawer" ${S.drawer==='providers'?'':'hidden'}><div><h4>Diesel financial breakdown · recorded amounts come from the source, calculated ones are marked</h4><div class="finance-values" id="fa9-finValues">`+
    fv('Retail Price',z.retailC==null?NA:usdC(z.retailC),'','Recorded: price before discount, from the provider')+
    fv('Discount',z.discC==null?NA:usdC(z.discC),'green','Recorded: provider savings')+
    fv('Expected price · calc.',expDisc==null?NA:usdC(expDisc),'','Calculated: retail − discount'+part)+
    fv('Fees',z.feeMiss===z.cnt&&z.cnt?'<span class="mut">unknown</span>':usdC(z.feeC)+(z.feeMiss?' <span class="mut">+ unknown</span>':''),'','Recorded where the source lists them')+
    fv('Expected + fees · calc.',z.expC==null||(z.feeMiss===z.cnt&&z.cnt)?NA:usdC(z.expC),'',z.feeMiss===z.cnt&&z.cnt?'Cannot be calculated: the source does not list fees':'Calculated: retail − discount + known fees'+part)+
    fv('Actual billed',z.cnt?usdC(z.netC):NA,'strong','Recorded: what the providers charged for diesel')+
    fv(z.feeMiss?'Diff. before unknown fees':'Billed − expected',dif==null?NA:usdC(dif),dif?'warntext':'','Difference to check against the statements – not a confirmed overcharge'+part)+
    fv('DPPU · billed',z.gK?usd(z.netC/100/gz):NA,'','Actual billed ÷ diesel gallons')+
    fv('DPPU · expected',expDisc!=null&&z.gRetailK?usd(expDisc/100/(z.gRetailK/1000)):NA,'','(Retail − discount) ÷ gallons')+
    fv('Quantity',z.cnt?gal(z.gK)+' gal':NA)+
    fv('Discount per gallon',z.discC!=null&&z.gDiscK?usd(z.discC/100/(z.gDiscK/1000)):NA)+
    fv('Discount %',pct==null?NA:n(pct,2)+'%','','Discount ÷ retail × 100')+
    fv('Other products',usdC(d.otherC),'','DEF, reefer, fees, shop items and credits – not in the diesel figures')+
    `</div><h4>By provider</h4>${providerTable(d)}${d.plan.entries.length?`<h4 style="margin-top:8px">Weekly summaries for this period · never added on top of transaction lines</h4>${summaryTable(d)}`:''}</div><div style="flex:0 1 350px"><h4>All products · recorded spend</h4>${productTable(d)}</div></div>`;
  h+=`<div class="drawer" ${S.drawer==='cohort'?'':'hidden'}><div><h4>Which trucks are in each figure · every row is sum of miles ÷ sum of gallons for the same trucks</h4>${cohortTable(d)}</div></div>`;
  $('top').innerHTML=h;


  const prev=new Map(cOK?c.rows.map(r=>[r.key,r]):[]);
  d.rows.forEach(r=>{const o=prev.get(r.key);r.delta=(r.mpg!=null&&o&&o.mpg!=null)?r.mpg-o.mpg:null;r.priority=RANK[r.status];});
  const cnt=s=>d.rows.filter(r=>r.status===s).length;
  const rows=d.rows.filter(r=>(r.unit+' '+r.driver).toLowerCase().includes(S.q)&&(S.filter==='all'||r.status===S.filter)).sort((a,b)=>{
    const k=S.sort; if(k==='priority') return a.priority-b.priority||a.unit.localeCompare(b.unit,undefined,{numeric:true});
    const x=a[k],y=b[k]; if(x==null||x==='')return (y==null||y==='')?0:1; if(y==null||y==='')return -1;
    return (typeof x==='number'?x-y:String(x).localeCompare(String(y),undefined,{numeric:true}))*S.dir;});
  $('filters').innerHTML=`<b>Truck audit</b><span class="mut">${cnt('Review')} to review · ${cnt('Explained')} explained · review rows first</span><span class="sp"></span>`+
    `<select id="fa9-filter" aria-label="Status">${['all','Review','Explained','OK','Inactive','No data'].map(s=>`<option value="${s}" ${S.filter===s?'selected':''}>${s==='all'?'All':s} (${s==='all'?d.rows.length:cnt(s)})</option>`).join('')}</select>`;
  const cols=[['unit','Unit','94px'],['driver','Driver','176px'],['mi','Miles','76px',1],['g','QTY (gal)','86px',1],['costC','Fuel cost','104px',1],['cpm','PM','64px',1],['mpg','MPG (purch.)','98px',1,'Miles ÷ diesel gallons purchased'],
    ...(cp?[['delta','Δ MPG','70px',1,'Change vs '+label(cp)]]:[]),['priority','Status','96px'],['finding','Audit finding','']];
  $('gridwrap').innerHTML=`<table class="grid" id="fa9-grid">${th(cols)}<tbody>${rows.map(r=>{
    const out=r.mpg!=null&&(r.mpg<RULES.mpgMin||r.mpg>RULES.mpgMax), more=r.status==='Review'&&r.active.length>1?`<span class="more">+${r.active.length-1}</span>`:'';
    return `<tr data-row="${r.key}" tabindex="0" class="${S.child&&S.child.type==='truck'&&S.child.key===r.key?'f9sel':''}"><td class="strong num" style="text-align:left">${esc(r.unit)}${!r.v&&r.unitLevel?' <span class="amber" title="Not in the truck list">?</span>':''}</td><td class="v986-dn" title="${esc(r.driver)}">${esc(r.driver)||DASH}</td>`+
      `<td class="num">${miF(r.mi)}</td><td class="num">${gal(r.gK)}</td><td class="num">${usdC(r.costC)}</td><td class="num${r.cpm>RULES.costPerMileMax?' red':''}">${r.cpm==null?DASH:usd(r.cpm)}</td><td class="num${out?' red strong':''}">${r.mpg==null?DASH:n(r.mpg,2)}</td>`+
      (cp?`<td class="num mut">${r.delta==null?'N/A':(r.delta>=0?'+':'−')+n(Math.abs(r.delta),2)}</td>`:'')+
      `<td>${stat(r.status)}</td><td title="${esc(r.findings.map(f=>f.text).join(' · ')||r.finding)}">${esc(r.finding)||DASH}${more}</td></tr>`;}).join('')||`<tr><td colspan="${cols.length}" class="empty">${d.hasData?'No trucks match.':'No purchases or mileage recorded for '+label(S.p)+'. Use Import Data or Manual Entry'+'.'}</td></tr>`}</tbody></table>`;
  $('foot').textContent=`Showing ${rows.length} of ${d.rows.length} rows · Recorded spend ${usdC(d.spendC).replace(/<[^>]+>/g,'')} is every line in the period and does not change with filters, status or explanations`;
}
function providerTable(d){const row=(x,t)=>{const g=x.gK/1000;return `<tr class="${t?'tot':''}"><td>${esc(x.k)}</td><td class="num">${gal(x.gK)}</td><td class="num">${x.retailC==null?NA:usdC(x.retailC)}</td><td class="num green">${x.discC==null?NA:usdC(x.discC)}</td><td class="num">${x.cnt&&x.feeMiss===x.cnt?'<span class="mut">unknown</span>':usdC(x.feeC)}</td><td class="num strong">${usdC(x.netC)}</td><td class="num">${x.gK?usd(x.netC/100/g):NA}</td><td class="num">${x.discC!=null&&x.gDiscK?usd(x.discC/100/(x.gDiscK/1000)):NA}</td><td class="num">${x.retailBothC?n(x.discOnRetailC/x.retailBothC*100,2)+'%':NA}</td><td class="num ${x.difC?'amber strong':'mut'}">${x.difC==null?'N/A':x.difC?usdC(x.difC):'0.00'}</td></tr>`;};
  return `<table class="mini" id="fa9-provTable"><thead><tr><th>Provider</th><th class="num">QTY (gal)</th><th class="num">Retail Price</th><th class="num">Discount</th><th class="num">Fees</th><th class="num" title="Discounted Price as billed by the provider">Billed</th><th class="num">DPPU</th><th class="num">Disc./gal</th><th class="num">Disc. %</th><th class="num" title="Billed − (retail − discount + known fees)">Difference</th></tr></thead><tbody>${d.providers.map(x=>row(x)).join('')}${row(d.dz,1)}</tbody></table>`;}
function productTable(d){return `<table class="mini" id="fa9-prodTable"><thead><tr><th>Product</th><th class="num">Lines</th><th class="num">Gallons</th><th class="num">Billed</th></tr></thead><tbody>${d.products.map(x=>`<tr><td>${esc(x.k)}</td><td class="num">${x.summary?'—':x.n}</td><td class="num">${x.gK?gal(x.gK):DASH}</td><td class="num">${usdC(x.netC)}</td></tr>`).join('')}<tr class="tot"><td>Total recorded spend</td><td class="num">${d.lines.length}</td><td></td><td class="num">${usdC(d.spendC)}</td></tr></tbody></table>`;}
/* difference stated by the weekly summaries themselves (billed − (retail − discount + known fees)); null when no summary carries those figures */
function sumDifC(d){let t=0,k=false;d.plan.entries.forEach(e=>{const F=e.F||{},bil=F.billedC??e.rowsBilledC;if(!e.clash&&F.retailC!=null&&F.discC!=null&&bil!=null){t+=bil-(F.retailC-F.discC+(F.feeC==null?0:F.feeC));k=true;}});return k?t:null;}
function summaryTable(d){const dC=(a,b)=>a==null||b==null?'N/A':usdC(a-b);
  return `<table class="mini" id="fa9-sumTable"><thead><tr><th>Period</th><th>Source</th><th class="num">Retail Price</th><th class="num">Discount</th><th class="num" title="Retail − discount">Expected</th><th class="num">Reported billed</th><th class="num" title="Reported billed − expected, before unknown fees">Difference</th><th class="num">Summary QTY</th><th class="num">Truck rows billed</th><th class="num">Truck rows QTY</th><th>Used for</th></tr></thead><tbody>${d.plan.entries.map(e=>{const F=e.F||{},exp=F.retailC==null||F.discC==null?null:F.retailC-F.discC+(F.feeC==null?0:F.feeC),bil=F.billedC??e.rowsBilledC;
    return `<tr><td>${md(e.period.start)} – ${md(e.period.end)}</td><td>${esc(e.F?e.F.sources.join(' + '):e.rowsS.source)}</td><td class="num">${F.retailC==null?NA:usdC(F.retailC)}</td><td class="num">${F.discC==null?NA:usdC(F.discC)}</td><td class="num">${exp==null?NA:usdC(exp)}</td><td class="num">${F.billedC==null?NA:usdC(F.billedC)}</td><td class="num ${exp!=null&&bil!=null&&bil-exp?'amber strong':''}">${dC(bil,exp)}${exp!=null&&F.feeC==null?' <span class="mut">before fees</span>':''}</td><td class="num">${F.qtyK==null?NA:gal(F.qtyK)}</td><td class="num">${e.rowsS?usdC(e.rowsBilledC):DASH}</td><td class="num ${e.rowsS&&F.qtyK!=null&&F.qtyK!==e.rowsQtyK?'amber':''}">${e.rowsS?gal(e.rowsQtyK):DASH}</td>
      <td>${e.clash?'Not used – overlaps another summary':e.useFuel&&e.untouched?'Report figures (no diesel lines for these dates)':e.useFuel?'Partly itemised: '+usdC(e.ledgerC)+' in ledger lines + '+usdC(e.remC)+' from the summary (not itemised)':'Comparison only – ledger lines cover it ('+usdC(e.ledgerC)+' diesel)'}</td></tr>`;}).join('')}</tbody></table>`;}
function cohortTable(d){
  // Ratios are shown only where miles and gallons come from the SAME trucks. Mixed groups show N/A, never a made-up ratio.
  const row=(x,o={})=>`<tr class="${o.tot?'tot':''}"><td>${x.name}</td><td class="num">${x.n}</td><td class="num">${o.noMiles?DASH:miF(x.mi)}</td><td class="num">${gal(x.gK)}</td><td class="num">${usdC(x.costC)}</td><td class="num">${o.noRatio||ratio(x.mi,x.gK/1000)==null?NA:n(ratio(x.mi,x.gK/1000),2)}</td><td class="num">${o.noRatio||ratio(x.costC/100,x.mi)==null?NA:usd(ratio(x.costC/100,x.mi))}</td><td class="mut units">${esc((x.units||[]).join(', '))}</td></tr>`;
  const m=d.C.matched;
  return `<table class="mini" id="fa9-cohTable"><thead><tr><th>Group</th><th class="num">Trucks</th><th class="num">Miles</th><th class="num">QTY (gal)</th><th class="num">Fuel cost</th><th class="num">MPG (purch.)</th><th class="num">PM</th><th>Units</th></tr></thead><tbody>${row(d.C.screened)}${row(d.C.flagged)}${row({...m,name:'Subtotal: trucks with both miles and diesel',units:[]},{tot:1})}${row(d.C.missing,{noRatio:1})}${row(d.C.unmatched,{noRatio:1,noMiles:1})}${row({name:'All recorded',n:d.C.screened.n+d.C.flagged.n+d.C.missing.n+d.C.unmatched.n,mi:d.miles,gK:d.dz.gK,costC:d.dz.netC,units:['ratio not shown: miles and gallons are not from the same trucks']},{tot:1,noRatio:1})}</tbody></table>`;}


/* ---- 1.1.5: virtual rows for the Purchases table ----
   PV115.a = every line that matches (sorted). Only rows [first, last) are in the page; two spacer rows keep the scroll
   bar and the row striping exactly as with all rows. Rows selected with Ctrl/Shift (class v114-ms) are remembered by id. */
const PV115={a:[],rowH:null,empty:'',head:'',on:false,first:-1,last:0,RH:28,MIN:120,OVER:45,ms:new Set(),raf:0};
function purSync(){ROOT.querySelectorAll('#fa9-pur tr[data-purchase]').forEach(t=>{if(t.classList.contains('v114-ms'))PV115.ms.add(t.dataset.purchase);else PV115.ms.delete(t.dataset.purchase);});}
function purRange(st,ch){const N=PV115.a.length;if(!PV115.on)return [0,N];let f=Math.max(0,Math.floor(st/PV115.RH)-PV115.OVER);if(f>0&&f%2===0)f--;   /* an odd first row keeps the stripes where they are with all rows */
  return [f,Math.min(N,Math.ceil((st+ch)/PV115.RH)+PV115.OVER)];}
function purBody(f,l){const A=PV115.a,N=A.length,sp=h=>h>0?`<tr class="v115-sp" aria-hidden="true" style="height:${h}px"></tr>`:'';
  if(!N)return PV115.empty;let h='';for(let i=f;i<l;i++)h+=PV115.rowH(A[i]);return sp(f*PV115.RH)+h+sp((N-l)*PV115.RH);}
function purTable(all){const N=PV115.a.length;return `<table class="grid" id="fa9-pur" style="min-width:1180px">${PV115.head}<tbody>${all?(N?PV115.a.map(PV115.rowH).join(''):PV115.empty):purBody(PV115.first,PV115.last)}</tbody></table>`;}
function purDraw(st,full){const g=$('gridwrap');if(!g)return;const ch=g.clientHeight||600,[f,l]=purRange(st||0,ch);
  if(full){PV115.first=f;PV115.last=l;g.innerHTML=purTable(false);
    if(PV115.on){const r=g.querySelector('#fa9-pur tr[data-purchase]'),hh=r?r.getBoundingClientRect().height:0;if(hh>8&&Math.abs(hh-PV115.RH)>0.01){PV115.RH=hh;const [f2,l2]=purRange(st||0,ch);PV115.first=f2;PV115.last=l2;g.querySelector('#fa9-pur tbody').innerHTML=purBody(f2,l2);}}
    return;}
  if(!PV115.on||S.tab!=='purchases')return;const tb=g.querySelector('#fa9-pur tbody');if(!tb)return;
  {const vf=Math.floor((st||0)/PV115.RH),vl=Math.ceil(((st||0)+ch)/PV115.RH),N=PV115.a.length;if(!(PV115.first>0&&vf-10<PV115.first)&&!(PV115.last<N&&vl+10>PV115.last))return;}   /* still well inside the drawn rows */
  purSync();const ae=document.activeElement,fid2=ae&&ae.closest&&tb.contains(ae)&&ae.closest('tr[data-purchase]')?ae.closest('tr[data-purchase]').dataset.purchase:null;
  PV115.first=f;PV115.last=l;tb.innerHTML=purBody(f,l);
  if(fid2){const t=[...tb.querySelectorAll('tr[data-purchase]')].find(t=>t.dataset.purchase===fid2);try{if(t)t.focus({preventScroll:true});else{g.tabIndex=-1;g.style.outline='none';g.focus({preventScroll:true});}}catch(e){}}}   /* the keyboard keeps scrolling the list when the focused row has left the drawn part */
{const g=$('gridwrap');if(g)g.addEventListener('scroll',()=>{if(!PV115.on||S.tab!=='purchases'||PV115.raf)return;PV115.raf=requestAnimationFrame(()=>{PV115.raf=0;purDraw(g.scrollTop,false);});},{passive:true});}
function renderPurchases(d){
  const f=S.pf, flagOf=x=>VERIFIED[x.id]&&(d.tf[x.id]||[]).length?'verified':d.openFlags(x.id).length?'open':(CORRECTIONS[x.id]||[]).length?'corrected':'';
  let a=d.lines.filter(x=>(f.provider==='all'||x.provider===f.provider)&&(f.product==='all'||x.product===f.product)&&(f.unit==='all'||(pKey(x))===f.unit)&&(f.flag==='all'||flagOf(x)===f.flag)&&(x.unitRaw+' '+x.driver+' '+x.vendor+' '+(x.state||'')+' '+x.txn+' '+x.provider).toLowerCase().includes(S.q));
  const key=S.sort, get=x=>key==='netgal'?(effQtyK(x)?x.netC/effQtyK(x):null):key==='qty'?effQtyK(x):key==='flag'?flagOf(x):x[key];
  a.sort((x,y)=>{const u=get(x),v=get(y);if(u==null)return v==null?x.seq-y.seq:1;if(v==null)return -1;return (typeof u==='number'?u-v:String(u).localeCompare(String(v),undefined,{numeric:true}))*S.dir||x.seq-y.seq;});
  const A=a,dz=A.filter(x=>x.product==='Diesel');
  $('top').innerHTML=`<div class="finance"><span class="mut">Shown</span><b>${a.length} of ${d.lines.length} lines</b><i class="f9split"></i><span class="mut">Total <b>${usdC(sum(A,x=>x.netC))}</b></span><span class="mut">Diesel <b>${gal(sum(dz,effQtyK))} gal</b></span><span class="mut">Discounts <b class="green">${usdC(sum(A,x=>x.discC))}</b></span><span class="mut">Fees <b>${usdC(sum(A,x=>x.feeC))}</b></span><span class="sp"></span><span class="mut">${d.slines&&d.slines.length?'Period total incl. weekly summary':'Period total, all lines'}: <b>${usdC(d.spendC)}</b></span></div>`;
  const opt=(v,l,cur)=>`<option value="${esc(v)}" ${cur===v?'selected':''}>${esc(l)}</option>`;
  const units=[...new Set(d.lines.map(x=>pKey(x)))].map(k=>[k,k==='UNMAPPED'?'Unmatched':unitLabel(k)]).sort((x,y)=>x[1].localeCompare(y[1],undefined,{numeric:true}));
  $('filters').innerHTML=`<b>Purchase ledger</b><span class="mut">source lines · read-only</span><span class="sp"></span>`+
    `<select id="fa9-pfUnit" aria-label="Unit">${opt('all','All units',f.unit)}${units.map(([k,l])=>opt(k,'Unit '+l,f.unit)).join('')}</select>`+
    `<select id="fa9-pfProvider" aria-label="Provider">${opt('all','All providers',f.provider)}${[...new Set(d.lines.map(x=>x.provider))].sort().map(k=>opt(k,k,f.provider)).join('')}</select>`+
    `<select id="fa9-pfProduct" aria-label="Product">${opt('all','All products',f.product)}${[...new Set(d.lines.map(x=>x.product))].sort().map(k=>opt(k,k,f.product)).join('')}</select>`+
    `<select id="fa9-pfFlag" aria-label="Flag">${opt('all','All lines',f.flag)}${opt('open','To verify',f.flag)}${opt('verified','Verified',f.flag)}${opt('corrected','Corrected',f.flag)}</select>`+
    (Object.values(f).some(v=>v!=='all')?'<button id="fa9-pfClear">Clear filters</button>':'');
  const cols=[['ts','Date','136px'],['unitRaw','Unit','74px'],['driver','Driver','140px'],['state','State','58px'],['qty','Gallons','78px',1],['netgal','Price/Gal','76px',1,'Billed amount ÷ gallons'],['netC','Total','94px',1,'Amount billed by the provider'],['discC','Saved','86px',1,'Provider discount'],['vendor','Vendor',''],['odometer','Odometer','82px',1],['provider','Card','88px',0,'Card / provider'],['product','Classification','98px',0,'Diesel, DEF, reefer, fee, credit…'],['txn','Ref','104px'],['flag','Flag','84px']];
  const rowH=x=>{const c=confirmed(x), fl=flagOf(x);return `<tr data-purchase="${esc(x.id)}" tabindex="0" class="${S.selP===x.id||(S.child&&S.child.type==='purchase'&&S.child.id===x.id)?'f9sel':''}${PV115.ms.has(x.id)?' v114-ms':''}"><td>${dow(x.date)} ${md(x.date)} ${x.ts.slice(11,16)}</td><td class="strong">${nipU(x)}</td><td class="v986-dn">${nipD(x.driver,x.unitRaw)}</td><td>${esc(x.state)}</td>`+
      `<td class="num" ${c?`title="Source quantity ${galT(x.qtyK)} gal; confirmed correction ${galT(c.qtyK)} gal"`:''}>${x.qtyK||c?gal(effQtyK(x))+(c?'*':''):DASH}</td><td class="num">${effQtyK(x)?usd(x.netC*10/effQtyK(x)):DASH}</td><td class="num strong" ${x.netCalc?'title="Calculated – the source has no billed amount"':''}>${usdC(x.netC)}${x.netCalc?'<span class="amber">°</span>':''}</td><td class="num green">${x.discC?usdC(x.discC):DASH}</td>`+
      `<td title="${esc(x.vendor)}">${esc(x.vendor)}</td><td class="num">${fN(x.odometer)}</td><td>${esc(x.provider)}</td><td>${x.credit?'Credit':esc(x.product)}</td><td class="mut">${esc(x.txn||(x.manual?'manual':'row '+x.line))}</td>`+
      `<td>${notOurs(x)?'<span class="tag mut">Not ours</span>':fl==='open'?'<span class="tag amber">To verify</span>':fl==='verified'?'<span class="tag green">Verified</span>':fl==='corrected'?'<span class="tag mut">Corrected</span>':''}</td></tr>`;};
  const g=$('gridwrap'),had=!!g.querySelector('#fa9-pur');purSync();
  PV115.a=a;PV115.rowH=rowH;PV115.empty=`<tr><td colspan="14" class="empty">${d.slines&&d.slines.length&&!d.lines.length?'Summary only: '+label(S.p)+' is recorded as a weekly summary ('+usdC(d.spendC)+'). No individual purchase transactions have been imported for it.':'No purchase lines match in '+label(S.p)+'.'}</td></tr>`;PV115.head=th(cols);PV115.on=a.length>PV115.MIN;PV115.first=-1;
  purDraw(had?g.scrollTop:0,true);
  $('foot').textContent=`${a.length} of ${d.lines.length} lines`+(a.some(confirmed)?' · * = confirmed quantity correction (billed amount unchanged)':'')+(a.some(x=>x.netCalc)?' · ° = billed amount calculated, not on the source':'');$('foot').dataset.more='Double-click a line to open or edit it';
}

const unitLabel=k=>{const v=VEHICLES.find(v=>v.id===k);return v?v.unit:String(k).replace(/^U:/,'');};
function renderMileage(d){
  const a=d.st.filter(x=>(S.mUnit==='all'||mKey(x)===S.mUnit)&&(unitLabel(mKey(x))+' '+(x.state||'')+' '+x.driver).toLowerCase().includes(S.q)), numSort=(x,y)=>unitLabel(x).localeCompare(unitLabel(y),undefined,{numeric:true});
  const states=[...new Set(d.st.map(x=>x.state||'—'))].sort(), ids=[...new Set(a.map(mKey))].sort(numSort), st=x=>x.state||'—';
  const tot=sum(a,x=>x.miles), byState=sum(states,s=>sum(a.filter(x=>st(x)===s),x=>x.miles)), same=Math.abs(byState-tot)<1e-6, fromSum=[];
  $('top').innerHTML=`<div class="finance"><b>${miT(tot)} recorded miles</b><span class="mut">${ids.length} truck${ids.length===1?'':'s'} · ${states.length} state${states.length===1?'':'s'}</span><i class="f9split"></i><span class="${same?'green':'red'}">State columns add up to ${miT(byState)} ${same?'✓ matches':'≠ recorded miles'}</span>`+
    (fromSum.length?`<span class="tag mut" title="Weekly report totals have no state split, so they are not in this grid.">+ ${miT(sum(fromSum,e=>e.rowsMiles))} miles from weekly summary (no state split)</span>`:'')+`<span class="sp"></span><span class="mut" id="fa9-stBasis">${(()=>{const mo=[...new Set(d.st.filter(isMonthRec).map(ymOf))].sort(),dt=d.st.filter(x=>!isMonthRec(x)).length;return (mo.length?'Monthly records: '+(mo.length===1?ymName(mo[0]):ymName(mo[0])+' – '+ymName(mo[mo.length-1])+' ('+mo.length+' months)'):'')+(mo.length&&dt?' · ':'')+(dt?n(dt)+' dated record'+(dt===1?'':'s'):'');})()}</span></div>`
    +stPicksHtml()+(()=>{const pt=stPartial(S.p),nt=[];if(pt.length)nt.push('Not included: '+pt.join(', ')+' – only part of '+(pt.length===1?'that month is':'those months are')+' selected, and a monthly record cannot be split.');if(ST_LEFT)nt.push(n(ST_LEFT)+' dated record'+(ST_LEFT===1?' is':'s are')+' not added: the same month already has monthly records.');return nt.length?`<div class="v994-note" id="fa9-stNote">${esc(nt.join(' '))}</div>`:'';})();
  $('filters').innerHTML=`<b>State mileage</b><span class="sp"></span><select id="fa9-mUnit" aria-label="Unit"><option value="all">All units</option>${[...new Set(d.st.map(mKey))].sort(numSort).map(k=>`<option value="${esc(k)}" ${S.mUnit===k?'selected':''}>Unit ${esc(unitLabel(k))}</option>`).join('')}</select>`;
  if(!ids.length){$('top').innerHTML=`<div class="finance"><b>${stMonths().length?'No state mileage shown for '+esc(label(S.p)):'No state mileage on file'}</b></div>`+stPicksHtml();$('gridwrap').innerHTML=stateEmpty(d);$('foot').textContent='';return;}
  $('gridwrap').innerHTML=`<table class="grid milegrid" id="fa9-mil"><thead><tr><th class="stick">Unit</th><th>Driver</th>${states.map(s=>`<th class="num">${esc(s)}</th>`).join('')}<th class="num">Total</th></tr></thead><tbody>${ids.map(k=>{const r=a.filter(x=>mKey(x)===k);
    return `<tr><td class="strong stick">${esc(unitLabel(k))}${k.startsWith('U:')?' <span class="amber" title="Not in the truck list">?</span>':''}</td><td class="v986-dn">${esc([...new Set(r.map(x=>x.driver).filter(Boolean))].join(', '))}</td>${states.map(s=>{const m=sum(r.filter(x=>st(x)===s),x=>x.miles);return `<td class="num">${m?miT(m):'<span class="mut">·</span>'}</td>`;}).join('')}<td class="num strong">${miT(sum(r,x=>x.miles))}</td></tr>`;}).join('')}`+
    `<tr class="tot"><td class="stick">Total</td><td></td>${states.map(s=>`<td class="num">${miT(sum(a.filter(x=>st(x)===s),x=>x.miles))}</td>`).join('')}<td class="num">${miT(tot)}</td></tr></tbody></table>`;
  $('foot').textContent='Figures as imported (0.1 mile)';
}


/* ---------------- child windows: truck details, purchase details, weekly sheet ---------------- */
function openChild(c){ if(S.dirty){HOST.ask('You have an unsaved explanation. Discard it?').then(ok=>{if(ok){S.dirty=false;openChild(c);}});return;} S.child=c; const el=$('child'); el.hidden=!c; el.classList.toggle('wide',!!c&&c.type==='sheet'); if(c&&!el.dataset.moved){el.style.left='';el.style.top='';} render(); if(c) drawChild(); }
function drawChild(){ const c=S.child,d=__d; if(!c)return;
  if(c.type==='truck'){const r=d.rows.find(r=>r.key===c.key); if(!r){openChild(null);return;} $('ctitle').textContent=(r.unitLevel?'Unit '+r.unit+(r.v?'':' (not in truck list)'):'Unmatched purchases')+' · '+label(S.p); $('cbody').innerHTML=truckBody(r,d);}
  if(c.type==='purchase'){const x=PURCHASES.find(x=>x.id===c.id); if(!x){openChild(null);return;} $('ctitle').textContent='Purchase '+(x.txn||(x.manual?'(manual entry)':'row '+x.line)); $('cbody').innerHTML=purchaseBody(x,d);}
  if(c.type==='sheet'){$('ctitle').textContent='Weekly report – spreadsheet layout'; $('cbody').innerHTML=sheetBody(d);} }
function truckBody(r,d){
  const p=S.p, ex=r.ex, multiWeek=days(p)>7, ro=PERM.write?'':'disabled';
  const drv=r.drivers.map(nm=>{const a=[...r.m,...r.L].filter(x=>x.driver===nm).map(x=>x.date).sort();return esc(nm)+(a.length?' <span class="mut">('+md(a[0])+(a[0]!==a[a.length-1]?' – '+md(a[a.length-1]):'')+')</span>':'');}).join(' · ')||(r.v&&esc(r.v.driver))||'No driver on record';
  const anchor=weekOf(p.end).start, hist=Array.from({length:8},(_,i)=>{const w={start:plus(anchor,-7*i),end:plus(anchor,-7*i+6)},o=derive(w).rows.find(x=>x.key===r.key)||{};return{w,mi:o.mi??null,g:o.g??null,mpg:o.mpg??null,e:EXPLANATIONS[explKey(r.key,w)]};});
  const weekly=multiWeek?hist.filter(h=>h.e&&h.w.end>=p.start&&h.w.start<=p.end):[];
  const states={}; r.m.forEach(x=>states[x.state||'—']=(states[x.state||'—']||0)+x.miles);
  return `<p>${drv}${r.v?` <span class="mut">· ${r.v.vin?'VIN '+esc(r.v.vin):'in the truck list'}${r.v.active?'':' · marked inactive'}</span>`:r.unitLevel?' <span class="amber">· not in the truck list</span>':''}</p>
    <p>${v7stat(r)}${r.status==='OK'?' <span class="mut">No audit findings</span>':''}</p>
    <ul class="find">${r.findings.map(f=>`<li><span class="${f.open===false?'green':SEVERE[f.code]?'red':'amber'}">${f.open===false?'✓':'•'}</span><span>${esc(f.text)}${f.open===false?' <span class="mut">(verified)</span>':''}</span>${f.txnId?`<button data-open-purchase="${esc(f.txnId)}">Open purchase ›</button>`:''}</li>`).join('')}</ul>
    <div class="four"><div title="${esc(r.od?(r.od.mi!=null?(r.od.sam?'Samsara odometer history: ':'Odometer readings saved from Samsara: ')+n(r.od.from,0)+' → '+n(r.od.to,0):r.od.why):'')}"><small>Miles${r.od?(r.od.mi!=null?(r.od.sam?' · Samsara history':' · odometer'):''):''}</small><b>${r.mi==null&&r.od?NA:miF(r.mi)}</b></div><div><small>Gallons</small><b>${gal(r.gK)}</b></div><div><small>Fuel cost</small><b>${usdC(r.costC)}</b></div><div><small>MPG</small><b>${r.mpg==null?NA:n(r.mpg,2)}</b></div><div><small>$/mi</small><b>${r.cpm==null?NA:usd(r.cpm)}</b></div></div>
    <h3>Reason · ${multiWeek?'Review for this whole period':'Explanation'}</h3>
    <div class="reasons">${Object.entries(REASONS).map(([k,v])=>`<label><input type="checkbox" data-reason="${k}" ${ex&&ex.reasons.includes(k)?'checked':''} ${ro}>${v}</label>`).join('')}</div>
    <textarea id="fa9-note" placeholder="Evidence or note (English)" aria-label="Note" ${ro}>${esc(ex?ex.note:'')}</textarea>
    <div class="row"><button class="primary" id="fa9-saveExpl" ${ro}>Save</button><span class="saved" id="fa9-savedMeta">${ex?'Saved by '+esc(ex.by)+' · '+ex.at:PERM.write?'Not saved yet':'View only'}</span></div>
    <p class="saved">Saving an explanation never changes an amount or a total.${r.active.some(f=>SEVERE[f.code])?' Status stays <b>Review</b> until the flagged purchase is verified.':''}</p>
    ${weekly.length?`<h3>Weekly explanations inside this period</h3>${weekly.map(h=>`<p><b>${md(h.w.start)}</b> · ${esc(h.e.reasons.map(x=>REASONS[x]).join('; ')||'Note only')}${h.e.note?' <span class="mut">– '+esc(h.e.note)+'</span>':''}</p>`).join('')}`:''}
    <h3 id="fa9-secPur">Purchases in this period · ${r.L.length}${r.L.length?'<button id="fa9-goPurchases">Open in Purchases ›</button>':''}</h3>
    ${r.L.length?`<table class="mini"><tbody>${r.L.map(x=>`<tr><td>${dow(x.date)} ${md(x.date)}</td><td>${x.credit?'Credit':esc(x.product)}</td><td class="num">${x.qtyK?gal(effQtyK(x)):''}</td><td class="num">${usdC(x.netC)}</td><td>${d.openFlags(x.id).length?'<span class="tag amber">To verify</span>':''}</td></tr>`).join('')}</tbody></table>`:`<p class="mut">${r.S.length?'No individual purchase lines – this period comes from a weekly summary.':'No purchase lines on any card.'}</p>`}
    ${r.S.length?`<h3>From the weekly summary</h3><table class="mini"><thead><tr><th>Week</th><th class="num">Miles</th><th class="num">Fuel cost</th><th class="num">QTY</th><th>As written on the report</th></tr></thead><tbody>${r.S.map(x=>`<tr><td>${md(x.period.start)}</td><td class="num">${x.miles?miF(x.mi):'<span class="mut">not used</span>'}</td><td class="num">${x.fuel?usdC(x.costC):'<span class="mut">not used</span>'}</td><td class="num">${x.fuel?gal(x.qtyK):'<span class="mut">not used</span>'}</td><td class="mut" style="white-space:normal">${esc(Object.entries(x.raw||{}).filter(e=>!/^(UNIT|NAME)$/i.test(e[0])).map(e=>e[0]+': '+e[1]).join(' · '))}</td></tr>`).join('')}</tbody></table>`:''}
    <h3>Mileage in this period${r.m.length?'<button id="fa9-goMileage">Open in State mileage ›</button>':''}</h3>
    <p>${Object.keys(states).length?Object.keys(states).sort().map(s=>`${esc(s)} ${miT(states[s])}`).join(' · '):r.S.some(x=>x.miles&&x.mi!=null)?'<span class="mut">Weekly total only (no state split).</span>':'<span class="mut">No mileage recorded (not the same as zero miles).</span>'}</p>
    ${r.unitLevel?`<h3 id="fa9-secHist">Fuel performance · last 8 weeks</h3><table class="mini"><thead><tr><th>Week of</th><th class="num">Miles</th><th class="num">Gallons</th><th class="num">MPG</th><th>Explanation</th></tr></thead><tbody>${hist.map(h=>`<tr><td>${md(h.w.start)}</td><td class="num">${miF(h.mi)}</td><td class="num">${(h.g==null||(h.mi==null&&!h.g))?DASH:n(h.g,2)}</td><td class="num ${h.mpg!=null&&(h.mpg<RULES.mpgMin||h.mpg>RULES.mpgMax)?'red strong':''}">${h.mpg==null?NA:n(h.mpg,2)}</td><td class="mut">${h.e?esc(h.e.reasons.map(x=>REASONS[x]).join('; ')||'Note'):''}</td></tr>`).join('')}</tbody></table>`:''}`;
}
function purchaseBody(x,d){
  const v=VEHICLES.find(v=>v.id===x.vehicleId), fl=d.tf[x.id]||[], ver=VERIFIED[x.id], cs=CORRECTIONS[x.id]||[], df=diffC(x), e=expectedC(x), ro=PERM.write?'':'disabled';
  return `<div class="kv"><span>Provider · transaction</span><b>${esc(x.provider)} · ${esc(x.txn||'no transaction number on the source')}</b><span>${x.manual?'Entered by hand':'Import file · row'}</span><b>${x.manual?esc(x.by||'')+' · '+String(x.at||'').slice(0,16).replace('T',' '):esc(x.batchName||x.batch)+' · row '+x.line}</b><span>Date · time</span><b>${esc(x.ts.replace('T',' '))} <span class="mut">(${'US Eastern'})</span></b>${x.ptxn?`<span>Relay transaction · status</span><b>${esc(x.ptxn)} · ${esc(x.status||'')}${x.pTotalC!=null?' · transaction total '+usdC(x.pTotalC):''}</b><span>Original time stamp</span><b>${esc(x.tsOrig||'')}${x.etDate&&x.etDate!==x.date?' <span class="amber">· '+md(x.etDate)+' in Eastern time</span>':''}</b><span>Relay Driver ID · PCS driver</span><b>${esc(x.drvId||'—')} · ${(()=>{const p=pcsDriver(x.drvId);return p?esc(p.name)+' <span class="mut">('+(RDRV[x.drvId].how==='auto'?'linked automatically':'linked by hand')+')</span>':'<span class="amber">not linked</span>';})()}</b>`:''}
    <span>Card · unit on statement</span><b>${esc(x.card||'—')} · ${esc(x.unitRaw)}</b><span>Matched truck</span><b>${v?'Unit '+esc(v.unit)+(v.vin?' · VIN '+esc(v.vin):'')+(v.active?'':' · inactive'):'<span class="amber">Not matched – stays in the ledger total</span>'}</b>
    <span>Driver · place</span><b>${esc(x.driver)||'—'} · ${esc([x.vendor,x.state].filter(Boolean).join(', '))||'—'}</b><span>Product</span><b>${x.credit?'Credit / refund ('+esc(x.product)+')':esc(x.product)}${x.productRaw&&x.productRaw!==x.product?' <span class="mut">– “'+esc(x.productRaw)+'” on the source</span>':''}</b></div>
    <div class="four"><div><small>Source gallons</small><b>${x.qtyK?gal(x.qtyK):'—'}</b></div><div><small>Retail Price${x.retailCalc?' · calc.':''}</small><b>${x.retailC==null?NA:usdC(x.retailC)}</b></div><div><small>Discount</small><b>${x.discC==null?NA:usdC(x.discC)}</b></div><div><small>Billed${x.netCalc?' · calculated':''}</small><b class="${x.netCalc?'amber':''}">${usdC(x.netC)}</b></div></div>
    <p class="saved">${x.netCalc?'<b class="amber">The source has no billed amount for this line.</b> The amount shown is calculated from retail − discount'+(x.feeC!=null?' + fees':'')+' and has to be checked against the statement. ':''}Fees ${x.feeC==null?'not on the source':usdC(x.feeC)} · ${e==null?'retail is not on the source, so no expected amount can be calculated':'retail − discount'+(x.feeC==null?'':' + fees')+' = '+usdC(e)+' · '+(df?`<b class="amber">billed differs by ${usdC(df)} – to reconcile with the statement</b>`:'matches the billed amount')}</p>
    ${fl.length?`<h3>Flags</h3><ul class="find">${fl.map(f=>`<li><span class="${ver?'green':'red'}">${ver?'✓':'•'}</span><span>${esc(f.text)}</span></li>`).join('')}</ul>
      ${ver?`<p class="saved">Verified by ${esc(ver.by)} · ${ver.at} – “${esc(ver.evidence)}”</p>`:`<textarea id="fa9-evidence" placeholder="What did you check? (statement page, receipt, call with driver…)" aria-label="Evidence" ${ro}></textarea><div class="row"><button id="fa9-verifyBtn" ${ro}>Mark verified</button><span class="saved">Needs evidence. The amount stays in the totals either way.</span></div>`}`:''}
    ${x.product==='Diesel'&&!x.credit?`<h3>Quantity correction</h3>
      ${cs.map(c=>`<p class="saved">${c.kind==='confirmed'?'<b class="green">Confirmed by source</b>':'<b class="amber">Estimate (not used in figures)</b>'}: ${gal(c.qtyK)} gal – ${esc(c.reason)} · ${esc(c.by)} · ${c.at}</p>`).join('')}
      <div class="row"><span class="mut">Source</span><b>${gal(x.qtyK)}</b><span class="mut">→ corrected</span><input type="number" id="fa9-corrQty" step="0.001" min="0" style="width:92px" aria-label="Corrected gallons" ${ro}>
      <select id="fa9-corrKind" aria-label="Kind" ${ro}><option value="confirmed">Confirmed by source</option><option value="estimate">Estimate</option></select></div>
      <textarea id="fa9-corrReason" placeholder="Reason and where the corrected quantity comes from" aria-label="Correction reason" ${ro}></textarea>
      <div class="row"><button id="fa9-corrBtn" ${ro}>Record correction</button><span class="saved">Adds a separate record. Source line and billed ${usdC(x.netC)} are not changed.</span></div>`:''}
    <h3>Original source line</h3>${x.raw?`<div class="kv raw">${Object.entries(x.raw).filter(e=>String(e[1]).trim()!=='').map(([k,v])=>`<span>${esc(k)}</span><b>${esc(v)}</b>`).join('')}</div>`:
      `<p class="saved" style="font-family:Consolas,monospace;overflow-wrap:anywhere">${esc([x.txn,x.ts,x.card,x.unitRaw,x.product,(x.qtyK/1000).toFixed(1),(x.retailC/100).toFixed(2),(x.discC/100).toFixed(2),(x.feeC/100).toFixed(2),(x.netC/100).toFixed(2),x.vendor,x.state,x.odometer??''].join(','))}</p>`}`;
}
function sheetBody(d){
  const rows=d.rows.filter(r=>r.unitLevel).sort((a,b)=>a.unit.localeCompare(b.unit,undefined,{numeric:true})), un=d.rows.find(r=>r.key==='UNMAPPED'), O='background:#f6b26b;font-weight:700';
  const cond=r=>r.status==='OK'?['c-ok','Normal']:r.status==='Review'?['c-chk','Need to check']:r.status==='Explained'?['c-exp','Explained']:r.status==='Inactive'?['c-in','Inactive']:['c-nd','No data'];
  const line=(r)=>{const [c,t]=cond(r);return `<tr><td class="u">${esc(r.unit)}</td><td class="n">${esc(r.driver.toUpperCase())}</td><td>${r.mi==null?'–':miT(r.mi)}</td><td>${r.costC==null?'–':'$'+n(r.costC/100,2)}</td><td>${r.gK==null?'–':galT(r.gK)}</td><td>${r.cpm==null?'–':'$'+n(r.cpm,2)}</td><td>${r.mpg==null?'–':n(r.mpg,2)}</td><td class="${c}">${t}</td><td style="text-align:left">${esc([r.status==='OK'?'':r.finding,r.note].filter(Boolean).join(' · '))}</td></tr>`;};
  const sm=x=>`<tr><td style="background:#fff;font-weight:700;text-align:left">${esc(x.k)}</td><td>${x.retailC==null?'N/A':'$'+n(x.retailC/100,2)}</td><td>${x.discC==null?'N/A':'$'+n(x.discC/100,2)}</td><td>$${n(x.netC/100,2)}</td><td>${x.gK?'$'+n(x.netC/100/(x.gK/1000),2):'–'}</td><td>${galT(x.gK)}</td><td>${x.discC!=null&&x.gDiscK?'$'+n(x.discC/100/(x.gDiscK/1000),2):'–'}</td><td>${x.retailC?n(x.discOnRetailC/x.retailC*100,2)+'%':'–'}</td></tr>`;
  return `<div class="row sheetactions" style="margin-bottom:8px"><button class="primary" id="fa9-printSheet">Print this sheet</button><span class="saved">Same columns and colours as the weekly spreadsheet. All ${rows.length} trucks and every provider, exact cents – built from the same figures as the Report.</span></div>
  <div class="sheetwrap"><div class="sheetbar">${D(S.p.start).toLocaleDateString('en-US',{month:'2-digit',day:'2-digit',timeZone:'UTC'})} - ${D(S.p.end).toLocaleDateString('en-US',{month:'2-digit',day:'2-digit',timeZone:'UTC'})} ${D(S.p.end).getUTCFullYear()}</div>
  <div style="display:flex;gap:18px;align-items:flex-start;flex-wrap:wrap"><table class="sheet" id="fa9-sheetTable"><thead><tr><th>UNIT</th><th>NAME</th><th>TOTAL MILEAGE</th><th>TOTAL FUEL COST</th><th>QTY</th><th>PM</th><th>MPG</th><th>CONDITION</th><th class="nohead" aria-label="Notes"></th></tr></thead><tbody>${rows.map(line).join('')}
    ${un?`<tr><td class="u">—</td><td class="n">NOT MATCHED TO A TRUCK</td><td>–</td><td>$${n(un.costC/100,2)}</td><td>${galT(un.gK)}</td><td>–</td><td>–</td><td class="c-chk">Need to check</td><td style="text-align:left">${esc(un.finding)}</td></tr>`:''}
    <tr><td colspan="2" style="${O}">DIESEL TOTAL</td><td style="${O}">${miT(d.miles)}</td><td style="${O}">$${n(d.dz.netC/100,2)}</td><td style="${O}">${galT(d.dz.gK)}</td><td colspan="4" style="background:#f6b26b"></td></tr></tbody></table>
  <table class="sheet sum" id="fa9-sheetSum"><thead><tr><th></th><th>Retail Price</th><th>Discount</th><th>Discounted Price</th><th>DPPU</th><th>Quantity</th><th>Discount per gallon</th><th>Discount %</th></tr></thead><tbody>${d.providers.map(sm).join('')}${sm({...d.dz,k:'ALL'})}</tbody></table></div>
  <p style="font:11px Arial;margin:8px 0 0">Discounted Price is the amount billed by the provider. Other products (DEF, shop, credits): $${n(d.otherC/100,2)}. Total recorded spend: $${n(d.spendC/100,2)}.${(d.dz.difC||sumDifC(d))?' Reconciliation difference (recorded cost minus retail less discount): '+usdC(d.dz.difC||sumDifC(d))+' – requires reconciliation, fees unknown.':''}</p></div>`;
}


/* ================================ events ================================ */
function switchTab(t){S.tab=t;S.sort=t==='report'?'priority':t==='purchases'?'ts':'unit';S.dir=1;S.q='';$('search').value='';if(S.child&&S.child.type!=='sheet'){S.child=null;$('child').hidden=true;}render();}
ROOT.addEventListener('click',e=>{
  const b=e.target.closest('button'), id=b&&fid(b);
  if(!e.target.closest('#fa9-printBtn')&&!e.target.closest('#fa9-printMenu')) $('printMenu').hidden=true;
  if(b&&b.dataset.tab){const tb=b.dataset.tab;if(S.dirty){HOST.ask('You have an unsaved explanation. Discard it?').then(ok=>{if(ok){S.dirty=false;switchTab(tb);}});return;}switchTab(tb);return;}
  if(b&&b.dataset.stpick!=null){const x=stPicks()[+b.dataset.stpick];if(x){S.mode=x.k==='m'?'month':'custom';S.p={...x.p};render();drawChild();}return;}
  if(b&&b.dataset.mode){S.mode=b.dataset.mode;if(S.mode==='week')S.p=weekOf(S.p.start);if(S.mode==='month')S.p=monthOf(S.p.start);render();drawChild();return;}
  if(b&&b.dataset.openPurchase){const pid=b.dataset.openPurchase;S.pf={provider:'all',product:'all',unit:'all',flag:'all'};S.child=null;S.dirty=false;switchTab('purchases');openChild({type:'purchase',id:pid});return;}
  if(id==='prev'||id==='next'){const k=id==='prev'?-1:1;if(k>0&&$('next').disabled)return;S.p=S.mode==='month'?monthOf(k<0?plus(S.p.start,-1):plus(S.p.end,1)):{start:plus(S.p.start,k*days(S.p)),end:plus(S.p.end,k*days(S.p))};render();drawChild();return;}
    if(id==='printBtn'){$('printMenu').hidden=!$('printMenu').hidden;menuAt('printMenu','printBtn');return;}
  if(id==='printView'){$('printMenu').hidden=true;printDoc(false);return;}
  if(id==='openSheet'){$('printMenu').hidden=true;printDoc(true);return;}
  if(id==='printSheet'){printDoc(true);return;}
  if(id==='refreshBtn'){reload(true);return;}
  if(id==='addBtn'||id==='importBtn'){openImport(id==='addBtn'?'manual':'file');return;}
  if(id==='helpBtn'){dlgOpen($('guideDialog'));return;}
  if(id==='providerBtn'||id==='reconBtn'){S.drawer=S.drawer==='providers'&&id!=='reconBtn'?null:'providers';render();return;}
  if(id==='cohortBtn'){S.drawer=S.drawer==='cohort'?null:'cohort';render();return;}
  if(id==='reviewBtn'){S.pf={provider:'all',product:'all',unit:'all',flag:'open'};switchTab('purchases');return;}
  if(id==='pfClear'){S.pf={provider:'all',product:'all',unit:'all',flag:'all'};render();return;}
  if(id==='cclose'){openChild(null);return;}
  if(id==='goPurchases'||id==='goMileage'){const key=S.child.key;if(S.dirty){HOST.ask('You have an unsaved explanation. Discard it?').then(ok=>{if(ok){S.dirty=false;b.click();}});return;}S.child=null;$('child').hidden=true;
    if(id==='goPurchases'){S.pf={provider:'all',product:'all',unit:key,flag:'all'};switchTab('purchases');}else{S.mUnit=key;switchTab('mileage');}return;}
  if(id==='saveExpl'){const reasons=[...ROOT.querySelectorAll('[data-reason]:checked')].map(x=>x.dataset.reason),k=explKey(S.child.key,S.p),val={reasons,note:$('note').value.trim(),by:S.demoBy,at:now()};
    saveNote('E',k,val,'explanation').then(()=>{EXPLANATIONS[k]=val;S.dirty=false;render();drawChild();}).catch(e=>HOST.notice('Not saved. '+e.message));return;}
  if(id==='verifyBtn'){const ev=$('evidence').value.trim();if(!ev){$('evidence').focus();$('evidence').placeholder='Evidence is required to mark a purchase verified';return;}const pid=S.child.id,val={evidence:ev,by:S.demoBy,at:now()};saveNote('V',pid,val,'purchase verified').then(()=>{VERIFIED[pid]=val;render();drawChild();}).catch(e=>HOST.notice('Not saved. '+e.message));return;}
  if(id==='corrBtn'){const q=decToInt($('corrQty').value,3),rs=$('corrReason').value.trim();if(!(q.v>=0)||!rs){(!(q.v>=0)?$('corrQty'):$('corrReason')).focus();return;}const pid=S.child.id,list=(CORRECTIONS[pid]||[]).concat({qtyK:q.v,kind:$('corrKind').value,reason:rs,by:S.demoBy,at:now()});
    saveNote('C',pid,list,'quantity correction ('+$('corrKind').value+')').then(()=>{CORRECTIONS[pid]=list;render();drawChild();}).catch(e=>HOST.notice('Not saved. '+e.message));return;}
  const h=e.target.closest('th[data-sort]'); if(h){const k=h.dataset.sort;S.dir=S.sort===k?-S.dir:1;S.sort=k;render();return;}
  const r=e.target.closest('tr[data-row]'); if(r){const k=r.dataset.row,g=e.target.closest('.f9lk[data-go]');if(g){openChild({type:'truck',key:k,focus:g.dataset.go});return;}S.sel=S.sel===k?null:k;ROOT.querySelectorAll('tr[data-row]').forEach(t=>{t.classList.toggle('f9sel',t.dataset.row===S.sel);t.classList.remove('v982-off');});if(!S.sel)r.classList.add('v982-off');return;}
  const pr=e.target.closest('tr[data-purchase]'); if(pr){const k=pr.dataset.purchase;S.selP=S.selP===k?null:k;ROOT.querySelectorAll('tr[data-purchase]').forEach(t=>t.classList.toggle('f9sel',t.dataset.purchase===S.selP));return;}
});
ROOT.addEventListener('change',e=>{const id=fid(e.target);
  if(id==='compare'){S.compare=e.target.value;if(S.sort==='delta'&&S.compare==='off'){S.sort='priority';S.dir=1;}render();}
  if(id==='filter'){S.filter=e.target.value;render();}
  if(id==='pfUnit')S.pf.unit=e.target.value; if(id==='pfProvider')S.pf.provider=e.target.value; if(id==='pfProduct')S.pf.product=e.target.value; if(id==='pfFlag')S.pf.flag=e.target.value;
  if(id.startsWith('pf'))render();
  if(id==='mUnit'){S.mUnit=e.target.value;render();}
  if(['start','end'].includes(id)){const a=$('start').value,b=$('end').value;if(a&&b&&a<=b){S.p={start:a,end:b};render();drawChild();}else HOST.notice('The start date has to be on or before the end date.');}
  if(['cs','ce'].includes(id)){const a=$('cs').value,b=$('ce').value;if(a&&b&&a<=b){S.cmp={start:a,end:b};render();}}
});
ROOT.addEventListener('input',e=>{if(fid(e.target)==='search'){S.q=e.target.value.toLowerCase().trim();render();}if(fid(e.target)==='note'||e.target.dataset.reason){S.dirty=true;$('savedMeta').textContent='Unsaved changes';}});
onKey(e=>{
  if(e.key==='Escape'){if(ROOT.querySelector('dialog[open]'))return;if(!$('printMenu').hidden){$('printMenu').hidden=true;return;}if(S.child)openChild(null);return;}     // closes the active details only
  if(e.key==='Enter'&&e.target.matches('tr[data-row]'))openChild({type:'truck',key:e.target.dataset.row});if(e.key==='Enter'&&e.target.matches('tr[data-purchase]'))openChild({type:'purchase',id:e.target.dataset.purchase});});
// movable child window
(function(){const el=$('child'),hd=$('chead');let o=null;hd.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),w=$('win').getBoundingClientRect();o={x:e.clientX-r.left,y:e.clientY-r.top,w};hd.setPointerCapture(e.pointerId);});
  hd.addEventListener('pointermove',e=>{if(!o)return;el.style.left=Math.max(0,Math.min(o.w.width-80,e.clientX-o.w.left-o.x))+'px';el.style.top=Math.max(28,Math.min(o.w.height-40,e.clientY-o.w.top-o.y))+'px';el.style.right='auto';el.dataset.moved=1;});
  hd.addEventListener('pointerup',()=>o=null);})();

/* ============================ PCS STORAGE (the company's shared fuel data) ============================
   The Fuel window keeps no database of its own. Records live in the same company fuel store the Fuel Purchases
   window has always used, so the existing PCS save, offline queue, version checks and merge rules apply unchanged.
   New lists (one record per id, so two people changing different records never overwrite each other):
     wk<year>  weekly fuel report summaries      led<Monday date>  imported / hand-entered purchase lines, one list per week
     frdrv     Relay driver ID -> PCS driver links
     mil<year> imported / hand-entered state mileage   mdy<Monday date> uploaded miles, one record per truck and day
     fbatches   import files (name, size, fingerprint)
     fnotes    explanations, verifications, quantity corrections        flog  who changed what
   'purchases' and 'mileage' (the records entered in PCS before) are read as they are and never rewritten here.
   Nothing is ever removed from a list: an undo marks records void. */
const PERM={get write(){return !!HOST.canWrite();}};
const YEARED={purchases:'led',mileage:'mil',summaries:'wk'}, FLAT={batches:'fbatches',notes:'fnotes',audit:'flog',rdrivers:'frdrv',marks:'fmarks'};
const MARKS={};   /* 1.0.980: 'A|unit' typo -> real truck, 'X|unit' not ours, 'K|truck|start|end' condition chosen by hand */
const nowIso=()=>new Date().toISOString();
const yearOf=r=>String((r.period&&r.period.end)||r.date||(r.span&&r.span.end)||nowIso()).slice(0,4);
const milMonth=r=>{const m=String((r.span&&r.span.start)||r.date||(r.span&&r.span.end)||nowIso()).slice(0,7);return /^\d{4}-\d\d$/.test(m)?m:yearOf(r);};
/* source details that every record of one import shares are kept on the import (fbatches) only */
const SHARED=[['batchName','name'],['at','at'],['by','by']];
const slim=(rec,BM)=>{const b=rec&&rec.batch&&BM[rec.batch];if(b)SHARED.forEach(([f,g])=>{if(rec[f]!=null&&rec[f]===b[g])delete rec[f];});return rec;};
const full=(rec,BM)=>{const b=rec&&rec.batch&&BM[rec.batch];if(b)SHARED.forEach(([f,g])=>{if(rec[f]==null&&b[g]!=null)rec[f]=b[g];});return rec;};
const SIG=()=>{const r=HOST.rev?HOST.rev():null;return r!=null?r:HOST.raw();};
let LASTRAW=null, LASTVEH='', LASTSIGS=null, LOADS115={full:0,light:0};
const sigsNow=()=>{try{return HOST.sigs?HOST.sigs():null;}catch(e){return null;}};
const LIGHT115=new Set(['fmarks','flog','fnotes','frdrv']);
function lightLoad(ch,now){const o=HOST.lists?HOST.lists(ch):null;if(!o)return false;
  if(ch.includes('fmarks')){const M={};(Array.isArray(o.fmarks)?o.fmarks:[]).forEach(x=>{if(x&&typeof x.id==='string'&&x.v!=null)M[x.id]=x.v;});
    const al=m=>JSON.stringify(Object.keys(m).filter(k=>k[0]==='A'&&k[1]==='|').sort().map(k=>[k,m[k]&&m[k].to]));if(al(M)!==al(MARKS))return false;   /* a truck link changed: everything is read again */
    Object.keys(MARKS).forEach(k=>delete MARKS[k]);Object.assign(MARKS,M);}
  if(ch.includes('flog')){AUDIT.length=0;AUDIT.push(...(Array.isArray(o.flog)?o.flog:[]));}
  if(ch.includes('fnotes')){[EXPLANATIONS,VERIFIED,CORRECTIONS].forEach(q=>Object.keys(q).forEach(k=>delete q[k]));(Array.isArray(o.fnotes)?o.fnotes:[]).forEach(x=>{if(!x||typeof x.id!=='string')return;const t=x.id[0],k=x.id.slice(2);(t==='E'?EXPLANATIONS:t==='V'?VERIFIED:CORRECTIONS)[k]=x.v;});}
  if(ch.includes('frdrv')){Object.keys(RDRV).forEach(k=>delete RDRV[k]);(Array.isArray(o.frdrv)?o.frdrv:[]).forEach(x=>{if(x&&x.id)RDRV[cid(x.id)]={...x,id:cid(x.id)};});}
  LASTRAW=SIG();LASTSIGS=now;LOADS115.light++;return true;}
const hostSig=()=>JSON.stringify(HOST.vehicles())+'|'+HOST.drivers().length;
const Store={mode:'pcs',failNext:false,
  /* ops: [{s:store, put:record}] – written together with one history entry in a single save, or not at all */
  commit(ops,auditEntry){
    if(!PERM.write) return Promise.reject(new Error('You do not have permission to change fuel data.'));
    const entry=auditEntry?{...auditEntry,...(auditEntry.id!=null?{ref:auditEntry.id}:{}),id:'L'+Date.now().toString(36)+Math.random().toString(36).slice(2,8),by:S.demoBy,at:nowIso()}:null;
    try{
      if(Store.failNext){Store.failNext=false;throw new Error('The save did not go through – nothing was written.');}
      const todo=[], names=new Set(), BM={}; BATCHES.forEach(b=>{if(b&&b.id)BM[b.id]=b;});
      ops.forEach(op=>{
        if(!('put' in op)||op.s==='vehicles') return;                       /* nothing is deleted; trucks are never created here */
        const rec=op.s==='notes'?{id:op.put.k,v:op.put.v}:op.put;
        if(rec.batch==='pcs-live') return;                                  /* records entered in PCS are changed only in their own form */
        if(op.s==='batches'&&rec&&rec.id)BM[rec.id]=rec;
        const k=op.s==='miles'?'mdy'+weekOf(rec.date).start:op.s==='purchases'?'led'+weekOf(rec._sd||rec.date||nowIso().slice(0,10)).start:op.s==='mileage'?'mil'+milMonth(rec):YEARED[op.s]?YEARED[op.s]+yearOf(rec):FLAT[op.s]; if(!k) throw new Error('Unknown fuel list: '+op.s);
        const alt=op.s==='mileage'?'mil'+yearOf(rec):null;                  /* older data: one state-mileage list per year */
        names.add(k); if(alt)names.add(alt); todo.push([k,alt,rec]);
      });
      if(entry) names.add('flog');
      const part=!!(HOST.lists&&HOST.writeLists&&HOST.rev&&HOST.rev()!=null);
      const o=part?HOST.lists([...names]):HOST.read(), arr=k=>Array.isArray(o[k])?o[k]:(o[k]=[]), dirty=new Set();
      todo.forEach(([k,alt,rec])=>{
        let key=k, a=null, i=-1;
        if(alt&&Array.isArray(o[alt])){i=o[alt].findIndex(x=>x&&x.id===rec.id);if(i>=0){key=alt;a=o[alt];}}
        if(!a){a=arr(k);i=a.findIndex(x=>x&&x.id===rec.id);}
        const clean=slim(JSON.parse(JSON.stringify(rec)),BM);if(clean._sd===clean.date)delete clean._sd;delete clean.seq0;   /* _sd = the day whose week list holds the record; kept only when it is not the reporting day */
        if(i>=0)a[i]=clean; else a.push(clean);
        dirty.add(key);
      });
      if(entry){arr('flog').push(JSON.parse(JSON.stringify(entry)));dirty.add('flog');}
      if(part)HOST.writeLists(o,[...dirty]); else HOST.write(o);            /* throws when this computer cannot store it */
      LASTRAW=SIG();LASTSIGS=sigsNow();
    }catch(e){return Promise.reject(e);}
    if(entry)AUDIT.push(entry);
    const big=!!(entry&&/^(import|miles import|undo import)$/.test(String(entry.action||'')));
    return (HOST.durable?HOST.durable(big):Promise.resolve('local')).then(how=>{Store.lastSafe=how;
      if(how==='none'&&Date.now()-(Store.warnedAt||0)>60000){Store.warnedAt=Date.now();try{HOST.notice('This change is not stored safely yet. This computer could not store it and the database has not confirmed it. Keep PCS open until the status line at the bottom shows “All changes saved”.');}catch(e){}}
      else if(big&&how==='local'&&(()=>{try{return Object.keys(cloud.refused||{}).some(k=>k.indexOf('/fuel:')>=0);}catch(e){return false;}})()){try{HOST.notice('The data is stored on this computer, but the database refused to save it. It is not sent again by itself. Click the status line at the bottom (“refused by the database”) to see the reason and what to do.');}catch(e){}}
      else if(big&&how==='local'){try{HOST.notice('The data is stored on this computer, but it has not reached the database yet. It uploads automatically. Keep PCS open until the status line at the bottom shows “All changes saved”.');}catch(e){}}
      return entry;},()=>entry);
  }};
function clearMemory(){[VEHICLES,PURCHASES,MILEAGE,SUMMARIES,BATCHES,AUDIT].forEach(a=>a.length=0);[EXPLANATIONS,VERIFIED,CORRECTIONS].forEach(o=>Object.keys(o).forEach(k=>delete o[k]));}
function loadAll(){
  clearMemory(); const o=HOST.read(); LASTRAW=SIG(); LASTSIGS=sigsNow(); LOADS115.full++;
  VEHICLES.push(...HOST.vehicles()); LASTVEH=hostSig(); COVD=null; COVF=null;
  Object.keys(RDRV).forEach(k=>delete RDRV[k]); (Array.isArray(o.frdrv)?o.frdrv:[]).forEach(x=>{if(x&&x.id)RDRV[cid(x.id)]={...x,id:cid(x.id)};});
  const BM0={}; (Array.isArray(o.fbatches)?o.fbatches:[]).forEach(b=>{if(b&&b.id)BM0[b.id]=b;});
  const ys=p=>{const L=Object.keys(o).filter(k=>k.indexOf(p)===0&&/^\d{4}(-\d\d(-\d\d)?)?$/.test(k.slice(p.length))).sort().flatMap(k=>Array.isArray(o[k])?o[k]:[]);
    if(p!=='mil')return L;                                                   /* state mileage: a record filed per month replaces the same record in an older year list */
    const seen=new Map();L.forEach((x,i)=>{seen.set(x&&x.id!=null?x.id:'#'+i,x);});return [...seen.values()];};
  Object.keys(MARKS).forEach(k=>delete MARKS[k]);(Array.isArray(o.fmarks)?o.fmarks:[]).forEach(x=>{if(x&&typeof x.id==='string'&&x.v!=null)MARKS[x.id]=x.v;});
  const LED119=ys('led'),WD119={};LED119.forEach(x=>{if(x&&x.ptxn&&x.raw&&x.raw.work_date&&/^\d{4}-\d\d-\d\d$/.test(x.raw.work_date))WD119[x.ptxn]=x.raw.work_date;});
  const own=x=>{const y=full({...x},BM0),tm=MARKS['T|'+y.id],v=vehicleByUnit(tm&&tm.to?tm.to:y.unitRaw);y.vehicleId=v?v.id:null;if(tm&&tm.to)y.assigned=tm;y._sd=x._sd||x.date;
    if(y.tsOrig){const E=relayEt(y.tsOrig),wdt=DATE119==='work'?(y.wdate||WD119[y.ptxn]||''):'',lm=String(y.tsOrig).match(/^\d{4}-\d\d-\d\d (\d\d:\d\d)/);
      if(wdt){y.date=wdt;y.ts=wdt+(lm?'T'+lm[1]:'');if(E)y.etDate=E.date;}else if(E){y.date=E.date;y.ts=E.date+'T'+E.time;}}if(y.raw&&typeof y.raw==='object')y.raw=scrub(y.raw);if(y.drvId)y.drvId=cid(y.drvId);return y;};   /* truck identity always comes from the PCS truck list as it is now */
  PURCHASES.push(...(Array.isArray(o.purchases)?o.purchases:[]).map(fromLivePurchase),...LED119.map(own).sort((a,b)=>(a.seq||0)-(b.seq||0)));
  MILEAGE.push(...(Array.isArray(o.mileage)?o.mileage:[]).map(fromLiveMileage),...ys('mil').map(own),...ys('mdy').map(own));
  SUMMARIES.push(...ys('wk').map(x=>full({...x},BM0)).sort((a,b)=>a.at<b.at?-1:1));
  BATCHES.push(...(Array.isArray(o.fbatches)?o.fbatches:[]).map(b=>({...b})).sort((a,b)=>a.at<b.at?-1:1));
  AUDIT.push(...(Array.isArray(o.flog)?o.flog:[]));
  (Array.isArray(o.fnotes)?o.fnotes:[]).forEach(x=>{if(!x||typeof x.id!=='string')return;const t=x.id[0],k=x.id.slice(2);(t==='E'?EXPLANATIONS:t==='V'?VERIFIED:CORRECTIONS)[k]=x.v;});
  SEQ=PURCHASES.reduce((m,x)=>Math.max(m,x.seq||0),1000)+1;
}
const latestWeek=()=>{const dates=[...PURCHASES.filter(live).map(x=>x.date),...MILEAGE.filter(live).map(x=>x.date),...SUMMARIES.filter(s=>s.status==='approved').map(s=>s.period.start)].filter(Boolean).sort();return weekOf(dates[dates.length-1]||iso(new Date()));};
/* re-read after someone else's change arrived or a record was edited elsewhere in PCS; the view (period, tab, filters,
   selection, open details, scroll position) is kept. Nothing is redrawn when nothing changed. */
function reload(force){
  const veh=hostSig();
  if(!force&&SIG()===LASTRAW&&veh===LASTVEH) return false;
  if(S.dirty&&!force) return false;                                         /* never redraw under an explanation that is being typed */
  S.demoBy=HOST.user();
  if(!force&&veh===LASTVEH&&LASTSIGS){const now=sigsNow();if(now){const ch=[...new Set([...Object.keys(now),...Object.keys(LASTSIGS)])].filter(k=>now[k]!==LASTSIGS[k]);
    if(!ch.length){LASTRAW=SIG();return false;}
    if(ch.every(k=>LIGHT115.has(k))&&lightLoad(ch,now)){render();drawChild();return true;}}}
  loadAll(); render(); drawChild(); return true;
}
let PREFRAW='';
function savePrefs(){const o={p:S.p,mode:S.mode,compare:S.compare,cmp:S.cmp,hid:S.hid,cw:S.cw,tab:S.tab,pbar:S.pbar!==false,fin:!!S.fin},r=JSON.stringify(o);if(r===PREFRAW)return;PREFRAW=r;HOST.savePrefs(o);}
/* non-dimming pop-ups that belong to the Fuel window */
function dlgOpen(d){if(!d.open)d.show();const f=d.querySelector('input,select,textarea,button.primary');if(f)try{f.focus({preventScroll:true});}catch(e){}}
function printHtml116(sheet,o){const d=__d;
  const body=sheet?'<div class="child"><div class="cbody">'+sheetBody(d).replace(/<div class="row sheetactions"[\s\S]*?<\/div>/,'')+'</div></div>':`<div class="printhead">${esc($('printHead').textContent)}</div>${$('top').innerHTML}<div class="gridwrap" id="fa9-gridwrap">${S.tab==='purchases'&&PV115.rowH?purTable(true):$('gridwrap').innerHTML}</div>`;
  return `<div class="fa9 fa9-print${sheet?' print-sheet':''}" data-orient="${o||'landscape'}"><div class="win">${body}</div></div>`;}
/* 1.1.6: every Fuel print goes through the same preview (openPreview). The PCS print window stays as the fallback. */
function printDoc(sheet){const d=__d;if(!d)return;try{openPreview(sheet?'sheet':'view');}catch(err){HOST.print('Fuel · '+label(S.p)+', '+D(S.p.end).getUTCFullYear(),printHtml116(sheet));}}

let SEQ=1001;
/* per-record saves of user input: nothing else is rewritten */
const saveNote=(type,key,value,what)=>Store.commit([{s:'notes',put:{k:type+'|'+key,v:value}}],{action:what,key,value});

/* ============================ FILE READERS (pure functions; nothing is saved here) ============================
   CSV and .xlsx are read with the browser's own features. PDF text is read with the same pdf.js version the live app
   already loads. Files are read locally in the browser – nothing is uploaded or sent to any outside service. */
function decToInt(raw,scale){            // "$1,234.56" -> {v:123456}; blank/dash -> {v:null}; unreadable -> {v:null,bad:true}
  let s=String(raw??'').trim(); if(s===''||/^[-–—]$/.test(s)) return {v:null};
  let neg=false; if(/^\(.*\)$/.test(s)){neg=true;s=s.slice(1,-1);} s=s.replace(/[$,\s]|usd|gal(lons)?|mi(les)?$/gi,'');
  if(/^[-−]/.test(s)){neg=!neg;s=s.slice(1);} if(/-$/.test(s)){neg=!neg;s=s.slice(0,-1);}
  if(/^\d*\.?\d+e[-+]?\d+$/i.test(s)) s=Number(s).toFixed(scale+2);
  if(!/^\d*\.?\d*$/.test(s)||s===''||s==='.') return {v:null,bad:true};
  let [a,b='']=s.split('.'); const extra=b.slice(scale); b=(b+'0'.repeat(scale)).slice(0,scale);
  let v=Number(a||'0')*10**scale+Number(b||'0'), rounded=false; if(/[1-9]/.test(extra)){rounded=true;if(Number(extra[0])>=5)v+=1;}
  return {v:neg?-v:v,rounded};
}
const numOrNull=raw=>{const r=decToInt(raw,4);return r.v==null?r:{v:r.v/1e4};};
const MONTHS={jan:1,feb:2,mar:3,apr:4,may:5,jun:6,jul:7,aug:8,sep:9,oct:10,nov:11,dec:12};
const p2=x=>String(x).padStart(2,'0');
function tzDate(d){ // absolute instant -> date and time in the reporting time zone
  const f=new Intl.DateTimeFormat('en-CA',{timeZone:REPORT_TZ,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(d).reduce((o,p)=>(o[p.type]=p.value,o),{});
  return {date:`${f.year}-${f.month}-${f.day}`,time:`${f.hour==='24'?'00':f.hour}:${f.minute}`,tz:true};}
function parseDate(raw){                 // -> {date:'YYYY-MM-DD',time:'HH:MM'|''} or null. Plain dates are taken as written (reporting time zone).
  const s=String(raw??'').trim(); if(!s) return null; let m;
  const ok=(y,mo,d,h,mi,ap)=>{y=+y;mo=+mo;d=+d;if(y<100)y+=2000;if(!(mo>=1&&mo<=12&&d>=1&&d<=31&&y>=2000&&y<=2100))return null;const t=new Date(Date.UTC(y,mo-1,d));if(t.getUTCDate()!==d)return null;
    let time='';if(h!=null&&h!==''){h=+h;if(ap){if(/p/i.test(ap)&&h<12)h+=12;if(/a/i.test(ap)&&h===12)h=0;}if(h>23||+mi>59)return null;time=p2(h)+':'+p2(mi);}return{date:`${y}-${p2(mo)}-${p2(d)}`,time};};
  if(m=/^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]\d{2}:?\d{2})?)?$/.exec(s)){
    if(m[6]){const d=new Date(`${m[1]}-${p2(m[2])}-${p2(m[3])}T${p2(m[4])}:${m[5]}:00${m[6]==='Z'?'Z':m[6].replace(/^([+-]\d{2})(\d{2})$/,'$1:$2')}`);return isNaN(d)?null:tzDate(d);}
    return ok(m[1],m[2],m[3],m[4],m[5]);}
  if(m=/^(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{2,4})(?:[ T,]+(\d{1,2}):(\d{2})(?::\d{2})?\s*([AP]\.?M\.?)?)?$/i.exec(s)){let a=+m[1],b=+m[2];if(a>12&&b<=12)[a,b]=[b,a];return ok(m[3],a,b,m[4],m[5],m[6]);}
  if(m=/^(\d{1,2})[ \-]([A-Za-z]{3})[a-z]*[ \-,]+(\d{2,4})(?:[ T,]+(\d{1,2}):(\d{2}))?/.exec(s)){const mo=MONTHS[m[2].toLowerCase()];return mo?ok(m[3],mo,m[1],m[4],m[5]):null;}
  if(m=/^([A-Za-z]{3})[a-z]*\.? (\d{1,2}),? (\d{4})(?:[ T,]+(\d{1,2}):(\d{2})\s*([AP]M)?)?/i.exec(s)){const mo=MONTHS[m[1].toLowerCase()];return mo?ok(m[3],mo,m[2],m[4],m[5],m[6]):null;}
  return null;
}
function parseCSV(text){
  text=text.replace(/^﻿/,''); const head=text.split(/\r?\n/).slice(0,10).join('\n');
  const delim=[',',';','\t','|'].map(d=>[d,head.split(d).length]).sort((a,b)=>b[1]-a[1])[0][0];
  const rows=[];let row=[],cur='',q=false,line=1,start=1;
  for(let i=0;i<text.length;i++){const c=text[i];
    if(q){if(c==='"'){if(text[i+1]==='"'){cur+='"';i++;}else q=false;}else{if(c==='\n')line++;cur+=c;}}
    else if(c==='"'&&cur==='')q=true; else if(c===delim){row.push(cur);cur='';}
    else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cur);cur='';rows.push({n:start,c:row});row=[];line++;start=line;}
    else cur+=c;}
  if(cur!==''||row.length){row.push(cur);rows.push({n:start,c:row});}
  return {sheets:[{name:'CSV',rows:rows.filter(r=>r.c.some(c=>String(c).trim()!==''))}],unterminated:q};
}
async function inflateRaw(u8){return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());}
async function unzip(buf){
  const dv=new DataView(buf),u8=new Uint8Array(buf),td=new TextDecoder();let e=-1;
  for(let i=buf.byteLength-22;i>=Math.max(0,buf.byteLength-66000);i--)if(dv.getUint32(i,true)===0x06054b50){e=i;break;}
  if(e<0)throw new Error('This is not a valid .xlsx file. Old .xls files have to be saved as .xlsx or CSV first.');
  const cnt=dv.getUint16(e+10,true);let o=dv.getUint32(e+16,true);const files={};
  for(let i=0;i<cnt;i++){if(dv.getUint32(o,true)!==0x02014b50)break;const method=dv.getUint16(o+10,true),cs=dv.getUint32(o+20,true),nl=dv.getUint16(o+28,true),el=dv.getUint16(o+30,true),cl=dv.getUint16(o+32,true),lo=dv.getUint32(o+42,true);
    const name=td.decode(u8.subarray(o+46,o+46+nl)),st=lo+30+dv.getUint16(lo+26,true)+dv.getUint16(lo+28,true);files[name]={method,data:u8.subarray(st,st+cs)};o+=46+nl+el+cl;}
  return {names:Object.keys(files),async text(name){const f=files[name];if(!f)return null;return td.decode(f.method===0?f.data:await inflateRaw(f.data));}};
}
async function readXLSX(buf){
  const z=await unzip(buf),P=s=>new DOMParser().parseFromString(s,'application/xml'),wbx=await z.text('xl/workbook.xml');
  if(!wbx)throw new Error('This file is not an Excel .xlsx workbook.');
  const wb=P(wbx),rels=P(await z.text('xl/_rels/workbook.xml.rels')||'<r/>'),pr=wb.getElementsByTagName('workbookPr')[0],d1904=!!pr&&/^(1|true)$/.test(pr.getAttribute('date1904')||'');
  const ss=[];const sst=await z.text('xl/sharedStrings.xml');if(sst)[...P(sst).getElementsByTagName('si')].forEach(si=>ss.push([...si.getElementsByTagName('t')].map(t=>t.textContent).join('')));
  const dateXf=[];const sty=await z.text('xl/styles.xml');
  if(sty){const sd=P(sty),custom={};[...sd.getElementsByTagName('numFmt')].forEach(f=>custom[f.getAttribute('numFmtId')]=f.getAttribute('formatCode')||'');
    const xfs=sd.getElementsByTagName('cellXfs')[0];if(xfs)[...xfs.getElementsByTagName('xf')].forEach(x=>{const id=+x.getAttribute('numFmtId');const code=custom[id];
      dateXf.push((id>=14&&id<=22)||(id>=27&&id<=36)||(id>=45&&id<=47)||(id>=50&&id<=58)||(!!code&&/[dmyhs]/i.test(code.replace(/"[^"]*"|\[[^\]]*\]|\\./g,''))&&!/general/i.test(code)));});}
  const serial=v=>{const ms=Date.UTC(1899,11,30)+Math.round((+v+(d1904?1462:0))*864e5),d=new Date(ms),t=p2(d.getUTCHours())+':'+p2(d.getUTCMinutes());return d.toISOString().slice(0,10)+(t!=='00:00'?' '+t:'');};
  const colIx=ref=>{let n=0;for(const ch of ref.replace(/\d+/g,''))n=n*26+ch.charCodeAt(0)-64;return n-1;};
  const sheets=[];
  for(const sh of [...wb.getElementsByTagName('sheet')]){
    const rid=sh.getAttribute('r:id')||sh.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id');
    const rel=[...rels.getElementsByTagName('Relationship')].find(r=>r.getAttribute('Id')===rid);if(!rel)continue;
    let target=rel.getAttribute('Target');target=target.startsWith('/')?target.slice(1):'xl/'+target;const xml=await z.text(target);if(!xml)continue;
    const rows=[];let rn=0;
    for(const r of [...P(xml).getElementsByTagName('row')]){rn=+r.getAttribute('r')||rn+1;const c=[];let ci=-1;
      for(const cell of [...r.getElementsByTagName('c')]){const ref=cell.getAttribute('r');ci=ref?colIx(ref):ci+1;const t=cell.getAttribute('t'),vn=cell.getElementsByTagName('v')[0],v=vn?vn.textContent:'';let val='';
        if(t==='s')val=ss[+v]??'';else if(t==='inlineStr')val=[...cell.getElementsByTagName('t')].map(x=>x.textContent).join('');else if(t==='str'||t==='e')val=v;else if(t==='b')val=v==='1'?'TRUE':'FALSE';
        else if(v!==''){val=dateXf[+cell.getAttribute('s')||0]&&isFinite(+v)?serial(v):String(Number(v));}
        c[ci]=val;}
      for(let i=0;i<c.length;i++)if(c[i]==null)c[i]='';
      if(c.some(x=>String(x).trim()!==''))rows.push({n:rn,c});}
    sheets.push({name:sh.getAttribute('name'),rows});
  }
  if(!sheets.length)throw new Error('No readable worksheet was found in this workbook.');
  return {sheets};
}
/* PDF – same reader and version the live app loads. A scanned PDF has no text and cannot be read this way. */
const PDFJS={lib:'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js',worker:'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js'};
function loadScript(src){return new Promise((res,rej)=>{if(document.querySelector('script[data-src="'+src+'"]'))return res();const s=document.createElement('script');s.src=src;s.dataset.src=src;
  s.onload=res;s.onerror=()=>{s.remove();rej(new Error('The PDF reader could not be loaded (is this computer online?). Nothing was imported.'));};document.head.appendChild(s);});}
async function pdfLines(buf){
  await loadScript(PDFJS.worker);await loadScript(PDFJS.lib);const lib=window.pdfjsLib;lib.GlobalWorkerOptions.workerSrc=PDFJS.worker;
  const doc=await lib.getDocument({data:new Uint8Array(buf)}).promise,lines=[];
  for(let n=1;n<=doc.numPages;n++){const pg=await doc.getPage(n),tc=await pg.getTextContent(),by={};
    tc.items.forEach(i=>{if(!i.str.trim())return;const y=Math.round(i.transform[5]);(by[y]=by[y]||[]).push({x:Math.round(i.transform[4]),w:Math.round(i.width),s:i.str.trim()});});
    Object.keys(by).map(Number).sort((a,b)=>b-a).forEach(y=>lines.push({page:n,y,items:by[y].sort((a,b)=>a.x-b.x)}));}
  if(!lines.length)throw new Error('This PDF has no readable text (it looks like a scan). Use the Excel/CSV export or Manual Entry.');
  return {lines,pages:doc.numPages};
}
/* The company's weekly fuel report PDF: week title, UNIT/NAME/TOTAL MILAGE/TOTAL FUEL COST/QTY header, one line per truck,
   and the yellow Retail/Discount/Discounted Price/Quantity block. Columns are located from the header positions. */
const WK_TITLE=/^(\d{1,2})\/(\d{1,2})\s*-\s*(\d{1,2})\/(\d{1,2})\s*,?\s*(\d{4})$/;
function weeklyFromPdf(lines){
  const blocks=[],RX=340;let cur=null,cols=null,noteFrom=1e9,pend=null,orphans=0;   /* RX: the yellow summary block starts right of the truck table */
  lines.forEach((ln,idx)=>{const it=ln.items,first=it[0],t=WK_TITLE.exec(first.s);
    if(t&&it.length<=2){const [,sm,sd,em,ed,yy]=t.map(Number),ys=sm>em?yy-1:yy;
      cur={title:first.s,period:{start:`${ys}-${p2(sm)}-${p2(sd)}`,end:`${yy}-${p2(em)}-${p2(ed)}`},rows:[],blocks:[],page:ln.page,yearGuess:sm>em};blocks.push(cur);return;}
    if(it.some(i=>/^UNIT$/i.test(i.s))&&it.some(i=>/^NAME$/i.test(i.s))){const H=it.filter(i=>i.x<RX);cols=H.map((h,j)=>({name:h.s.toUpperCase(),from:j?(H[j-1].x+h.x)/2:0}));
      const mpg=H.find(h=>/^MPG$/i.test(h.s)),cd=cols.find(c=>/CONDITION/.test(c.name));if(!cd&&mpg)cols.push({name:'CONDITION',from:mpg.x+10.5});noteFrom=(cols.find(c=>/CONDITION/.test(c.name))||{from:1e9}).from+36;if(!it.some(i=>i.x>=RX))return;}
    if(!cur){if(cols&&first.x<cols[1].from&&/^\d{2,8}$/.test(first.s))orphans++;return;}
    const right=it.filter(i=>i.x>=RX);
    if(right.some(i=>/^Retail Price$/i.test(i.s))){const lab=lines.slice(Math.max(0,idx-4),idx).filter(l=>l.page===ln.page&&l.y>ln.y&&l.y-ln.y<=9).flatMap(l=>l.items.filter(i=>i.x>=RX&&/^[A-Za-z][A-Za-z ]*$/.test(i.s)))[0];pend={label:lab?lab.s:'',y:ln.y,page:ln.page};}
    else if(pend&&ln.page===pend.page&&pend.y-ln.y<=9&&right.filter(i=>/\d/.test(i.s)).length>=5){const v=right.filter(i=>/\d/.test(i.s)).map(i=>i.s);
      cur.blocks.push({label:pend.label,raw:{'Retail Price':v[0],'Discount':v[1],'Discounted Price':v[2],'DPPU':v[3],'Quantity':v[4],'Discount per gallon':v[5]||'','Discount %':v[6]||''}});pend=null;}
    /* a truck row starts in the UNIT column; a unit cell that is not a plain number (two units, a typo) is still a row and is marked for checking – it is never dropped */
    const L=it.filter(i=>i.x<RX);
    if(cols&&first.x<cols[1].from&&(/^\d{2,8}$/.test(first.s)||L.length>=4&&L.slice(1).some(i=>/^\$?[\d,]+\.\d+$/.test(i.s)))){const raw={};
      it.filter(i=>i.x<RX).forEach(i=>{let c=cols[0];cols.forEach(k=>{if(i.x>=k.from)c=k;});const key=i.x>=noteFrom?'NOTE':c.name;raw[key]=(raw[key]?raw[key]+' ':'')+i.s;});
      cur.rows.push({page:ln.page,line:cur.rows.length+1,raw});}
    else if(cols&&it.length===1&&cur.rows.length&&first.x>=cols[1].from&&first.x<(cols[3]||{from:1e9}).from&&/^[\d,]+\.\d+$/.test(first.s))cur.sheetTotal=first.s;
  });
  const pick=(raw,re)=>{const k=Object.keys(raw).find(k=>re.test(k));return k?raw[k]:'';};
  blocks.forEach(b=>{b.rows=b.rows.map(r=>{const mi=numOrNull(pick(r.raw,/MIL/)),c=decToInt(pick(r.raw,/COST/),2),q=decToInt(pick(r.raw,/^QTY/),3),warn=[];
      if(mi.bad)warn.push('mileage not readable');if(c.bad)warn.push('fuel cost not readable');if(q.bad)warn.push('quantity not readable');
      if(!/^\d{2,8}$/.test(r.raw.UNIT||''))warn.push('unit "'+(r.raw.UNIT||'')+'" is not a plain unit number – check');if(c.rounded)warn.push('fuel cost has more than 2 decimals – stored to the cent, original kept');
      if(c.v==null&&!c.bad)warn.push('fuel cost empty');if(q.v==null&&!q.bad)warn.push('quantity empty');if(mi.v==null&&!mi.bad)warn.push('mileage empty');
      return {unitRaw:r.raw.UNIT,name:r.raw.NAME||'',mi:mi.v,costC:c.v,qtyK:q.v,note:r.raw.NOTE||'',raw:r.raw,line:r.line,page:r.page,warn};});
    b.blocks=b.blocks.map(x=>({source:x.label?x.label.toUpperCase()==='EFS'?'EFS':x.label[0].toUpperCase()+x.label.slice(1).toLowerCase():COMBINED,retailC:decToInt(x.raw['Retail Price'],2).v,discC:decToInt(x.raw['Discount'],2).v,
      billedC:decToInt(x.raw['Discounted Price'],2).v,qtyK:decToInt(x.raw['Quantity'],3).v,feeC:null,raw:x.raw}));
    /* the sheet sometimes repeats the same block off to the side: identical figures are kept once (a labelled copy wins) */
    const sig=x=>[x.retailC,x.discC,x.billedC,x.qtyK].join('|'),uniq=[];b.blocks.forEach(x=>{const i=uniq.findIndex(u=>sig(u)===sig(x));if(i<0)uniq.push(x);else{b.repeated=(b.repeated||0)+1;if(uniq[i].source===COMBINED&&x.source!==COMBINED)uniq[i]=x;}});b.blocks=uniq;

    const seen={};b.rows.forEach(r=>{seen[r.unitRaw]=(seen[r.unitRaw]||0)+1;});b.dupUnits=Object.keys(seen).filter(k=>seen[k]>1);});
  const out=blocks.filter(b=>b.rows.length),sigs={};
  out.forEach(b=>b.blocks.forEach(x=>{const k=[x.source,x.retailC,x.discC,x.billedC,x.qtyK].join('|');if(sigs[k]){b.sameAs=(b.sameAs||[]).concat(x.source+' block has the same figures as week '+sigs[k]);}else sigs[k]=b.title;}));
  out.orphans=orphans;return out;
}
/* Any other PDF with a header row: columns are located from the header positions, then it goes through the same
   column-mapping and review steps as a spreadsheet. Cells that sit on a column edge are marked for checking. */
function tableFromPdf(lines,allSyn){
  const norm=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();let best=-1,score=2;
  lines.forEach((l,i)=>{const sc=l.items.filter(it=>allSyn.has(norm(it.s))).length;if(sc>score){score=sc;best=i;}});
  if(best<0)return null;
  /* header cells may wrap over two or three lines ("Net" above "Amount"): text lines right next to the header line are joined per column */
  const B=lines[best],band=lines.map((l,i)=>({l,i})).filter(({l})=>l.page===B.page&&Math.abs(l.y-B.y)<=16&&l.items.every(it=>!/\d/.test(it.s))),bi=new Set(band.map(x=>x.i)),H=[];
  band.sort((a,b)=>b.l.y-a.l.y).forEach(({l})=>l.items.forEach(it=>{const c=H.find(c=>Math.abs(c.x-it.x)<6||Math.min(c.x+c.w,it.x+it.w)-Math.max(c.x,it.x)>Math.min(c.w,it.w)/2);if(c){c.s+=' '+it.s;c.w=Math.max(c.x+c.w,it.x+it.w)-Math.min(c.x,it.x);c.x=Math.min(c.x,it.x);}else H.push({x:it.x,w:it.w,s:it.s});}));
  H.sort((a,b)=>a.x-b.x);const cols=H.map((h,j)=>({from:j?(H[j-1].x+H[j-1].w+h.x)/2:0})),htxt=B.items.map(h=>h.s).join('|'),last=Math.max(...bi);
  const rows=[{n:0,c:H.map(h=>h.s)}];
  lines.slice(last+1).forEach((l,i)=>{if(l.items.map(x=>x.s).join('|')===htxt)return;const c=H.map(()=>'');let edge=false;
    l.items.forEach(it=>{let k=0;cols.forEach((col,j)=>{if(it.x+it.w/2>=col.from)k=j;});if(cols[k+1]&&Math.abs(it.x+it.w-cols[k+1].from)<2)edge=true;if(c[k])edge=true;c[k]=(c[k]?c[k]+' ':'')+it.s;});
    rows.push({n:i+1,c,page:l.page,edge});});
  return {sheets:[{name:'PDF table',rows}]};
}

/* ============================ IMPORT + MANUAL ENTRY ============================
   read file -> choose columns -> review (counts, totals, errors, duplicates, unmatched units) -> confirm -> one atomic save.
   Nothing is saved before the explicit Confirm. The original file and every original cell value are kept with the batch. */
const FIELDS={
  purchases:[['date','Date',1],['time','Time'],['txn','Transaction ID'],['unit','Unit / truck'],['card','Card'],['driver','Driver'],['product','Product'],['qty','Quantity (gal)',1],['ppg','Price per gallon'],
    ['retail','Retail amount'],['discount','Discount amount'],['fees','Fees'],['billed','Billed / net amount'],['vendor','Vendor / location'],['city','City'],['state','State'],['odometer','Odometer']],
  mileage:[['date','Date'],['unit','Unit / truck',1],['driver','Driver'],['state','State'],['miles','Miles',1]],
  weekly:[['unit','Unit',1],['name','Name'],['miles','Total mileage'],['cost','Total fuel cost'],['qty','QTY (gal)']]};
const SYN={date:['date','transaction date','trans date','tran date','purchase date','posted date','date time','transaction date time','fuel date','trip date'],time:['time','transaction time','trans time','tran time'],
  txn:['transaction id','transaction number','transaction no','trans id','tran id','transaction','invoice','invoice number','reference','reference number','ref','ref number','control number','ticket'],
  unit:['unit','unit number','unit no','truck','truck number','vehicle','vehicle number','vehicle name','vehicle id','tractor','equipment'],card:['card','card number','card no','card num'],driver:['driver','driver name'],
  product:['product','product description','product name','item','item description','fuel type','category','product code','description'],qty:['quantity','qty','gallons','gal','volume','units','fuel quantity'],
  ppg:['price','unit price','ppu','ppg','price per gallon','retail ppu','price per unit'],retail:['retail','retail amount','retail total','retail price','gross','gross amount','amount before discount','total retail'],
  discount:['discount','discount amount','total discount','savings','rebate','discount total'],fees:['fee','fees','transaction fee','service fee','fee amount','total fees'],
  /* "Total", "Total Amount", "Amount", "Cost" are NOT matched automatically: they can mean before or after discount, so the user chooses */
  billed:['billed','billed amount','net','net amount','net total','amount due','discounted amount','discounted price','final amount','invoice amount'],
  vendor:['vendor','location','location name','merchant','merchant name','truck stop','station','site','site name','fuel vendor','chain'],city:['city','location city'],state:['state','st','state prov','state province','jurisdiction','location state'],
  odometer:['odometer','odo','hub','hubometer','odometer reading'],miles:['miles','distance','distance mi','total miles','state miles','mileage','total mileage','total milage','distance miles','miles driven'],
  name:['name','driver','driver name'],cost:['total fuel cost','fuel cost','total cost','cost']};
const ALLSYN=new Set(Object.values(SYN).flat());
const normH=s=>String(s??'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
function findHeader(rows,kind){let best=0,score=1;rows.slice(0,40).forEach((r,i)=>{const sc=r.c.filter(c=>ALLSYN.has(normH(c))).length;if(sc>score){score=sc;best=i;}});return score>1?best:-1;}
function autoMap(header,kind){const map={},used=new Set(),H=header.map(normH);
  FIELDS[kind].forEach(([f])=>{let pick=-1,rank=1e9;H.forEach((h,i)=>{if(used.has(i))return;let r=SYN[f].indexOf(h);if(r<0&&f==='unit'&&kind!=='purchases'&&h==='name')r=50;if(r>=0&&r<rank){rank=r;pick=i;}});map[f]=pick;if(pick>=0)used.add(pick);});return map;}
const classify=label=>{const s=String(label||'').toLowerCase();return /credit|refund|reversal/.test(s)?'Credit':/\bdef\b|exhaust fluid/.test(s)?'DEF':/reefer|\brfr\b/.test(s)?'Reefer':/\bfee\b|fees/.test(s)?'Fee':/diesel|dsl|ulsd|#2|tractor fuel|\bfuel\b/.test(s)?'Diesel':'Other';};
const PRODUCTS=['Diesel','DEF','Reefer','Fee','Credit','Other'];
const IM={};
function resetIM(tab){Object.assign(IM,{tab,step:'pick',kind:tab==='manual'?'m_purchase':'purchases',source:'',file:null,parsed:null,sheet:0,head:0,map:{},prodMap:{},defProduct:'',scope:'all',range:null,limit:false,confirmDates:false,addTrucks:false,res:null,weeks:null,sel:{},err:'',busy:false,done:null,relay:null,rd:null});}
async function sha256(buf){try{const h=await crypto.subtle.digest('SHA-256',buf);return [...new Uint8Array(h)].map(b=>b.toString(16).padStart(2,'0')).join('');}catch(e){return '';}}

async function readChosenFile(file){
  IM.err='';IM.busy=true;drawImport();
  try{const buf=await file.arrayBuffer(),name=file.name.toLowerCase();IM.file=file;IM.hash=await sha256(buf);IM.weeks=null;IM.parsed=null;IM.relay=null;IM.rd=null;
    if(name.endsWith('.pdf')){const {lines,pages}=await pdfLines(buf);IM.pdfPages=pages;const wk=weeklyFromPdf(lines);
      if(wk.length&&WEEKLY_ON){IM.weeks=wk;IM.kind='weekly';IM.sel={};IM.step='weeks';}
      else{const t=tableFromPdf(lines,ALLSYN);if(!t)throw new Error('No table with a recognisable header row was found in this PDF. This statement layout is not supported yet – use the Excel/CSV export or Manual Entry, and send a sample so the layout can be added.');IM.parsed=t;IM.fromPdf=true;}}
    else if(name.endsWith('.xlsx')||name.endsWith('.xlsm')){IM.parsed=await readXLSX(buf);if(milesKind(IM.parsed,file.name)){IM.busy=false;try{$('importDialog').close();}catch(e){}autoImport([file]);return;}}
    else if(name.endsWith('.xls'))throw new Error('Old .xls files cannot be read. Open it in Excel and save as .xlsx or CSV.');
    else{const p=parseCSV(new TextDecoder().decode(buf));if(p.unterminated)throw new Error('The CSV has an unclosed quotation mark, so rows cannot be separated safely. Nothing was imported.');IM.parsed=p;const rk=relayKind(p);if(rk){relayRead(p,rk);IM.busy=false;drawImport();return;}}
    if(IM.parsed){if(!IM.parsed.sheets[0].rows.length)throw new Error('The file has no rows.');IM.sheet=0;setSheet();v992auto();IM.step='map';}
  }catch(e){IM.err=e.message||String(e);IM.step='pick';}
  IM.busy=false;drawImport();
}
function setSheet(){const rows=IM.parsed.sheets[IM.sheet].rows;IM.head=Math.max(0,findHeader(rows,IM.kind));IM.header=rows[IM.head].c.map(c=>String(c));IM.map=autoMap(IM.header,IM.kind);IM.prodMap={};IM.res=null;}

/* 1.0.992 - the unit number inside a vehicle name ("Ryder Unit#207327", "Unit 285865 (Ryder)", "SUBUNIT# 273006"):
   used when the text as written is not a PCS truck and it holds exactly one number. Purchases keep the text as written
   unless the number is a PCS truck. */
function v992unit(u0,kind){const raw=String(u0??'').trim();try{if(!raw||vehicleByUnit(raw))return raw;const g=[...new Set(raw.match(/\d{3,7}/g)||[])];if(g.length!==1)return raw;
  if(!/[A-Za-z#|()]/.test(raw.replace(g[0],'')))return raw;const sub=/sub/i.test(raw),c=sub?g[0]+' Sub':g[0];
  if(vehicleByUnit(c))return c;if(sub&&vehicleByUnit(g[0]+' SUB'))return g[0]+' SUB';return kind==='mileage'?c:raw;}catch(e){return raw;}}
/* a mileage file without a date column may say which calendar month each row covers */
const v992mcol=()=>{try{return IM.kind==='mileage'&&!(IM.map.date>=0)?IM.header.findIndex((h,i)=>/^(month|period|month year|report month)$/.test(normH(h))&&!Object.values(IM.map).includes(i)):-1;}catch(e){return -1;}};
function v992span(x){const s=String(x??'').trim();let y=0,mo=0,m;
  if((m=/^([A-Za-z]{3,9})\.?[\s\-\/,]+(\d{4})$/.exec(s))){mo=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'].indexOf(m[1].slice(0,3).toLowerCase())+1;y=+m[2];}
  else if((m=/^(\d{4})[-\/](\d{1,2})(?:[-\/]0?1)?$/.exec(s))){y=+m[1];mo=+m[2];}
  else if((m=/^(\d{1,2})[-\/](\d{4})$/.exec(s))){mo=+m[1];y=+m[2];}
  if(!(y>=2000&&y<2100&&mo>=1&&mo<=12))return null;const e=new Date(Date.UTC(y,mo,0)).getUTCDate();return {start:y+'-'+p2(mo)+'-01',end:y+'-'+p2(mo)+'-'+p2(e)};}
/* a file that holds unit + state + miles and no fuel quantities is a mileage file; in a workbook the sheet with a Month column is preferred */
function v992auto(){try{if(IM.kind!=='purchases'||!IM.parsed)return;let best=-1,bs=0;
  IM.parsed.sheets.forEach((s,i)=>{const hi=findHeader(s.rows,'mileage');if(hi<0)return;const H=s.rows[hi].c.map(normH),has=f=>H.some(h=>SYN[f].includes(h));
    if(!has('unit')||!has('miles')||!has('state')||has('qty')||has('ppg')||has('billed')||has('retail'))return;const sc=1+(H.some(h=>/^(month|period|month year|report month)$/.test(h))?2:0);if(sc>bs){bs=sc;best=i;}});
  if(best<0)return;IM.kind='mileage';IM.sheet=best;setSheet();if(!IM.source&&/samsara/i.test((IM.file&&IM.file.name)||''))IM.source='Samsara';}catch(e){}}
/* ---- review: every row gets a state; only rows in state "new" would be saved ---- */
function buildPreview(){
  const rows=IM.parsed.sheets[IM.sheet].rows.slice(IM.head+1),M=IM.map,get=(r,f)=>M[f]>=0?String(r.c[M[f]]??'').trim():'',out=[],occ={},kind=IM.kind,src=IM.source;
  const existing=new Map((kind==='mileage'?MILEAGE:PURCHASES).map(x=>[x.id,x])),dupKeys=new Map();
  if(kind==='purchases')PURCHASES.filter(live).forEach(x=>dupKeys.set([x.vehicleId||x.unitRaw,x.ts,x.product,x.qtyK,x.netC].join('|'),x.id));
  rows.forEach(r=>{const o={n:r.n,raw:Object.fromEntries(IM.header.map((h,i)=>[h||('Column '+(i+1)),String(r.c[i]??'')])),errs:[],warns:[],bad:{},state:'new'};out.push(o);
    const text=r.c.join(' ');if(r.edge)o.warns.push('PDF cell sits on a column edge – check the values');
    const mark=(f,msg)=>{o.errs.push(msg);o.bad[f]=1;};
    if(kind!=='weekly'){const fc=r.c.map(c=>String(c).trim()).find(Boolean)||'';if(/^(grand\s+)?(sub\s*)?totals?\b/i.test(fc)){o.state='skipped';o.why='total line';return;}}
    if(kind==='weekly'){const unit=get(r,'unit');if(!/^\w[\w-]*$/.test(unit)||/total/i.test(text)&&!/^\d/.test(unit)){o.state='skipped';o.why='not a truck row';return;}
      const mi=numOrNull(get(r,'miles')),c=decToInt(get(r,'cost'),2),q=decToInt(get(r,'qty'),3);if(mi.bad)o.warns.push('mileage not readable'),o.bad.miles=1;if(c.bad)o.warns.push('fuel cost not readable'),o.bad.cost=1;if(q.bad)o.warns.push('quantity not readable'),o.bad.qty=1;
      o.rec={unitRaw:unit,name:get(r,'name'),mi:mi.v,costC:c.v,qtyK:q.v,raw:o.raw,line:r.n,warn:o.warns.slice()};return;}
    const dRaw=get(r,'date'),d=dRaw?parseDate(dRaw):null;
    if(kind==='purchases'||M.date>=0){if(!dRaw){if(/total|subtotal|summary|count/i.test(text)||r.c.filter(c=>String(c).trim()).length<=3){o.state='skipped';o.why='total or blank line';return;}mark('date','date is missing');}else if(!d)mark('date','date "'+dRaw+'" is not readable');}
    const unit=v992unit(get(r,'unit'),kind),card=get(r,'card');
    if(kind==='mileage'){const mi=numOrNull(get(r,'miles'));if(!unit){if(/total|summary/i.test(text)){o.state='skipped';o.why='total line';return;}mark('unit','unit is missing');}
      if(mi.v==null)mark('miles',mi.bad?'miles "'+get(r,'miles')+'" is not a number':'miles are missing');else if(mi.v<0)mark('miles','miles are negative');
      if(o.errs.length){o.state='error';return;}
      const mc=d?-1:v992mcol(),rg=d?null:(mc>=0?v992span(r.c[mc]):IM.range);if(!d&&!rg){mark('date','month "'+String(r.c[mc]??'')+'" is not readable');o.state='error';return;}
      const v=vehicleByUnit(unit),date=d?d.date:rg.start,key=[src,d?date:rg.start+'..'+rg.end,normUnit(unit),get(r,'state').toUpperCase(),mi.v].join('|');occ[key]=(occ[key]||0)+1;
      o.rec={id:'M|'+key+'|'+occ[key],batch:'',line:r.n,date,unitRaw:unit,vehicleId:v?v.id:null,driver:get(r,'driver'),state:get(r,'state').toUpperCase().slice(0,2),miles:mi.v,provider:src,raw:o.raw};if(!d)o.rec.span={...rg};
      if(!v)o.unmatched=1;}
    else{
      if(!unit&&!card){if(IM.relay&&IM.source==='Relay'){o.unas=1;o.warns.push('no truck number on this line – imported as Unassigned');}else mark('unit','no unit or card number');}
      const q=decToInt(get(r,'qty'),3),ppg=numOrNull(get(r,'ppg')),ret=decToInt(get(r,'retail'),2),dis=decToInt(get(r,'discount'),2),fee=decToInt(get(r,'fees'),2),bil=decToInt(get(r,'billed'),2);
      if(q.bad)mark('qty','quantity "'+get(r,'qty')+'" is not a number');if(ret.bad)mark('retail','retail amount is not a number');if(dis.bad)mark('discount','discount is not a number');if(fee.bad)mark('fees','fee is not a number');if(bil.bad)mark('billed','billed amount is not a number');
      const pLabel=M.product>=0?get(r,'product'):'',pClass=M.product>=0?(IM.prodMap[pLabel]||classify(pLabel)):IM.defProduct;
      if(!pClass)mark('product','product is not set');
      let qtyK=q.v,retailC=ret.v,retailCalc=false,discC=dis.v==null?null:Math.abs(dis.v),feeC=fee.v,netC=bil.v,netCalc=false;
      if(retailC==null&&ppg.v!=null&&qtyK!=null){retailC=Math.round(ppg.v*qtyK/10);retailCalc=true;}
      if(netC==null&&!bil.bad){if(retailC!=null){netC=retailC-(discC||0)+(feeC||0);netCalc=true;o.warns.push('no billed amount on this line – calculated from retail − discount'+(feeC!=null?' + fees':''));}else mark('billed','no billed or retail amount');}
      if(qtyK==null&&!q.bad){if(['Diesel','DEF','Reefer'].includes(pClass)&&!(netC<0))mark('qty','quantity is missing');else{qtyK=0;if(netC<0)o.warns.push('credit of money only (no quantity) – no gallons are changed');}}   /* 1.1.9 */
      if(qtyK<0){o.qneg=1;o.warns.push('negative quantity – imported as a refund / reversal that takes the gallons back');}   /* 1.1.9: no longer an error row */
      if((netC<0||qtyK<0)&&discC)discC=-discC;   /* a refund gives the discount back: retail − discount = billed stays true */
      if(q.rounded)o.warns.push('quantity has more than 3 decimals – stored to 0.001 gal, original kept');
      if(o.errs.length){o.state='error';return;}
      const credit=pClass==='Credit'||netC<0||qtyK<0,product=pClass==='Credit'?(classify(pLabel.replace(/credit|refund|reversal/gi,''))==='Other'?'Other':classify(pLabel.replace(/credit|refund|reversal/gi,''))):pClass;
      const v=(unit&&vehicleByUnit(unit))||(card&&VEHICLES.find(x=>x.card&&x.card===card))||null,time=get(r,'time')?((parseDate('2000-01-01 '+get(r,'time'))||{}).time||''):d.time,ts=d.date+(time?'T'+time:''),txn=get(r,'txn');
      const key=txn?[src,txn].join('|'):[src,ts,card||normUnit(unit),product,qtyK,netC].join('|');occ[key]=(occ[key]||0)+1;
      if(txn&&occ[key]>1)o.warns.push('transaction ID '+txn+' appears more than once in this file');
      o.rec={id:'P|'+key+(txn&&occ[key]===1?'':'|'+occ[key]),txn,batch:'',line:r.n,ts,date:d.date,card,unitRaw:unit||card,vehicleId:v?v.id:null,driver:get(r,'driver'),state:get(r,'state').toUpperCase().slice(0,2),product,productRaw:pLabel,credit,
        qtyK,retailC,retailCalc,discC,feeC,netC,netCalc,vendor:[get(r,'vendor'),get(r,'city')].filter(Boolean).join(' – '),odometer:(numOrNull(get(r,'odometer')).v)??null,provider:src,raw:o.raw};
      if(!v)o.unmatched=1;
      const dk=[o.rec.vehicleId||o.rec.unitRaw,ts,product,qtyK,netC].join('|');if(!credit){if(dupKeys.has(dk)&&dupKeys.get(dk)!==o.rec.id){o.dup=1;o.warns.push('possible duplicate of another line (same unit, time, quantity and amount)');}else dupKeys.set(dk,o.rec.id);}
      if(IM.scope==='diesel'&&product!=='Diesel'){o.state='scope';o.why='not diesel (outside chosen scope)';return;}
    }
    const ex=existing.get(o.rec.id);
    if(ex&&!ex.void){
      if(kind!=='mileage'&&IM.relay&&IM.source==='Relay'&&diff119(ex,o.rec)){   /* 1.1.9: the provider changed a purchase that is already imported: the new values are used, the old ones stay in the record's history */
        o.corr=1;{const pv={...ex};delete pv.hist;delete pv._sd;delete pv.etDate;delete pv.assigned;o.rec.hist=[...(Array.isArray(ex.hist)?ex.hist:[]),{...pv,replacedAt:nowIso(),replacedBy:S.demoBy}];}
        o.rec._sd=ex._sd||ex.date;if(ex.seq!=null)o.rec.seq0=ex.seq;if(ex.raw&&ex.raw.work_date&&!(o.rec.raw&&o.rec.raw.work_date))o.rec.wdate=o.rec.wdate||ex.raw.work_date;
        o.warns.push('corrected by Relay – was '+galT(ex.qtyK||0)+' gal, '+usdC(ex.netC||0)+'; the earlier values are kept in the history of this line');}
      else{o.state='existing';o.why='already imported';return;}}
    if(IM.limit&&d&&IM.range&&(d.date<IM.range.start||d.date>IM.range.end)){o.state='outside';o.why='outside the confirmed dates';}
  });
  const ok=out.filter(o=>o.state==='new'),cnt=s=>out.filter(o=>o.state===s).length,dates=out.filter(o=>o.rec&&o.rec.date&&!o.rec.span&&o.state!=='error').map(o=>o.rec.date).sort();
  const sp992=kind==='mileage'&&v992mcol()>=0?out.filter(o=>o.rec&&o.rec.span&&o.state!=='error').map(o=>o.rec.span):[];if(sp992.length)IM.range={start:sp992.map(x=>x.start).sort()[0],end:sp992.map(x=>x.end).sort().pop()};
  const res={rows:out,ok,kind,detected:dates.length?{start:dates[0],end:dates[dates.length-1]}:(sp992.length?{...IM.range}:null),
    counts:{read:out.length,new:ok.length,existing:cnt('existing'),errors:cnt('error'),skipped:cnt('skipped'),scope:cnt('scope'),outside:cnt('outside'),dup:ok.filter(o=>o.dup).length,corrected:ok.filter(o=>o.corr).length,unassigned:ok.filter(o=>o.unas).length,credits:ok.filter(o=>o.rec&&o.rec.credit).length,unmatched:ok.filter(o=>o.unmatched&&!o.unas).length,warn:ok.filter(o=>o.warns.length).length},
    newUnits:[...new Map(ok.filter(o=>o.unmatched||kind==='weekly'&&!vehicleByUnit(o.rec.unitRaw)).map(o=>[normUnit(o.rec.unitRaw),{unit:o.rec.unitRaw,driver:o.rec.driver||o.rec.name||''}])).values()].filter(u=>u.unit&&normUnit(u.unit))};
  if(kind==='purchases'){const dz=ok.filter(o=>o.rec.product==='Diesel');res.totals={billedC:sum(ok,o=>o.rec.netC),dieselC:sum(dz,o=>o.rec.netC),dieselK:sum(dz,o=>o.rec.qtyK),retailC:nsum(dz.map(o=>o.rec),r=>r.retailC),discC:nsum(dz.map(o=>o.rec),r=>r.discC),
      byProduct:PRODUCTS.map(p=>[p,ok.filter(o=>(o.rec.credit?'Credit':o.rec.product)===p)]).filter(x=>x[1].length).map(([p,a])=>({p,n:a.length,netC:sum(a,o=>o.rec.netC),qtyK:sum(a,o=>o.rec.qtyK)})),calc:ok.filter(o=>o.rec.netCalc).length};}
  else if(kind==='mileage')res.totals={miles:sum(ok,o=>o.rec.miles),units:new Set(ok.map(o=>normUnit(o.rec.unitRaw))).size};
  else res.totals={miles:sum(ok,o=>o.rec.mi),costC:sum(ok,o=>o.rec.costC),qtyK:sum(ok,o=>o.rec.qtyK)};
  return res;
}
const diff119=(a,b)=>(a.qtyK||0)!==(b.qtyK||0)||(a.netC||0)!==(b.netC||0)||(a.retailC??null)!==(b.retailC??null)||Math.abs(a.discC||0)!==Math.abs(b.discC||0)||normUnit(a.unitRaw)!==normUnit(b.unitRaw)||(!!a.date&&!!b.date&&a.date!==b.date);
const testTruckOps=()=>[];   /* the Fuel window never creates trucks: the PCS truck list is the only truck list */
const weeklyId=(src,p,rows,blocks)=>{let h=7;const s=JSON.stringify([rows.map(r=>[r.unitRaw,r.mi,r.costC,r.qtyK]),blocks.map(b=>[b.source,b.retailC,b.discC,b.billedC,b.qtyK])]);for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return ['W',src,p.start,p.end,h.toString(36)].join('|');};
function supersedeOps(kind,source,period,exceptId){return SUMMARIES.filter(s=>s.status==='approved'&&s.kind===kind&&s.id!==exceptId&&overlaps(s.period,period)&&(kind==='weekly'||s.source===source)).map(s=>({...s,status:'superseded',supersededAt:nowIso()}));}
async function commitImport(){
  const stamp=nowIso(),batch={id:'B'+Date.now().toString(36)+Math.floor(Math.random()*1e4),name:IM.file?IM.file.name:'',size:IM.file?IM.file.size:0,sha256:IM.hash||'',blob:null,source:IM.source,kind:IM.kind,mapping:IM.weeks?null:Object.fromEntries(Object.entries(IM.map).filter(e=>e[1]>=0).map(([f,i])=>[f,IM.header[i]])),
    range:IM.range,by:S.demoBy,at:stamp}, ops=[], mem={v:[],p:[],m:[],s:[],sup:[]};
  if(IM.weeks){const picked=IM.weeks.filter((b,i)=>IM.sel[i]&&b.state!=='existing');
    picked.forEach(b=>{const rec={id:b.id,kind:'weekly',source:IM.source,period:b.period,status:'approved',rows:b.rows,blocks:b.blocks,sheetTotal:b.sheetTotal||'',batch:batch.id,by:S.demoBy,at:stamp};mem.s.push(rec);mem.sup.push(...supersedeOps('weekly',IM.source,b.period,b.id));});
    if(IM.addTrucks)mem.v=testTruckOps([...new Map(picked.flatMap(b=>b.rows).map(r=>[normUnit(r.unitRaw),{unit:r.unitRaw,driver:r.name}])).values()]);
    batch.counts={weeks:picked.length,rows:sum(picked,b=>b.rows.length)};batch.range={start:picked.map(b=>b.period.start).sort()[0],end:picked.map(b=>b.period.end).sort().pop()};}
  else{const R=IM.res;batch.review=R.rows.filter(o=>o.state==='error').slice(0,200).map(o=>({line:o.n,why:o.errs.join('; ')}));batch.counts=R.counts;batch.totals=R.totals&&{...R.totals,byProduct:undefined};
    if(IM.addTrucks)mem.v=testTruckOps(R.newUnits);
    const vOf=u=>vehicleByUnit(u)||mem.v.find(v=>normUnit(v.unit)===normUnit(u))||null;
    if(IM.kind==='weekly'){const rows=R.ok.map(o=>o.rec),rec={id:weeklyId(IM.source,IM.range,rows,[]),kind:'weekly',source:IM.source,period:{...IM.range},status:'approved',rows,blocks:[],batch:batch.id,by:S.demoBy,at:stamp};
      if(SUMMARIES.some(s=>s.id===rec.id&&s.status==='approved'))throw new Error('This weekly summary is already imported for the same period with the same values.');mem.s.push(rec);mem.sup.push(...supersedeOps('weekly',IM.source,rec.period,rec.id));}
    else R.ok.forEach(o=>{const rec={...o.rec,batch:batch.id,batchName:batch.name,by:S.demoBy,at:stamp};if(!rec.vehicleId){const v=vOf(rec.unitRaw);if(v)rec.vehicleId=v.id;}if(IM.kind==='purchases'){rec.seq=rec.seq0!=null?rec.seq0:SEQ+mem.p.length;delete rec.seq0;mem.p.push(rec);}else mem.m.push(rec);});}
  // unmatched lines already in the ledger are matched when their unit joins the TEST truck list (identity only – no amount changes)
  const rematch=mem.v.length?[...PURCHASES,...MILEAGE].filter(x=>!x.vehicleId&&mem.v.some(v=>normUnit(v.unit)===normUnit(x.unitRaw))).map(x=>({rec:x,vid:mem.v.find(v=>normUnit(v.unit)===normUnit(x.unitRaw)).id})):[];
  mem.v.forEach(v=>ops.push({s:'vehicles',put:v}));mem.p.forEach(r=>ops.push({s:'purchases',put:r}));mem.m.forEach(r=>ops.push({s:'mileage',put:r}));mem.s.forEach(r=>ops.push({s:'summaries',put:r}));mem.sup.forEach(r=>ops.push({s:'summaries',put:r}));
  rematch.forEach(x=>ops.push({s:PURCHASES.includes(x.rec)?'purchases':'mileage',put:{...x.rec,vehicleId:x.vid}}));const rl=IM.relay&&IM.kind==='purchases'?relayAutoLinks(mem.p):[];rl.forEach(o=>ops.push(o));if(IM.relay)batch.relay={transactions:IM.relay.settled,lines:IM.relay.lines,notSettled:IM.relay.notSettled,billedC:IM.relay.billedC,etShift:IM.relay.etShift,etWeekShift:IM.relay.etWeekShift};ops.push({s:'batches',put:batch});
  const vo113=vinOps([...mem.p,...mem.m].map(r=>r.vehicleId).filter(Boolean),stamp);vo113.forEach(o=>ops.push(o));
  await v113c(vo113,ops,{action:'import',batch:batch.id,file:batch.name,source:IM.source,kind:IM.kind,counts:batch.counts,testTrucksAdded:mem.v.length});
  // memory is touched only after the save succeeded
  rl.forEach(o=>{RDRV[o.put.id]=o.put;});
  VEHICLES.push(...mem.v);rematch.forEach(x=>x.rec.vehicleId=x.vid);
  mem.p.forEach(r=>{const i=PURCHASES.findIndex(x=>x.id===r.id);if(i>=0)PURCHASES.splice(i,1);PURCHASES.push(r);});SEQ+=mem.p.length;
  mem.m.forEach(r=>{const i=MILEAGE.findIndex(x=>x.id===r.id);if(i>=0)MILEAGE.splice(i,1);MILEAGE.push(r);});
  mem.sup.forEach(r=>{const s=SUMMARIES.find(s=>s.id===r.id);if(s)Object.assign(s,r);});mem.s.forEach(r=>{const i=SUMMARIES.findIndex(s=>s.id===r.id);if(i>=0)SUMMARIES.splice(i,1);SUMMARIES.push(r);});BATCHES.push(batch);
  const first=batch.range&&batch.range.start||(IM.res&&IM.res.detected&&IM.res.detected.start);if(first&&!(IM.kind==='mileage'&&mem.m.some(r=>!r.day))){S.mode='week';S.p=weekOf(first);}
  return batch;
}
/* undo = mark the batch's records void (kept, auditable); nothing is physically deleted */
async function undoBatch(id,reason){const b=BATCHES.find(b=>b.id===id),v={by:S.demoBy,at:nowIso(),reason};
  const sib=b&&b.sha256?BATCHES.filter(x=>x.id!==id&&!x.undone&&x.sha256===b.sha256&&x.kind===b.kind):[],ids=new Set([id,...sib.map(x=>x.id)]);
  const P=PURCHASES.filter(x=>ids.has(x.batch)&&!x.void),backP=x=>{const h=x.hist&&x.hist[x.hist.length-1],hb=h&&BATCHES.find(b=>b.id===h.batch);if(!h||!h.replacedAt||ids.has(h.batch)||(hb&&hb.undone))return {...x,void:v};/* 1.1.10: going back is itself a logged correction – the version being undone joins the history, so the server guard can see that nothing is lost */const pv={...x};delete pv.hist;delete pv._sd;delete pv.etDate;delete pv.assigned;const r={...h,hist:[...x.hist,{...pv,replacedAt:v.at,replacedBy:v.by,undone:true}],_sd:x._sd||x.date};delete r.replacedAt;delete r.replacedBy;delete r.undone;return r;},M=MILEAGE.filter(x=>ids.has(x.batch)&&!x.void),back=x=>{const h=x.hist&&x.hist[x.hist.length-1],hb=h&&BATCHES.find(b=>b.id===h.batch);return x.day&&h&&!(hb&&hb.undone)?{...x,miles:h.miles,batch:h.batch,batchName:h.batchName,by:h.by,at:h.at,hist:x.hist.slice(0,-1)}:{...x,void:v};},MB=M.map(back),PB=P.map(backP),SS=SUMMARIES.filter(s=>ids.has(s.batch)&&s.status==='approved');
  await Store.commit([...PB.map(x=>({s:'purchases',put:x})),...MB.map(x=>({s:x.day?'miles':'mileage',put:x})),...SS.map(s=>({s:'summaries',put:{...s,status:'void',void:v}})),{s:'batches',put:{...b,undone:v}},...sib.map(x=>({s:'batches',put:{...x,undone:{...v,with:id}}}))],{action:'undo import',batch:id,...(sib.length?{also:sib.map(x=>x.id)}:{}),reason,lines:P.length+M.length,summaries:SS.length});
  P.forEach((x,i)=>{Object.keys(x).forEach(k=>delete x[k]);Object.assign(x,PB[i]);});M.forEach((x,i)=>{Object.keys(x).forEach(k=>delete x[k]);Object.assign(x,MB[i]);});COVD=null;SS.forEach(s=>{s.status='void';s.void=v;});b.undone=v;sib.forEach(x=>{x.undone={...v,with:id};});}
async function setSummaryStatus(id,status,reason){const s=SUMMARIES.find(s=>s.id===id),sup=status==='approved'?supersedeOps(s.kind,s.source,s.period,id):[],next={...s,status,statusBy:S.demoBy,statusAt:nowIso(),statusReason:reason||''};
  await Store.commit([{s:'summaries',put:next},...sup.map(r=>({s:'summaries',put:r}))],{action:'summary '+status,id,period:s.period,source:s.source,reason:reason||'',superseded:sup.map(r=>r.id)});
  Object.assign(s,next);sup.forEach(r=>Object.assign(SUMMARIES.find(x=>x.id===r.id),r));}

/* ---------------------------------- wizard UI ---------------------------------- */
const fmtP=p=>p?md(p.start)+' – '+md(p.end)+', '+p.end.slice(0,4):'';
const SOURCES={purchases:['Relay','EFS','Other fuel card'],mileage:['Samsara','Other mileage source'],weekly:[COMBINED,'Relay','EFS']};
function openImport(tab){if(!PERM.write){HOST.notice('View only: you can look at Fuel, but importing and adding records are not available to your account.');return;}resetIM(tab);IM.source=tab==='manual'?'Manual':'';IM.range={...S.p};drawImport();if(!$('importDialog').open)dlgOpen($('importDialog'));}
const optList=(a,cur,blank)=>(blank!=null?`<option value="">${blank}</option>`:'')+a.map(x=>`<option ${x===cur?'selected':''}>${esc(x)}</option>`).join('');
function drawImport(){
  ROOT.querySelectorAll('[data-im]').forEach(b=>{const on=b.dataset.im===IM.tab;b.classList.toggle('chosen',on);b.setAttribute('aria-pressed',on);});
  const C=$('importContent'),P=$('importPreview'),go=$('previewImport'),back=$('imBack');P.innerHTML='';back.hidden=true;go.hidden=false;go.disabled=false;$('importDialog').classList.toggle('wide',['map','preview','weeks','rdrivers'].includes(IM.step)||IM.tab==='history');
  const err=IM.err?`<p class="red" role="alert">${esc(IM.err)}</p>`:'';
  if(IM.tab==='history'){go.hidden=true;C.innerHTML=historyHtml();return;}
  if(IM.tab==='manual'){drawManual(C,P,go,err);return;}
  if(IM.step==='done'){go.hidden=true;C.innerHTML=`<div class="draft-preview"><b class="green">Saved.</b><p>${esc(IM.done)}</p>${IM.rd?'<p>The links can be changed at any time under History. No driver, truck or assignment in PCS was changed.</p>':'<p>The report now shows '+label(S.p)+'. The import is listed under History, where it can be undone.</p>'}</div>`;return;}
  if(IM.step==='pick'){const pdf=IM.tab==='pdf';
    C.innerHTML=`<div class="fields"><label>What is in the file?<select id="fa9-imKind">${[['purchases','Fuel purchases (one line per fill-up)'],['mileage','Mileage'],['weekly','Weekly report (one line per truck)']].filter(x=>WEEKLY_ON||x[0]!=='weekly'||IM.kind==='weekly').map(([k,l])=>`<option value="${k}" ${IM.kind===k?'selected':''}>${l}</option>`).join('')}</select></label>
      <label>Source<select id="fa9-imSource">${optList(SOURCES[IM.kind],IM.source,'— choose —')}</select></label></div>
      <div class="drop"><strong>Choose ${pdf?'a PDF statement or weekly report':'an Excel (.xlsx) or CSV export'}</strong><br><input id="fa9-imFile" type="file" multiple accept="${pdf?'.pdf':'.xlsx,.xlsm,.csv,.txt,.tsv'}"></div>
      <p class="inline-muted" style="margin-top:10px">The file is read on this computer only. Nothing is saved until you review the result and press Confirm. Relay exports (transactions and the driver list) are recognised automatically.${pdf?' A PDF is read as text; unclear cells are marked for you to check.':''}</p>${IM.busy?'<p>Reading the file…</p>':''}${err}`;
    go.textContent='Read file';return;}
  if(IM.step==='weeks'){back.hidden=false;const any=IM.weeks.some((b,i)=>IM.sel[i]);
    IM.weeks.forEach(b=>{b.id=weeklyId(IM.source||COMBINED,b.period,b.rows,b.blocks);const same=SUMMARIES.find(s=>s.id===b.id&&s.status==='approved'),other=SUMMARIES.find(s=>s.kind==='weekly'&&s.status==='approved'&&s.id!==b.id&&overlaps(s.period,b.period));b.state=same?'existing':other?'replaces':'new';});
    const newUnits=[...new Set(IM.weeks.filter((b,i)=>IM.sel[i]).flatMap(b=>b.rows.map(r=>normUnit(r.unitRaw))))].filter(u=>!vehicleByUnit(u));
    C.innerHTML=`<p><b>${esc(IM.file.name)}</b> · weekly fuel report · ${IM.weeks.length} week${IM.weeks.length>1?'s':''} found on ${IM.pdfPages} pages. Tick the weeks to import.</p>${IM.weeks.orphans?`<p class="amber" role="alert">${IM.weeks.orphans} truck row(s) at the start of the file come before the first week title, so their week is unknown. They are <b>not</b> imported – nothing is guessed.</p>`:''}
      <div class="fields"><label>Source<select id="fa9-imSource">${optList(SOURCES.weekly,IM.source||COMBINED)}</select></label><label>&nbsp;<button id="fa9-imAllWeeks" type="button">${any?'Untick all':'Tick all new weeks'}</button></label></div>
      <div class="scrollbox"><table class="mini"><thead><tr><th></th><th>Week</th><th class="num">Trucks</th><th class="num">Miles</th><th class="num">Fuel cost</th><th class="num">QTY</th><th>Yellow summary on the sheet</th><th>To check</th><th>Status</th></tr></thead><tbody>${IM.weeks.map((b,i)=>{
        const w=b.rows.filter(r=>r.warn.some(x=>/not readable/.test(x))).length,odd=b.rows.filter(r=>r.warn.some(x=>/plain unit|decimals/.test(x))),cost=sum(b.rows,r=>r.costC),tot=b.sheetTotal?decToInt(b.sheetTotal,2).v:null,mi=sum(b.rows,r=>r.mi);
        return `<tr><td><input type="checkbox" data-week="${i}" ${IM.sel[i]?'checked':''} ${b.state==='existing'?'disabled':''} aria-label="Import ${fmtP(b.period)}"></td><td><b>${fmtP(b.period)}</b>${b.yearGuess?' <span class="amber">check year</span>':''}</td><td class="num">${b.rows.length}</td><td class="num">${n(mi,2)}</td><td class="num">${usdC(cost)}</td><td class="num">${galT(sum(b.rows,r=>r.qtyK))}</td>
          <td>${b.blocks.map(x=>`${esc(x.source===COMBINED?'All':x.source)}: retail ${usdC(x.retailC)}, discount ${usdC(x.discC)}, billed ${usdC(x.billedC)}, qty ${galT(x.qtyK)}`).join('<br>')||'<span class="mut">none found</span>'}</td>
          <td>${[w?`<span class="amber">${w} unreadable cell row${w>1?'s':''} (#VALUE! etc.)</span>`:'',...odd.map(r=>`<span class="amber">row ${r.line}: ${esc(r.warn.filter(x=>/plain unit|decimals/.test(x)).join('; '))}</span>`),b.dupUnits.length?`<span class="amber">unit listed twice: ${esc(b.dupUnits.join(', '))}</span>`:'',tot!=null&&Math.abs(tot-Math.round(mi*100))>50?`<span class="amber">typed total ${esc(b.sheetTotal)} ≠ rows ${n(mi,2)}</span>`:'',...(b.sameAs||[]).map(t=>`<span class="amber">${esc(t)} – check the sheet</span>`),b.repeated?`<span class="mut">${b.repeated} repeated copy of a block ignored</span>`:''].filter(Boolean).join('<br>')||'<span class="mut">—</span>'}</td>
          <td>${b.state==='existing'?'<span class="mut">Already imported</span>':b.state==='replaces'?'<span class="amber">Replaces the earlier import (kept in History)</span>':'New'}</td></tr>`;}).join('')}</tbody></table></div>
      ${newUnits.length?`<p class="amber">${newUnits.length} unit number${newUnits.length>1?'s are':' is'} not in the truck list. They are kept and shown as not matched; no truck is created from fuel data.</p>`:''}
      <label class="check"><input type="checkbox" id="fa9-imConfirm" ${IM.confirmDates?'checked':''}> I checked the weeks and totals above against the report.</label>
      <p class="inline-muted">A weekly report is saved as a summary (one line per truck). It never creates individual purchases, and it is not added on top of transaction lines for the same week. Unreadable cells are imported as “not available”, never as zero.</p>${err}`;
    go.textContent=`Confirm import of ${IM.weeks.filter((b,i)=>IM.sel[i]).length} week(s)`;go.disabled=!any||!IM.confirmDates;return;}
  if(IM.step==='rdrivers'){back.hidden=false;C.innerHTML=relayDriversHtml(err);go.textContent='Save driver links';return;}
  if(IM.step==='map'){back.hidden=false;const sh=IM.parsed.sheets,rows=sh[IM.sheet].rows,F=FIELDS[IM.kind],sample=i=>i<0?'':rows.slice(IM.head+1,IM.head+4).map(r=>String(r.c[i]??'')).filter(Boolean).join(' · ');
    const prodLabels=IM.kind==='purchases'&&IM.map.product>=0?[...new Set(rows.slice(IM.head+1).map(r=>String(r.c[IM.map.product]??'').trim()).filter(Boolean))].slice(0,30):[];
    const mcol992=v992mcol(),needDate=IM.kind!=='purchases'&&!(IM.map.date>=0)&&mcol992<0;
    C.innerHTML=`<p><b>${esc(IM.file.name)}</b> · ${rows.length-IM.head-1} data rows${IM.fromPdf?' · read from PDF text – please check carefully':''}</p>
      <div class="fields three"><label>What is in the file?<select id="fa9-imKind">${[['purchases','Fuel purchases'],['mileage','Mileage'],['weekly','Weekly report (per truck)']].filter(x=>WEEKLY_ON||x[0]!=='weekly'||IM.kind==='weekly').map(([k,l])=>`<option value="${k}" ${IM.kind===k?'selected':''}>${l}</option>`).join('')}</select></label>
        <label>Source<select id="fa9-imSource">${optList(SOURCES[IM.kind],IM.source,'— choose —')}</select></label>
        ${sh.length>1?`<label>Worksheet<select id="fa9-imSheet">${sh.map((s,i)=>`<option value="${i}" ${i===IM.sheet?'selected':''}>${esc(s.name)} (${s.rows.length} rows)</option>`).join('')}</select></label>`:`<label>Header row<select id="fa9-imHead">${rows.slice(0,15).map((r,i)=>`<option value="${i}" ${i===IM.head?'selected':''}>Row ${r.n}: ${esc(r.c.slice(0,4).join(' | ').slice(0,46))}</option>`).join('')}</select></label>`}</div>
      <h4>Columns</h4><div class="scrollbox"><table class="mini maptable"><thead><tr><th>Field</th><th>Column in the file</th><th>First values</th></tr></thead><tbody>${F.map(([f,l,req])=>`<tr><td>${l}${req?' <span class="red">*</span>':''}</td><td><select data-map="${f}" aria-label="${l}">${`<option value="-1">— not in file —</option>`+IM.header.map((h,i)=>`<option value="${i}" ${IM.map[f]===i?'selected':''}>${esc(h||'Column '+(i+1))}</option>`).join('')}</select></td><td class="mut">${esc(sample(IM.map[f]).slice(0,60))}</td></tr>`).join('')}</tbody></table></div>
      ${IM.kind==='purchases'?`<div class="fields three">${IM.map.product>=0?'':`<label>No product column – every line is<select id="fa9-imDefProduct">${optList(PRODUCTS.slice(0,3).concat('Other'),IM.defProduct,'— choose —')}</select></label>`}
        <label>Product scope<select id="fa9-imScope"><option value="all" ${IM.scope==='all'?'selected':''}>All products (kept separate from diesel)</option><option value="diesel" ${IM.scope==='diesel'?'selected':''}>Diesel lines only</option></select></label></div>`:''}
      ${prodLabels.length?`<h4>Products found</h4><div class="chips">${prodLabels.map(pl=>`<label>${esc(pl)} → <select data-prod="${esc(pl)}">${optList(PRODUCTS,IM.prodMap[pl]||classify(pl))}</select></label>`).join('')}</div>`:''}
      ${needDate?`<div class="fields"><label>Period these figures cover – from<input type="date" id="fa9-imFrom" value="${IM.range.start}"></label><label>to<input type="date" id="fa9-imTo" value="${IM.range.end}"></label></div><p class="inline-muted">The file has no date column, so the period cannot be detected. Enter it; it is not guessed.</p>`:''}${mcol992>=0?`<p class="inline-muted">Each row covers the calendar month in the “${esc(IM.header[mcol992])}” column.</p>`:''}${err}`;
    go.textContent='Review rows';return;}
  if(IM.step==='preview'){back.hidden=false;const R=IM.res,c=R.counts,T=R.totals,bad=R.rows.filter(o=>o.state==='error'),show=[...bad,...R.ok.filter(o=>o.warns.length),...R.ok.filter(o=>!o.warns.length)].slice(0,60),cols=FIELDS[IM.kind].filter(([f])=>IM.map[f]>=0);
    const stat=(l,v,cls='')=>`<div class="${v===0?'z':''}"><small>${l}</small><b class="${cls}">${v}</b></div>`,needConfirm=IM.kind!=='purchases'&&!(IM.map.date>=0)?true:!!R.detected;
    C.innerHTML=`<p><b>${esc(IM.file.name)}</b> · ${esc(IM.source)} · ${({purchases:'fuel purchases',mileage:'mileage',weekly:'weekly report'})[IM.kind]}</p>${IM.relay?relayNote():''}
      <div class="finance-values six v116-st" id="fa9-imStats">${stat('Rows read',c.read)}${stat('Ready to import',c.new,'green')}${stat('Already imported',c.existing)}${stat('Errors (not imported)',c.errors,c.errors?'red':'')}${stat('Possible duplicates',c.dup,c.dup?'amber':'')}${stat('Unmatched units',IM.kind==='weekly'?R.newUnits.length:c.unmatched,(c.unmatched||R.newUnits.length)?'amber':'')}</div>
      <p class="inline-muted">${[c.skipped?c.skipped+' total/blank line(s) skipped':'',c.scope?c.scope+' non-diesel line(s) left out by the chosen scope':'',c.outside?c.outside+' line(s) outside the confirmed dates left out':'',c.corrected?'<b id="fa9-imCorr">'+c.corrected+' line(s) corrected by Relay</b> – the new amounts are used, the old ones stay in the history':'',c.credits?c.credits+' refund / credit line(s)':'',c.unassigned?c.unassigned+' line(s) without a truck number → Unassigned':'',c.warn?c.warn+' line(s) with a note to check':'',T&&T.calc?T.calc+' line(s) have no billed amount on the file – calculated, marked as such':''].filter(Boolean).join(' · ')}</p>
      <div class="finance-values six v116-st v116-tot" id="fa9-imTotals">${IM.kind==='purchases'?stat('Billed total, all products',usdC(T.billedC))+stat('Diesel billed',usdC(T.dieselC))+stat('Diesel gallons',galT(T.dieselK))+stat('Retail',T.retailC==null?'N/A':usdC(T.retailC))+stat('Discount',T.discC==null?'N/A':usdC(T.discC))+stat('Products',T.byProduct.map(x=>x.p+' '+x.n).join(' · ')||'—')
        :IM.kind==='mileage'?stat('Miles',n(T.miles,1))+stat('Units',T.units):stat('Miles',n(T.miles,2))+stat('Fuel cost',usdC(T.costC))+stat('QTY',galT(T.qtyK))}</div>
      <div class="fields three"><label>${R.detected?'Dates found in the file':'Period'}<input readonly value="${esc(R.detected?fmtP(R.detected):fmtP(IM.range))}"></label>
        ${R.detected?`<label>${IM.kind==='purchases'?'This export covers':'Import from'}<input type="date" id="fa9-imFrom" value="${IM.range.start}"></label><label>to<input type="date" id="fa9-imTo" value="${IM.range.end}"></label>`:''}</div>
      ${R.detected&&IM.kind==='purchases'?`<p class="inline-muted" id="fa9-imRange119">Set the dates you chose when you exported the file. Days inside them count as imported even when nothing was bought; days outside them are shown as “not imported”.</p>`:''}
      ${R.detected&&(R.detected.start<IM.range.start||R.detected.end>IM.range.end)?`<label class="check"><input type="checkbox" id="fa9-imLimit" ${IM.limit?'checked':''}> Leave out lines dated outside ${fmtP(IM.range)}</label>`:''}
      ${R.newUnits.length?`<p class="amber">${R.newUnits.length} unit number${R.newUnits.length>1?'s are':' is'} not in the truck list (${esc(R.newUnits.slice(0,8).map(u=>u.unit).join(', '))}${R.newUnits.length>8?'…':''}). They stay unmatched and visible; no truck is created from fuel data.</p>`:''}
      <label class="check"><input type="checkbox" id="fa9-imConfirm" ${IM.confirmDates?'checked':''}> I checked the dates, counts and totals above.</label>
      <h4>Rows ${bad.length?'· errors first':''} <span class="mut">(first ${show.length} of ${bad.length+R.ok.length})</span>${bad.length?'<button id="fa9-imErrCsv" type="button">Download error rows (CSV)</button>':''}</h4>
      <div class="scrollbox tall"><table class="mini"><thead><tr><th>Row</th>${cols.map(([f,l])=>`<th>${l}</th>`).join('')}<th>Result</th></tr></thead><tbody>${show.map(o=>`<tr class="${o.state==='error'?'rowerr':''}"><td>${o.n}</td>${cols.map(([f])=>`<td class="${o.bad[f]?'cellbad':''}">${esc(String(o.raw[IM.header[IM.map[f]]||('Column '+(IM.map[f]+1))]??'').slice(0,28))}</td>`).join('')}<td class="${o.state==='error'?'red':o.warns.length?'amber':'green'}">${esc(o.state==='error'?o.errs.join('; '):o.warns.join('; ')||'OK')}</td></tr>`).join('')}</tbody></table></div>${err}`;
    go.textContent=`Confirm import of ${c.new} ${IM.kind==='weekly'?'truck row(s)':'line(s)'}`+(c.corrected?` (${c.corrected} corrected)`:'');go.disabled=!c.new||!IM.confirmDates;return;}
}
function validateMap(){const M=IM.map,k=IM.kind;if(!IM.source)return 'Choose the source.';
  if(k==='purchases'){if(M.date<0)return 'Choose the Date column.';if(M.qty<0)return 'Choose the Quantity column.';if(M.unit<0&&M.card<0)return 'Choose the Unit or the Card column.';if(M.billed<0&&M.retail<0&&M.ppg<0)return 'Choose at least one amount column (billed, retail or price per gallon).';if(M.product<0&&!IM.defProduct)return 'The file has no product column – choose what every line is.';}
  if(k==='mileage'){if(M.unit<0)return 'Choose the Unit column.';if(M.miles<0)return 'Choose the Miles column.';}
  if(k==='weekly'){if(M.unit<0)return 'Choose the Unit column.';if(M.miles<0&&M.cost<0&&M.qty<0)return 'Choose at least one of mileage, fuel cost or quantity.';}
  if(k!=='purchases'&&M.date<0){if(!(IM.range.start&&IM.range.end&&IM.range.start<=IM.range.end))return 'Enter the period the file covers.';}
  return '';}
function errorCsv(){const R=IM.res,bad=R.rows.filter(o=>o.state==='error'),q=v=>'"'+String(v).replace(/"/g,'""')+'"';
  const text=[['Row',...IM.header,'Problem'].map(q).join(','),...bad.map(o=>[o.n,...IM.header.map((h,i)=>o.raw[h||('Column '+(i+1))]??''),o.errs.join('; ')].map(q).join(','))].join('\r\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/csv'}));a.download='import-errors.csv';document.body.appendChild(a);a.click();a.remove();API.lastErrorCsv=text;}
async function importNext(){
  IM.err='';
  try{
    if(IM.tab==='manual'){await manualNext();return;}
    if(IM.step==='pick'){const f=$('imFile').files[0];if(!f){IM.err='Choose a file first.';drawImport();return;}await readChosenFile(f);return;}
    if(IM.step==='map'){const e=validateMap();if(e){IM.err=e;drawImport();return;}IM.confirmDates=false;IM.limit=false;IM.res=buildPreview();if(IM.res.detected&&(IM.kind==='purchases'||IM.map.date>=0))IM.range={...IM.res.detected};IM.step='preview';drawImport();return;}
    if(IM.step==='rdrivers'){const r=await relayDriverSave();IM.done=r.n+' Relay driver link(s) saved'+(r.open?', '+r.open+' left without a PCS driver':'')+'.';IM.step='done';render();drawImport();return;}
    if(IM.step==='preview'||IM.step==='weeks'){if(!IM.confirmDates)return;if(IM.step==='weeks'&&!IM.source)IM.source=COMBINED;
      const b=await commitImport();IM.done=IM.weeks?`${b.counts.weeks} weekly summar${b.counts.weeks>1?'ies':'y'} (${b.counts.rows} truck rows) from ${b.name}.`:`${b.counts.new} ${IM.kind==='weekly'?'truck rows':'lines'} from ${b.name}. ${b.counts.existing?b.counts.existing+' were already imported and were not added again. ':''}${b.counts.errors?b.counts.errors+' rows with errors were not imported.':''}`;IM.step='done';render();drawImport();}
  }catch(e){IM.err='Nothing was saved. '+(e.message||e);drawImport();}
}
/* ---------------------------------- manual entry ---------------------------------- */
function drawManual(C,P,go,err){
  const k=IM.kind,tabs=[['m_purchase','Purchase'],['m_mileage','Mileage'],['m_summary','Weekly summary']],units=`<datalist id="fa9-imUnits">${VEHICLES.map(v=>`<option value="${esc(v.unit)}">`).join('')}</datalist>`,f=(id,l,type='text',extra='')=>`<label>${l}<input id="fa9-${id}" type="${type}" ${extra}></label>`;
  if(IM.step==='done'){go.hidden=true;C.innerHTML=`<div class="draft-preview"><b class="green">Saved.</b><p>${esc(IM.done)}</p></div><p><button id="fa9-imAgain" type="button">Add another</button></p>`;return;}
  C.innerHTML=`<div class="f9seg" role="tablist" style="margin-bottom:12px">${tabs.map(([v,l])=>`<button data-mkind="${v}" class="${k===v?'primary':''}" aria-pressed="${k===v}">${l}</button>`).join('')}</div>${units}`+
   (k==='m_purchase'?`<div class="fields three">${f('mDate','Date *','date',`value="${S.p.start}"`)}${f('mTime','Time','time')}<label>Provider *<select id="fa9-mProvider">${optList(['Relay','EFS','Cash / other card'],'','— choose —')}</select></label>
      ${f('mUnit','Unit *','text','list="fa9-imUnits" autocomplete="off"')}${f('mDriver','Driver')}<label>Product *<select id="fa9-mProduct">${optList(PRODUCTS.filter(p=>p!=='Credit'),'Diesel')}</select></label>
      ${f('mQty','Quantity (gal)','number','min="0" step="0.001"')}${f('mRetail','Retail amount ($)','number','min="0" step="0.01"')}${f('mDiscount','Discount ($)','number','min="0" step="0.01"')}
      ${f('mFees','Fees ($, blank if unknown)','number','min="0" step="0.01"')}${f('mBilled','Billed amount ($)','number','step="0.01" placeholder="blank = calculate"')}${f('mTxn','Receipt / transaction no.')}
      ${f('mVendor','Vendor / location')}${f('mState','State','text','maxlength="2" style="text-transform:uppercase"')}${f('mOdo','Odometer','number','min="0"')}</div>
      <p class="inline-muted">Adds one purchase line to the ledger, marked as entered by hand. If the billed amount is left blank it is calculated from retail − discount + fees and marked as calculated.</p>`
   :k==='m_mileage'?`<div class="fields three">${f('mDate','Date *','date',`value="${S.p.start}"`)}${f('mUnit','Unit *','text','list="fa9-imUnits" autocomplete="off"')}${f('mState','State','text','maxlength="2" style="text-transform:uppercase"')}${f('mMiles','Miles *','number','min="0" step="0.1"')}${f('mDriver','Driver')}</div>
      <p class="inline-muted">Adds one mileage record, marked as entered by hand.</p>`
   :`<div class="fields three"><label>Source *<select id="fa9-mSource">${optList([COMBINED,'Relay','EFS'],COMBINED)}</select></label>${f('mFrom','Period from *','date',`value="${S.p.start}"`)}${f('mTo','to *','date',`value="${S.p.end}"`)}
      ${f('imRetail','Retail Price ($) *','number','min="0" step="0.01" placeholder="0.00"')}${f('imDiscount','Discount ($) *','number','min="0" step="0.01" placeholder="0.00"')}${f('imBilled','Billed diesel ($) *','number','min="0" step="0.01" placeholder="0.00"')}
      ${f('imQty','Quantity (gal) *','number','min="0" step="0.001" placeholder="0.00"')}${f('imFees','Fees ($, blank if unknown)','number','min="0" step="0.01"')}</div>
      <p class="inline-muted">Summary only. It never creates truck purchases and is never added on top of transaction lines for the same period. It is saved as a draft and counts only after it is approved (History).</p>`)+err;
  if(IM.draft&&IM.draft.kind===k){Object.entries(IM.draft.form).forEach(([id,v])=>{if($(id))$(id).value=v;});P.innerHTML=IM.draft.html;go.textContent=k==='m_summary'?'Save as draft':'Save';$('imBack').hidden=false;}
  else go.textContent='Preview';
}
const readForm=()=>Object.fromEntries([...$('importContent').querySelectorAll('input[id],select[id]')].map(e=>[e.id,e.value]));
function manualDraft(){
  const F=readForm(),k=IM.kind,need=(c,m)=>{if(!c)throw new Error(m);},money=id=>decToInt(F[id],2),row=(a,b,cls='')=>`<tr><td>${a}</td><td class="num ${cls}">${b}</td></tr>`;let rec,html;
  if(k==='m_purchase'){need(F.mDate,'Enter the date.');need(F.mProvider,'Choose the provider.');need(F.mUnit.trim(),'Enter the unit.');const q=decToInt(F.mQty,3),ret=money('mRetail'),dis=money('mDiscount'),fee=money('mFees'),bil=money('mBilled');
    need(!q.bad&&!ret.bad&&!dis.bad&&!fee.bad&&!bil.bad,'One of the amounts is not a number.');if(['Diesel','DEF','Reefer'].includes(F.mProduct))need(q.v>0,'Enter the quantity.');need(bil.v!=null||ret.v!=null,'Enter the billed amount or the retail amount.');need(!(dis.v>ret.v),'The discount is larger than the retail amount.');
    const netCalc=bil.v==null,netC=netCalc?ret.v-(dis.v||0)+(fee.v||0):bil.v,v=vehicleByUnit(F.mUnit),ts=F.mDate+(F.mTime?'T'+F.mTime:'');
    rec={id:'P|Manual|'+Date.now().toString(36),txn:F.mTxn.trim()||'',batch:'manual',batchName:'Manual entry',line:0,ts,date:F.mDate,card:'',unitRaw:F.mUnit.trim(),vehicleId:v?v.id:null,driver:F.mDriver.trim(),state:F.mState.toUpperCase(),product:F.mProduct,productRaw:F.mProduct,credit:netC<0,
      qtyK:q.v||0,retailC:ret.v,discC:dis.v,feeC:fee.v,netC,netCalc,vendor:F.mVendor.trim(),odometer:F.mOdo?+F.mOdo:null,provider:F.mProvider,manual:true,raw:{...F}};
    const e=expectedC(rec);html=`<div class="draft-preview"><b>Draft · not saved yet</b><table class="mini">${row('Unit',esc(rec.unitRaw)+(v?'':' <span class="amber">– not in the truck list, will show as unmatched</span>'))}${row('Billed amount',usdC(netC)+(netCalc?' <span class="amber">calculated</span>':''))}${row('Expected (retail − discount'+(fee.v!=null?' + fees':'')+')',e==null?'N/A':usdC(e))}${row('Billed − expected',e==null?'N/A':usdC(netC-e),e!=null&&netC-e?'amber strong':'')}${row('$ per gallon (billed)',rec.qtyK?usd(netC*10/rec.qtyK):'N/A')}</table></div>`;}
  else if(k==='m_mileage'){need(F.mDate,'Enter the date.');need(F.mUnit.trim(),'Enter the unit.');const mi=numOrNull(F.mMiles);need(mi.v>0,'Enter the miles.');const v=vehicleByUnit(F.mUnit);
    rec={id:'M|Manual|'+Date.now().toString(36),batch:'manual',line:0,date:F.mDate,unitRaw:F.mUnit.trim(),vehicleId:v?v.id:null,driver:F.mDriver.trim(),state:F.mState.toUpperCase(),miles:mi.v,provider:'Manual',manual:true,raw:{...F}};
    html=`<div class="draft-preview"><b>Draft · not saved yet</b><table class="mini">${row('Unit',esc(rec.unitRaw)+(v?'':' <span class="amber">– not in the truck list</span>'))}${row('Date',md(rec.date))}${row('Miles',n(rec.miles,1))}</table></div>`;}
  else{need(F.mFrom&&F.mTo&&F.mFrom<=F.mTo,'Enter the period.');const r=money('imRetail'),d=money('imDiscount'),b=money('imBilled'),q=decToInt(F.imQty,3),fee=money('imFees');
    need([r,d,b,q].every(x=>x.v!=null&&!x.bad&&x.v>=0),'Enter all four required amounts.');need(q.v>0&&d.v<=r.v&&!fee.bad,'Check quantity, discount and fees.');
    const exp=r.v-d.v,expFee=exp+(fee.v||0),diff=b.v-expFee,period={start:F.mFrom,end:F.mTo},led=PURCHASES.filter(x=>live(x)&&within(x,period)&&x.product==='Diesel');
    rec={id:'F|'+Date.now().toString(36),kind:'fleet',source:F.mSource,period,status:'draft',fleet:{retailC:r.v,discC:d.v,billedC:b.v,qtyK:q.v,feeC:fee.v},manual:true,raw:{...F},by:S.demoBy,at:nowIso()};
    html=`<div class="draft-preview"><b>Draft only · ${esc(F.mSource)} · ${fmtP(period)}</b><table class="mini">${row('Retail Price',usdC(r.v))}${row('Discount',usdC(d.v))}${row('Expected discounted price',usdC(exp))}${fee.v!=null?row('Expected billed incl. fees',usdC(expFee)):''}${row('Billed diesel',usdC(b.v))}${row('DPPU (billed)',usd(b.v*10/q.v))}${row('DPPU (expected, before fees)',usd(exp*10/q.v))}${row('Quantity',galT(q.v)+' gal')}${row('Discount per gallon',usd(d.v*10/q.v))}${row('Discount %',r.v?n(d.v/r.v*100,2)+'%':'N/A')}${row(fee.v==null?'Difference before unknown fees':'Billed − expected incl. fees',usdC(diff),diff?'amber strong':'')}</table>
      <p style="margin-top:8px">${diff?'Needs reconciliation against the original statements – this is not a confirmed overcharge. ':''}${led.length?`The ledger already has ${led.length} diesel line(s) for this period (${usdC(sum(led,x=>x.netC))}): this summary will be shown for comparison only and will not be added to the totals.`:'No transaction lines exist for this period: once approved, these figures fill the report for the period.'}</p></div>`;}
  IM.draft={kind:k,form:F,rec,html};
}
async function manualNext(){
  if(IM.step==='done')return;
  if(!IM.draft||IM.draft.kind!==IM.kind||JSON.stringify(IM.draft.form)!==JSON.stringify(readForm())){try{manualDraft();}catch(e){IM.draft=null;IM.err=e.message;}drawImport();return;}
  const rec=IM.draft.rec,k=IM.kind,stamp=nowIso();
  if(k==='m_purchase'){rec.seq=SEQ;rec.by=S.demoBy;rec.at=stamp;await Store.commit([{s:'purchases',put:rec}],{action:'manual purchase',id:rec.id,unit:rec.unitRaw,netC:rec.netC,qtyK:rec.qtyK});SEQ++;PURCHASES.push(rec);S.mode='week';S.p=weekOf(rec.date);IM.done=`Purchase for unit ${rec.unitRaw}, ${usdC(rec.netC)}, added to the ledger for ${md(rec.date)}.`;}
  else if(k==='m_mileage'){rec.by=S.demoBy;rec.at=stamp;await Store.commit([{s:'mileage',put:rec}],{action:'manual mileage',id:rec.id,unit:rec.unitRaw,miles:rec.miles});MILEAGE.push(rec);S.mode='week';S.p=weekOf(rec.date);IM.done=`${n(rec.miles,1)} miles for unit ${rec.unitRaw} on ${md(rec.date)}.`;}
  else{await Store.commit([{s:'summaries',put:rec}],{action:'manual summary draft',id:rec.id,period:rec.period,source:rec.source,fleet:rec.fleet});SUMMARIES.push(rec);IM.done=`Weekly summary draft for ${fmtP(rec.period)} (${rec.source}). It is not in any total yet – approve it under History.`;}
  IM.draft=null;IM.step='done';render();drawImport();
}
function historyHtml(){
  const B=BATCHES.slice().reverse(),SS=SUMMARIES.slice().reverse(),man=PURCHASES.filter(x=>x.manual).length+MILEAGE.filter(x=>x.manual).length;
  return `<h4>Imported files</h4>${B.length?`<div class="scrollbox"><table class="mini"><thead><tr><th>When</th><th>File</th><th>Source</th><th>Type</th><th>Dates</th><th>Saved</th><th>By</th><th></th></tr></thead><tbody>${B.map(b=>`<tr class="${b.undone?'mut':''}"><td>${b.at.slice(0,16).replace('T',' ')}</td><td title="SHA-256 ${b.sha256}">${esc(b.name)}</td><td>${esc(b.source)}</td><td>${b.kind}</td><td>${fmtP(b.range)}</td><td>${b.counts.weeks!=null?b.counts.weeks+' week(s), '+b.counts.rows+' rows':(b.kind==='miles'?b.counts.trucks+' trucks, '+b.counts.new+' truck-days':b.counts.new+' lines')}</td><td>${esc(b.by)}</td>
      <td>${b.undone?'Undone '+b.undone.at.slice(0,10):`<button data-undo="${b.id}" type="button">Undo import</button>`}${b.blob?` <button data-dl="${b.id}" type="button">Original file</button>`:''}</td></tr>`).join('')}</tbody></table></div>`:'<p class="mut">No files imported yet.</p>'}
    <h4>Weekly summaries</h4>${SS.length?`<div class="scrollbox"><table class="mini"><thead><tr><th>Period</th><th>Source</th><th>Type</th><th class="num">Retail</th><th class="num">Discount</th><th class="num">Billed</th><th class="num">QTY</th><th>Status</th><th></th></tr></thead><tbody>${SS.map(s=>{const f=s.kind==='fleet'?s.fleet:(s.blocks||[])[0]||{},rows=s.kind==='weekly';
      return `<tr class="${s.status==='approved'||s.status==='draft'?'':'mut'}"><td>${fmtP(s.period)}</td><td>${esc(s.source)}</td><td>${rows?s.rows.length+' truck rows':'Manual figures'}</td><td class="num">${f.retailC==null?'—':usdC(f.retailC)}</td><td class="num">${f.discC==null?'—':usdC(f.discC)}</td><td class="num">${usdC(rows?sum(s.rows,r=>r.costC):f.billedC)}</td><td class="num">${galT(rows?sum(s.rows,r=>r.qtyK):f.qtyK)}</td><td>${s.status}</td>
        <td>${s.status==='draft'?`<button data-sum-approve="${s.id}" type="button" class="primary">Approve</button> `:''}${s.status==='draft'||s.status==='approved'?`<button data-sum-void="${s.id}" type="button">Void</button>`:''}</td></tr>`;}).join('')}</tbody></table></div>`:'<p class="mut">No weekly summaries yet.</p>'}
    <h4>Relay driver links</h4><p>${(()=>{const L=Object.values(RDRV),k=L.filter(r=>r.pcs).length;return L.length?k+' of '+L.length+' Relay driver(s) linked to a PCS driver · '+(L.length-k)+' not linked':'No Relay driver list imported yet. Import the Relay drivers report once (Import → Excel / CSV).';})()} ${Object.keys(RDRV).length?'<button id="fa9-rdrvOpen" type="button">Review links</button>':''}</p>
    <p class="inline-muted">${man} manual line(s) in the ledger · ${AUDIT.length} audit log entr${AUDIT.length===1?'y':'ies'} · Undo and Void keep the records and the reason; nothing is deleted.</p>`;
}

/* ---------------------------------- wizard events ---------------------------------- */
(function(){const dlg=$('importDialog');
  dlg.addEventListener('click',async e=>{const t=e.target,b=t.closest('button');
    if(b&&b.dataset.im){resetIM(b.dataset.im);IM.source=IM.tab==='manual'?'Manual':'';IM.range={...S.p};drawImport();return;}
    if(!b)return;
    if(fid(b)==='imClose'||fid(b)==='imCancel'){dlg.close();return;}
    if(fid(b)==='previewImport'){b.disabled=true;await importNext();return;}
    if(fid(b)==='imBack'){IM.err='';if(IM.tab==='manual'){IM.draft=null;}else IM.step=IM.step==='preview'&&!IM.relay?'map':'pick';drawImport();return;}
    if(fid(b)==='imAgain'){const k=IM.kind;resetIM('manual');IM.kind=k;IM.source='Manual';drawImport();return;}
    if(b.dataset.mkind){IM.kind=b.dataset.mkind;IM.draft=null;IM.err='';IM.step='pick';drawImport();return;}
    if(fid(b)==='imAllWeeks'){const any=IM.weeks.some((w,i)=>IM.sel[i]);IM.weeks.forEach((w,i)=>IM.sel[i]=!any&&w.state!=='existing');drawImport();return;}
    if(fid(b)==='imErrCsv'){errorCsv();return;}
    if(fid(b)==='rdrvOpen'){if(!PERM.write){HOST.notice('View only: driver links cannot be changed from your account.');return;}relayDriverReview();return;}
    try{
      if(b.dataset.undo){const r=await HOST.prompt('Undo this import? Its lines are marked void and leave the totals; they stay in the history.','Reason');if(!r||!r.trim())return;await undoBatch(b.dataset.undo,r.trim());render();drawImport();return;}
      if(b.dataset.dl){const x=BATCHES.find(x=>x.id===b.dataset.dl),a=document.createElement('a');a.href=URL.createObjectURL(x.blob);a.download=x.name;document.body.appendChild(a);a.click();a.remove();return;}
      if(b.dataset.sumApprove){if(!await HOST.ask('Approve this summary? It is used for the report only where no transaction lines exist for the same dates; an earlier approved summary for the same source and dates is replaced (kept in history).'))return;await setSummaryStatus(b.dataset.sumApprove,'approved');render();drawImport();return;}
      if(b.dataset.sumVoid){const r=await HOST.prompt('Void this summary? It stays in the history.','Reason');if(!r||!r.trim())return;await setSummaryStatus(b.dataset.sumVoid,'void',r.trim());render();drawImport();return;}
    }catch(x){HOST.notice('Nothing was changed. '+(x.message||x));}
  });
  dlg.addEventListener('change',e=>{const t=e.target,id=fid(t);
    if(id==='imKind'){IM.kind=t.value;IM.source='';if(IM.parsed)setSheet();IM.err='';drawImport();return;}
    if(id==='imSource'){IM.source=t.value;if(IM.step==='weeks')drawImport();return;}
    if(id==='imSheet'){IM.sheet=+t.value;setSheet();drawImport();return;}
    if(id==='imHead'){IM.head=+t.value;const r=IM.parsed.sheets[IM.sheet].rows;IM.header=r[IM.head].c.map(String);IM.map=autoMap(IM.header,IM.kind);drawImport();return;}
    if(t.dataset.rdrv){const r=IM.rd.find(x=>x.id===t.dataset.rdrv);if(r){r.pcs=t.value;r.how=t.value?'manual':'none';r.sig=t.value?'chosen by hand':'';}return;}
    if(t.dataset.map){IM.map[t.dataset.map]=+t.value;drawImport();return;}
    if(t.dataset.prod){IM.prodMap[t.dataset.prod]=t.value;return;}
    if(id==='imDefProduct'){IM.defProduct=t.value;return;}
    if(id==='imScope'){IM.scope=t.value;return;}
    if(t.dataset.week!=null){IM.sel[t.dataset.week]=t.checked;drawImport();return;}
    if(id==='imConfirm'){IM.confirmDates=t.checked;drawImport();return;}
    if(id==='imLimit'){IM.limit=t.checked;IM.res=buildPreview();IM.confirmDates=false;drawImport();return;}
    if(id==='imFrom'||id==='imTo'){const a=$('imFrom').value,b=$('imTo').value;if(a&&b&&a<=b){IM.range={start:a,end:b};if(IM.step==='preview'){IM.res=buildPreview();IM.confirmDates=false;drawImport();}}return;}
    if(id==='imFile'&&t.files[0]){autoImport([...t.files]);return;}
  });
  dlg.addEventListener('input',e=>{if(IM.tab==='manual'&&IM.draft&&e.target.closest('#fa9-importContent')){IM.draft=null;$('importPreview').innerHTML='';$('previewImport').textContent='Preview';$('imBack').hidden=true;}});
  dlg.addEventListener('close',()=>{IM.busy=false;});
})();
/* adapter for the records the live Fuel Purchases window keeps today ({date,truck,driver,state,gallons,price,vendor,odometer}).
   Read-only mapping used for comparison/testing: the live record has a price per gallon but no billed amount, so the
   amount is calculated and marked as such; retail/discount are "not on the source" (null), never $0. */
function fromLivePurchase(r,i){const q=decToInt(r.gallons,3).v||0,p=numOrNull(r.price).v,netC=p==null?0:Math.round(p*q/10),v=vehicleByUnit(r.truck);
  return {id:'P|PCS|'+(r.id||i),seq:0,txn:'',batch:'pcs-live',batchName:'Entered in PCS',live:r.id||'',line:i+1,ts:r.date,date:r.date,card:'',unitRaw:String(r.truck||''),vehicleId:v?v.id:null,driver:r.driver||'',state:r.state||'',product:'Diesel',productRaw:'',credit:false,
    qtyK:q,retailC:null,discC:null,feeC:null,netC,netCalc:true,vendor:r.vendor||'',odometer:r.odometer?+r.odometer:null,provider:'PCS manual',raw:{...r}};}
/* state mileage entered in PCS before ({date,truck,state,miles}) – read as it is */
function fromLiveMileage(r,i){const v=vehicleByUnit(r.truck),mi=numOrNull(r.miles).v;
  return {id:'M|PCS|'+(r.id||i),batch:'pcs-live',batchName:'Entered in PCS',live:r.id||'',line:i+1,date:r.date,unitRaw:String(r.truck||''),vehicleId:v?v.id:null,driver:'',state:String(r.state||'').toUpperCase().slice(0,2),miles:mi==null?0:mi,provider:'PCS manual',raw:{...r}};}

/* ============================ V7 · compact presentation layer ============================
   Layout and interaction only. Figures come from derive() exactly as before; nothing here changes a total. */
S.sel=null; S.cmpOn=false; S.hid={report:{'Report Cond.':1},purchases:{'Ref':1},mileage:{}}; S.cw={report:{},purchases:{},mileage:{}};
const SHORT={CREDIT_QTY:'Credit to check',MANUAL_DUP:'Typed purchase looks like a Relay line',MPG_LOW:'Low MPG',MPG_HIGH:'High MPG',NO_FUEL:'Drove, but no fuel purchases',DRIVER_UNLINKED:'Driver not linked',REPORT_FLAG:'Flagged on the weekly report',NO_MILES:'Bought fuel, but no miles',LARGE_TXN:'Unusual fuel purchase',DUPLICATE:'Duplicate purchase',UNMAPPED:'Unit not matched',PERIOD_GAL:'High fuel volume',CPM_HIGH:'High cost per mile',INACTIVE_ACTIVITY:'Inactive truck has activity'};
const v7stat=r=>{const sev=r.status==='Review'&&r.active.some(f=>SEVERE[f.code]);
  const [cls,txt]=r.status==='OK'?['d-ok','Normal']:r.status==='Explained'?['d-exp','Explained']:r.status==='Review'?(sev?['d-bad','Data issue']:['d-rev','Review']):[r.status==='No data'?'d-nd':'d-in',r.status];
  return `<span class="state ${cls}" title="${sev?'A purchase on this truck must be verified (duplicate, unusual size or unmatched unit)':''}"><i class="dot"></i>${txt}</span>`;};
const v7finding=r=>{if(r.status==='Explained')return esc(r.finding);const a=[...new Set((r.active.length?r.active:r.findings).map(f=>SHORT[f.code]||f.text))];
  return a.length?esc(a[0])+(a.length>1?`<span class="more">+${a.length-1}</span>`:''):(r.ex&&r.finding?esc(r.finding):'');};
const v7match=r=>S.filter==='all'||(S.filter==='inactive'?r.cond==='Inactive':S.filter==='Review'?r.cond==='Need to check':S.filter==='OK'?r.cond==='Normal':r.status===S.filter);

function renderReport(d,c,cp,cOK){
  const z=d.dz,gz=z.gK/1000,dif=z.difC,s=d.C.screened,pct=z.retailBothC?z.discOnRetailC/z.retailBothC*100:null;
  const same=cp&&days(cp)===days(S.p), old=(v,fmt)=>cp?(cOK&&v!=null&&same?`<i>${fmt(v)}</i>`:''):'', cl=cp?' Small figure = '+label(cp)+(same?'':' (not shown: the two periods have different lengths)')+'.':'';
  const sm=(l,v,tip,act,extra='')=>`<div class="sm" title="${esc(tip+cl)}" ${act?`data-act="${act}" role="button" tabindex="0"`:''}><label>${l}</label><b>${v}</b>${extra}</div>`;
  const src=d.slines.length?(d.lines.length?' Part of this comes from an approved weekly summary.':' From an approved weekly summary.'):'';
  let h=`<div class="strip" id="fa9-strip">`+
    sm('Fuel Cost',z.cnt?usdC(z.netC):NA,`${d.slines.length?'Fuel cost as recorded. A weekly report gives one fuel total per truck and does not separate diesel from other products.':'Diesel as billed by the providers.'} All products incl. DEF, fees and credits: ${usdC(d.spendC).replace(/<[^>]+>/g,'')}.${src} Click for Financial Details.`,'fin',old(c&&c.dz.netC,usdC))+
    sm('Total Mileage',d.mileTrucks?miF(d.miles):NA,`${d.mileTrucks} truck(s) with miles.${d.odoTrucks?' '+d.odoTrucks+' from the odometer readings PCS saved from Samsara (last reading of the period − last reading of the day before).':''}${d.samTrucks?' '+d.samTrucks+' of them from Samsara history (marked S).':''}${d.odoNA.length?' '+d.odoNA.length+' fuelled truck(s) have no verified miles (N/A).':''}`,'',old(c&&c.miles,miF))+
    sm('Gallons',z.cnt?gal(z.gK):NA,`Diesel gallons purchased · ${z.n} line(s)${d.corrected?' · '+d.corrected+' corrected':''}.`,'fin',old(c&&c.dz.gK,gal))+
    sm('Screened MPG',d.mpg==null?NA:n(d.mpg,2),`Total miles ÷ total gallons purchased for the same ${s.n} Normal truck(s) that have both. Purchase based, not fuel burned. Click to see which trucks are in.`,'cohort',old(c&&c.mpg,v=>n(v,2)))+
    sm('Screened Cost / Mile',d.cpm==null?NA:usd(d.cpm),`Billed diesel ÷ miles for the same ${s.n} Normal truck(s).`,'cohort',old(c&&c.cpm,usd))+
    sm('Price / Gallon',z.gK?usd(z.netC/100/gz):NA,'Billed diesel ÷ diesel gallons.','fin')+
    sm('Discount',z.discC==null?NA:`<span class="green">${usdC(z.discC)}</span>`,z.discC==null?'Discount is not on the source data.':'Provider discount on diesel'+(pct==null?'':' · '+n(pct,2)+'% of retail')+(z.incomplete?` · ${z.incomplete} line(s) lack retail, discount or fees`:'')+'.','fin',pct==null?'':`<i>${n(pct,2)}%</i>`)+`</div>`;
  const w=[];
  periodMismatch(d).forEach(m=>w.push(`<span class="red" title="The fuel cost and gallons on this weekly report are, to the cent, the Relay transactions of another week. Check the dates on the report; void it under Import → History if it is the wrong week.">Weekly report dated ${fmtP(m.summary)} has the fuel totals of ${fmtP(m.matches)} – its dates look wrong</span>`));
  if(d.odoNA.length){const why=[...new Set(d.odoNA.map(r=>r.od.why))];w.push(`<span title="${esc(d.odoNA.map(r=>r.unit+': '+r.od.why).join('\n'))}"><b>${d.odoNA.length}</b> fuelled truck${d.odoNA.length>1?'s':''} without verified miles · ${esc(why.length===1?why[0]:why.length+' different reasons')}</span>`);}
  if(!dif&&sumDifC(d)) w.push(`<span><b>${usdC(sumDifC(d))}</b> reconciliation difference (weekly summary) · fees unknown</span><button id="fa9-reconBtn">Financial Details</button>`);
  if(dif) w.push(`<span><b>${usdC(dif)}</b> reconciliation difference${z.feeMiss?' · fees unknown':''}${z.incomplete&&z.expN<z.cnt?' · incomplete':''}</span><button id="fa9-reconBtn">Financial Details</button>`);
  else if(z.cnt&&z.expN<z.cnt) w.push(`<span>Reconciliation incomplete: retail or discount unknown on ${z.cnt-z.expN} of ${z.cnt} diesel line(s)</span><button id="fa9-reconBtn">Financial Details</button>`);
  if(d.flaggedLines.length) w.unshift(`<span title="These purchases stay in every total until someone verifies or corrects them."><b>${d.flaggedLines.length}</b> purchase${d.flaggedLines.length>1?'s':''} to verify · <b>${usdC(sum(d.flaggedLines,x=>x.netC))}</b> · included in totals</span><button id="fa9-reviewBtn">Review</button>`);
  if(d.plan.partial.length) w.push(`<span>${d.plan.partial.length} weekly summary only partly inside these dates – not included</span>`);
  if(w.length) h+=`<div class="warnstrip" id="fa9-warn">${w.join('<i class="vsep"></i>')}</div>`;
  $('top').innerHTML=h; $('filters').innerHTML='';
  const prev=new Map(cOK?c.rows.map(r=>[r.key,r]):[]);
  d.rows.forEach(r=>{const o=prev.get(r.key);r.delta=(r.mpg!=null&&o&&o.mpg!=null)?r.mpg-o.mpg:null;r.priority=RANK[r.status]-(r.status==='Review'&&r.active.some(f=>SEVERE[f.code])?.5:0);});
  const cnt=st=>d.rows.filter(r=>r.status===st).length;
  const rows=d.rows.filter(r=>(r.unit+' '+r.driver).toLowerCase().includes(S.q)&&v7match(r)).sort((a,b)=>{
    const k=S.sort; if(k==='priority') return (a.priority-b.priority)*S.dir||a.unit.localeCompare(b.unit,undefined,{numeric:true});
    const x=a[k],y=b[k]; if(x==null||x==='')return (y==null||y==='')?0:1; if(y==null||y==='')return -1;
    return (typeof x==='number'?x-y:String(x).localeCompare(String(y),undefined,{numeric:true}))*S.dir;});
  const cols=[['unit','Unit','96px'],['driver','Driver',ROOT.clientWidth<900?'118px':'152px'],['mi','Miles','78px',1],['g','Gallons','86px',1],['costC','Fuel Cost','100px',1,'Billed diesel · click a value to see the purchases'],['cpm','$/mi','62px',1,'Billed diesel ÷ miles'],['mpg','MPG','62px',1,'Miles ÷ gallons purchased · click a value for history'],
    ...(cp?[['delta','Δ MPG','66px',1,'Change vs '+label(cp)]]:[]),['priority','Condition','106px'],['finding','Audit Finding','210px'],['rcond','Report Cond.','110px',0,'Condition as written on the weekly report'],['note','Report Note','',0,'Note as written on the weekly report']];
  $('gridwrap').innerHTML=`<table class="grid" id="fa9-grid">${th(cols)}<tbody>${rows.map(r=>{
    const out=r.mpg!=null&&(r.mpg<RULES.mpgMin||r.mpg>RULES.mpgMax), full=r.findings.map(f=>f.text).join(' · ')||r.finding;
    return `<tr data-row="${r.key}" tabindex="0" class="${S.sel===r.key||(S.child&&S.child.type==='truck'&&S.child.key===r.key)?'f9sel':''}"><td class="strong">${esc(r.unit)}${!r.v&&r.unitLevel?' <span class="amber" title="Not in the truck list">?</span>':''}</td><td class="v986-dn" title="${esc(r.driver)}">${esc(r.driver)||DASH}</td>`+
      `<td class="num" title="${esc(r.od?(r.od.mi!=null?'From '+odSrc(r.od)+': '+n(r.od.from,0)+' → '+n(r.od.to,0)+(r.od.partial?' · period not finished':''):'N/A – '+r.od.why):'')}">${r.mi==null&&r.od&&(r.L.length||r.S.length)?NA:miF(r.mi)+odS(r.od)}</td><td class="num">${gal(r.gK)}</td><td class="num f9lk" data-go="pur">${usdC(r.costC)}</td><td class="num${r.cpm>RULES.costPerMileMax?' red':''}">${r.cpm==null?DASH:usd(r.cpm)}</td><td class="num f9lk${out?' red':''}" data-go="hist">${r.mpg==null?DASH:n(r.mpg,2)}</td>`+
      (cp?`<td class="num mut">${r.delta==null?'N/A':(r.delta>=0?'+':'−')+n(Math.abs(r.delta),2)}</td>`:'')+
      `<td>${v7stat(r)}</td><td class="${full?'f9lk':''}" data-go="inv" title="${esc(full)}">${v7finding(r)||DASH}</td><td class="mut" title="${esc(r.rcond)}">${esc(r.rcond)}</td><td title="${esc(r.note)}">${esc(r.note)}</td></tr>`;}).join('')||`<tr><td colspan="${cols.length}" class="empty">${d.hasData?'No trucks match.':'No purchases or mileage recorded for '+label(S.p)+'. Use Import or Add'+'.'}</td></tr>`}</tbody></table>`;
  $('foot').textContent=`${rows.length===d.rows.length?d.rows.length:rows.length+' of '+d.rows.length} trucks · ${cnt('Review')} need review · ${cnt('Explained')} explained`+(d.slines.length?' · weekly summary data':'')+(()=>{const pv=[...new Set(d.lines.map(x=>x.provider))].sort();return pv.length?' · purchases on file: '+pv.join(' + ')+' only':'';})();$('foot').dataset.more=`All products recorded ${usdC(d.spendC).replace(/<[^>]+>/g,'')}`+(d.notListed?` · ${d.notListed} unit(s) not in truck list`:'');
}

function finBody(d){
  const z=d.dz,gz=z.gK/1000,dif=z.difC,pct=z.retailBothC?z.discOnRetailC/z.retailBothC*100:null,expDisc=z.retailBothC==null?null:z.retailBothC-z.discOnRetailC,allFeeUnk=z.cnt&&z.feeMiss===z.cnt;
  const kv=(l,v,calc,tip='')=>`<span title="${tip}">${l}</span><b class="${calc?'calc':''}" title="${tip}">${v}</b>`;
  return `<div class="kv2">`+
    kv('Retail price',z.retailC==null?NA:usdC(z.retailC),0,'Recorded: price before discount, from the provider')+kv('Gallons',z.cnt?gal(z.gK):NA)+
    kv('Discount',z.discC==null?NA:`<span class="green">${usdC(z.discC)}</span>`,0,'Recorded: provider savings')+kv('Price per gallon (billed)',z.gK?usd(z.netC/100/gz):NA,1,'Actual recorded cost ÷ gallons')+
    kv('Expected net cost',expDisc==null?NA:usdC(expDisc),1,'Retail − discount, only for lines where both are known')+kv('Price per gallon (expected)',expDisc!=null&&z.gRetailK?usd(expDisc/100/(z.gRetailK/1000)):NA,1)+
    kv('Fees',allFeeUnk?'<span class="mut">unknown</span>':usdC(z.feeC)+(z.feeMiss?' <span class="mut">+ unknown</span>':''),0,'Recorded where the source lists them; never assumed to be $0')+kv('Discount per gallon',z.discC!=null&&z.gDiscK?usd(z.discC/100/(z.gDiscK/1000)):NA,1)+
    kv('Expected incl. fees',z.expC==null||allFeeUnk?NA:usdC(z.expC),1,allFeeUnk?'Cannot be calculated: fees are not on the source':'Retail − discount + known fees')+kv('Discount %',pct==null?NA:n(pct,2)+'%',1,'Discount ÷ retail × 100')+
    kv('Actual recorded cost',z.cnt?`<span class="strong">${usdC(z.netC)}</span>`:NA,0,'Recorded: what the providers billed for diesel. Never replaced by a calculated value.')+kv('Other products',usdC(d.otherC),0,'DEF, reefer, fees, shop items and credits – kept out of the diesel figures')+
    kv(z.feeMiss?'Difference before unknown fees':'Recorded − expected',dif==null?NA:`<span class="${dif?'amber strong':''}">${usdC(dif)}</span>`,1,'To check against the statements – not a confirmed overcharge')+kv('All products recorded',usdC(d.spendC))+`</div>`+
    (z.cnt&&(z.incomplete||z.expN<z.cnt)?`<p class="amber">Reconciliation is incomplete: ${z.expN<z.cnt?`${z.cnt-z.expN} of ${z.cnt} diesel line(s) have no retail or discount on the source and are left out of “expected”; `:''}${z.feeMiss?`fees are unknown on ${z.feeMiss} line(s). `:''}Unknown values are not treated as $0.</p>`:'')+
    `<h3>By provider</h3>${providerTable(d)}`+
    (d.plan.entries.length?`<h3>Weekly summaries for this period · only the part not itemised in ledger lines is added</h3>${summaryTable(d)}`:'')+
    `<h3>All products · recorded spend</h3>${productTable(d)}`;
}
function openChild(c){ if(S.dirty){HOST.ask('You have an unsaved explanation. Discard it?').then(ok=>{if(ok){S.dirty=false;openChild(c);}});return;} S.child=c; const el=$('child'); el.hidden=!c; el.classList.toggle('wide',!!c&&c.type==='sheet'); el.classList.toggle('mid',!!c&&(c.type==='fin'||c.type==='cohort')); if(c&&!el.dataset.moved){el.style.left='';el.style.top='';} if(c&&c.type==='truck')S.sel=c.key; render(); if(c) drawChild(); }
function drawChild(){ const c=S.child,d=__d; if(!c)return; $('cbody').classList.remove('tw');
  if(c.type==='truck'){const r=d.rows.find(r=>r.key===c.key); if(!r){openChild(null);return;} $('ctitle').textContent=(r.unitLevel?'Unit '+r.unit+(r.driver?' · '+r.driver.split(',')[0]:'')+(r.v?'':' (not in truck list)'):'Unmatched purchases')+' · '+label(S.p); $('cbody').innerHTML=truckBody(r,d);
    c.tt=c.focus?(c.focus==='inv'?'ov':c.focus):(c.tt||'ov');c.focus=null;v9tabs(c,r);}
  if(c.type==='purchase'){const x=PURCHASES.find(x=>x.id===c.id); if(!x){openChild(null);return;} $('ctitle').textContent='Purchase '+(x.txn||(x.manual?'(manual entry)':'row '+x.line)); $('cbody').innerHTML=purchaseBody(x,d);}
  if(c.type==='sheet'){$('ctitle').textContent='Weekly report – spreadsheet layout'; $('cbody').innerHTML=sheetBody(d);}
  if(c.type==='fin'){$('ctitle').textContent='Financial Details · '+label(S.p); $('cbody').innerHTML=finBody(d);}
  if(c.type==='cohort'){$('ctitle').textContent='MPG and cost per mile · which trucks are counted · '+label(S.p); $('cbody').innerHTML=`<p class="mut">Every row is total miles ÷ total gallons for the same trucks. Mixed groups show N/A.</p>${cohortTable(d)}`;} }

/* toolbar state, column widths, hidden columns, resize handles – runs after every render */
function v990min(h){try{const s=h.querySelector('.v989-sl');if(!s||!s.firstChild)return 36;const r=document.createRange();r.selectNodeContents(s.firstChild);const w=r.getBoundingClientRect().width;return w?Math.max(36,Math.ceil(w)+34):36;}catch(e){return 36;}}
function v7after(){
  $('filter').hidden=$('finBtn').hidden=$('finSep').hidden=S.tab!=='report';$('foot').title=[S.tab==='report'?$('foot').dataset.more:'',$('foot2').textContent].filter(Boolean).join(' · '); $('cmpBtn').hidden=S.tab!=='report'; $('cmpBtn').classList.toggle('on',S.cmpOn||S.compare!=='off'); $('filter').value=S.filter;{const d=__d,c=f=>d.rows.filter(r=>(S.tab!=='report'||S.idle||!idle118(r))&&f(r)).length,o=$('filter').options;o[0].text='All trucks · '+c(()=>true);o[1].text='Need to check · '+c(r=>r.cond==='Need to check');o[2].text='Explained · '+c(r=>r.status==='Explained');o[3].text='Normal · '+c(r=>r.cond==='Normal');o[4].text='Inactive · '+c(r=>r.cond==='Inactive');} $('finBtn').classList.toggle('on',!!S.child&&S.child.type==='fin');
  $('toolbar').classList.toggle('many',S.tab==='purchases'||S.mode==='custom'||S.compare==='custom');
  const t=$('gridwrap').querySelector('table'); let css=''; if(!t)return;
  [...t.querySelectorAll('thead th')].forEach((h,i)=>{const name=h.textContent.replace(/[↑↓]/g,'').trim(); h.dataset.col=name;
    if(S.hid[S.tab][name]) css+=`#fa9-gridwrap table tr>*:nth-child(${i+1}){display:none}`;
    let w=S.cw[S.tab][name]; if(w){w=Math.max(w,v990min(h));h.style.width=h.style.minWidth=w+'px';}
    if(!h.querySelector('.rz')) h.insertAdjacentHTML('beforeend','<i class="rz" title="Drag to resize"></i>');});
  {const e=t.querySelector('tbody td.empty');if(e)e.colSpan=Math.max(1,[...t.querySelectorAll('thead th')].filter(h=>!S.hid[S.tab][h.dataset.col]).length);}
  let st=document.getElementById('fa9-v7hide'); if(!st){st=document.createElement('style');st.id='fa9-v7hide';document.head.appendChild(st);CLEAN.push(()=>st.remove());} st.textContent=css;
}
(function(){let o=null;
  ROOT.addEventListener('pointerdown',e=>{if(!e.target.classList||!e.target.classList.contains('rz'))return;const h=e.target.parentElement;o={h,x:e.clientX,w:h.getBoundingClientRect().width};e.preventDefault();document.body.style.cursor='col-resize';});
  ROOT.addEventListener('pointermove',e=>{if(!o)return;const w=Math.max(v990min(o.h),Math.round(o.w+e.clientX-o.x));o.h.style.width=o.h.style.minWidth=w+'px';S.cw[S.tab][o.h.dataset.col]=w;});
  ROOT.addEventListener('pointerup',()=>{if(o){o=null;document.body.style.cursor='';savePrefs();}});
  ROOT.addEventListener('click',e=>{if(e.target.classList&&e.target.classList.contains('rz')){e.stopPropagation();e.preventDefault();}},true);})();
function v7menu(el,x,y){el.hidden=false;const w=$('win').getBoundingClientRect(),r=el.getBoundingClientRect();el.style.right='auto';el.style.left=Math.max(4,Math.min(x-w.left,w.width-r.width-4))+'px';el.style.top=Math.max(4,Math.min(y-w.top,w.height-r.height-4))+'px';}
ROOT.addEventListener('click',e=>{
  const b=e.target.closest('button'),id=b&&fid(b);
  if(!e.target.closest('#fa9-eyeBtn')&&!e.target.closest('#fa9-eyeMenu'))$('eyeMenu').hidden=true;
  if(!e.target.closest('#fa9-ctx')||b)$('ctx').hidden=true;
  if(id==='finBtn'||id==='reconBtn'){openChild(S.child&&S.child.type==='fin'&&id==='finBtn'?null:{type:'fin'});return;}
  if(id==='cmpBtn'){S.cmpOn=!(S.cmpOn||S.compare!=='off');if(!S.cmpOn){S.compare='off';if(S.sort==='delta'){S.sort='priority';S.dir=1;}}render();if(S.cmpOn)$('compare').focus();return;}
  if(id==='eyeBtn'){const m=$('eyeMenu');if(!m.hidden){m.hidden=true;return;}const t=$('gridwrap').querySelector('table');
    m.innerHTML='<h5>Show in table</h5>'+(t?[...t.querySelectorAll('thead th')].map(h=>`<label><input type="checkbox" data-colname="${esc(h.dataset.col)}" ${S.hid[S.tab][h.dataset.col]?'':'checked'}>${esc(h.dataset.col)}</label>`).join(''):'');m.hidden=false;return;}
  if(b&&b.dataset.ctx){const [a,k]=[b.dataset.ctx,b.dataset.key];
    if(a==='audit')openChild({type:'truck',key:k}); if(a==='hist')openChild({type:'truck',key:k,focus:'hist'});
    if(a==='pur'){S.pf={provider:'all',product:'all',unit:k,flag:'all'};S.child=null;$('child').hidden=true;switchTab('purchases');}
    if(a==='mil'){S.mUnit=k;S.child=null;$('child').hidden=true;switchTab('mileage');}
    if(a==='purchase')openChild({type:'purchase',id:k}); if(a==='copy'){try{navigator.clipboard.writeText(k);}catch(x){}}
    return;}
  const act=e.target.closest('[data-act]'); if(act){openChild({type:act.dataset.act});return;}
},true);
ROOT.addEventListener('change',e=>{if(e.target.dataset.colname){const n=e.target.dataset.colname;if(e.target.checked)delete S.hid[S.tab][n];else S.hid[S.tab][n]=1;v7after();savePrefs();}});
ROOT.addEventListener('dblclick',e=>{const r=e.target.closest('tr[data-row]');if(r){openChild({type:'truck',key:r.dataset.row});return;}const p=e.target.closest('tr[data-purchase]');if(p)openChild({type:'purchase',id:p.dataset.purchase});});
ROOT.addEventListener('contextmenu',e=>{const r=e.target.closest('tr[data-row]'),p=e.target.closest('tr[data-purchase]');if(!r&&!p)return;e.preventDefault();const m=$('ctx');
  if(r){const k=r.dataset.row,row=__d.rows.find(x=>x.key===k);S.sel=k;ROOT.querySelectorAll('tr[data-row]').forEach(t=>t.classList.toggle('f9sel',t===r));
    m.innerHTML=`<button data-ctx="audit" data-key="${esc(k)}">Open fuel audit</button><button data-ctx="audit" data-key="${esc(k)}">Explain / add note…</button><button data-ctx="hist" data-key="${esc(k)}">MPG history</button><button data-ctx="pur" data-key="${esc(k)}">Show purchases</button><button data-ctx="mil" data-key="${esc(k)}">Show state mileage</button><button data-ctx="copy" data-key="${esc(row?row.unit:k)}">Copy unit number</button>`;}
  else{const x=PURCHASES.find(x=>x.id===p.dataset.purchase)||{};S.selP=p.dataset.purchase;ROOT.querySelectorAll('tr[data-purchase]').forEach(t=>t.classList.toggle('f9sel',t===p));
    m.innerHTML=`<button data-ctx="purchase" data-key="${esc(p.dataset.purchase)}">Open / edit purchase</button>${x.vehicleId?`<button data-ctx="audit" data-key="${esc(x.vehicleId)}">Open truck fuel audit</button>`:''}<button data-ctx="copy" data-key="${esc(x.txn||'')}">Copy reference</button>`;}
  v7menu(m,e.clientX,e.clientY);});
onKey(e=>{
  if(e.key==='Escape'){if(!$('ctx').hidden){$('ctx').hidden=true;e.stopImmediatePropagation();return;}if(!$('eyeMenu').hidden){$('eyeMenu').hidden=true;e.stopImmediatePropagation();return;}}
  if(e.target.matches&&e.target.matches('.sm[data-act]')&&(e.key==='Enter'||e.key===' ')){e.preventDefault();openChild({type:e.target.dataset.act});}
},true);

/* V9: truck window = summary on top + three tabs. Only regroups what truckBody() already produced. */
function v9tabs(c,r){const b=$('cbody'),k=[...b.children],hp=$('secPur'),mil=k.find(e=>e.tagName==='H3'&&/^Mileage in this period/.test(e.textContent));
  const mk=cl=>{const e=document.createElement('div');e.className=cl;return e;},head=mk('thd'),P={ov:mk('tpane'),pur:mk('tpane'),hist:mk('tpane')};let cur='head';
  k.forEach(e=>{if(e===hp)cur='pur';else if(e===mil)cur='hist';else if(cur==='head'&&(e.tagName==='UL'||e.tagName==='H3'))cur='ov';
    if(e.classList.contains('four'))head.appendChild(e);else(cur==='head'?head:P[cur]).appendChild(e);});
  const nf=r.active.length,bar=mk('ttabs');bar.innerHTML=`<button data-tt="ov">Overview${nf?`<span>${nf}</span>`:''}</button><button data-tt="pur">Purchases<span>${r.L.length}</span></button><button data-tt="hist">History</button>`;
  b.classList.add('tw');b.append(head,bar,P.ov,P.pur,P.hist);Object.entries(P).forEach(([n,e])=>{e.dataset.pane=n;});v9show(c.tt);}
function v9show(t){ROOT.querySelectorAll('#fa9-cbody .tpane').forEach(e=>e.hidden=e.dataset.pane!==t);ROOT.querySelectorAll('.ttabs button').forEach(e=>e.classList.toggle('on',e.dataset.tt===t));}
ROOT.addEventListener('click',e=>{const b=e.target.closest('.ttabs button');if(b&&S.child){S.child.tt=b.dataset.tt;v9show(b.dataset.tt);}});
$('gridwrap').addEventListener('scroll',e=>e.currentTarget.classList.toggle('scrolled',e.currentTarget.scrollLeft>0),{passive:true});

/* ============================ RELAY (fuel card provider) ============================
   The Relay "All Transactions" CSV is recognised by its column names; nothing has to be mapped by hand.
   One Relay transaction (one CSV row) can hold Diesel, DEF and Reefer. Each product becomes one ledger line with the
   identity  P|Relay|<transaction id>/<product>  so the same transaction can never be saved twice, whoever imports it
   and from whichever copy of the file. The transaction total is kept for checking only; it is never added on top of
   its product lines. IDs are kept as text from the first parsing step. */
/* 1.1.9: the reporting day of a Relay purchase. 'work' = Relay work_date (the day at the fuel station); 'et' = the US Eastern day of the processing time (1.1.8 and before). The original time stamp is always kept. */
const DATE119='work';
const RELAY_TXN=['work_date','processing time','id','status','total','Truck #','driver','volume diesel','total_price diesel','total_gross diesel','discount_amount diesel'];
/* second Relay layout: the "Transactions" report with one row per product (Driver Card, Transaction Date, ... Product total price) */
const RELAY_LINES=['Transaction ID','Transaction Date','Truck #','Product','Product Quantity','Product total price','Product gross price'];
const relayProd=x=>{const t=String(x||'').trim().toLowerCase();return t==='diesel'?'Diesel':t==='def'?'DEF':/^reefer/.test(t)?'Reefer':String(x||'').trim();};
const RELAY_HEAD=['Date','Time','Transaction ID','Unit','Driver','Product','Quantity','Price per gallon','Retail amount','Discount amount','Fees','Billed amount','Vendor','City','State','Odometer','Relay transaction','Relay Driver ID','Status','Processed (original)','Transaction total','Discounted price per gallon'];
const RELAY_MAP={date:0,time:1,txn:2,unit:3,card:-1,driver:4,product:5,qty:6,ppg:7,retail:8,discount:9,fees:10,billed:11,vendor:12,city:13,state:14,odometer:15};
const RELAY_PROD=[['Diesel','diesel'],['DEF','def'],['Reefer','reefer']];
function relayKind(p){const rows=p&&p.sheets&&p.sheets[0]&&p.sheets[0].rows;if(!rows||!rows.length)return '';const h=rows[0].c.map(c=>String(c).trim());
  if(RELAY_TXN.every(k=>h.includes(k)))return 'txn';
  if(RELAY_LINES.every(k=>h.includes(k)))return 'lines';
  if(h.includes('Relay Driver ID')&&h.includes('First name')&&h.includes('Last name'))return 'drivers';
  return '';}
const cents=x=>{const r=decToInt(x,2);return r.v==null?0:r.v;};
/* Eastern calendar date of an original Relay time stamp ("2026-11-29 21:20:18.150507 -0500 EST") */
function relayEtDate(ts){const m=String(ts||'').match(/^(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d)(?:\.\d+)? ([+-])(\d\d)(\d\d)/);if(!m)return '';
  const utc=Date.UTC(+m[1],+m[2]-1,+m[3],+m[4],+m[5],+m[6])-(m[7]==='-'?-1:1)*((+m[8])*60+(+m[9]))*60000;
  try{return new Intl.DateTimeFormat('en-CA',{timeZone:REPORT_TZ,year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(utc));}catch(e){return '';}}
function relayRead(p,kind){
  const rows=p.sheets[0].rows,h=rows[0].c.map(c=>String(c).trim()),ix={};h.forEach((k,i)=>{if(!(k in ix))ix[k]=i;});
  const g=(r,k)=>ix[k]==null?'':String(r.c[ix[k]]??'').trim();
  if(kind==='drivers'){IM.kind='rdrivers';IM.source='Relay';IM.rd=relayDriverPropose(rows.slice(1).filter(r=>g(r,'Relay Driver ID')).map(r=>({id:cid(g(r,'Relay Driver ID')),first:g(r,'First name'),last:g(r,'Last name'),phone:g(r,'Phone'),email:g(r,'Email'),truck:g(r,'Truck #')})));IM.step='rdrivers';return;}
  if(kind==='lines')return relayReadLines(rows,h,g);
  const out=[{n:rows[0].n,c:RELAY_HEAD}],meta={txns:0,settled:0,lines:0,notSettled:{},mismatch:[],taxed:0,orig:{},etShift:0,etWeekShift:0,billedC:0,ids:new Set(),dupIds:0};
  rows.slice(1).forEach(r=>{const id=g(r,'id');if(!id&&!g(r,'work_date'))return;meta.txns++;
    const status=g(r,'status').toLowerCase();if(status!=='settled'){meta.notSettled[status||'(blank)']=(meta.notSettled[status||'(blank)']||0)+1;return;}   /* 1.1.9: a row that is not settled never claims the transaction ID */
    if(meta.ids.has(id)){meta.dupIds++;return;}meta.ids.add(id);
    meta.settled++;
    const pt=g(r,'processing time'),E=relayEt(pt),fd=g(r,'work_date'),wd=DATE119==='work'?(fd||(E?E.date:'')):(E?E.date:fd),m=DATE119==='work'?(pt.match(/^\d{4}-\d\d-\d\d (\d\d:\d\d)/)||(E?[0,E.time]:null)):(E?[0,E.time]:pt.match(/^\d{4}-\d\d-\d\d (\d\d:\d\d)/));
    if(E&&E.date!==fd){meta.etShift++;if(weekOf(E.date).start!==weekOf(fd).start)meta.etWeekShift++;}
    const o={};h.forEach((k,i)=>{const v=String(r.c[i]??'').trim();if(v!==''&&k)o[k]=v;});meta.orig[id]=scrub(o);
    const base=k=>[wd,m?m[1]:'',id+'/'+k,g(r,'Truck #'),g(r,'driver'),k,'','','','','0.00','',g(r,'location'),g(r,'location_city'),g(r,'location_state'),g(r,'Odometer'),id,cid(g(r,'relay driver id')),status,pt,g(r,'total'),''];
    let sumC=0;const push=c=>{out.push({n:r.n,c});meta.lines++;};
    RELAY_PROD.forEach(([label,k])=>{const f=x=>g(r,x+' '+k);if(!['volume','total_price','total_gross'].some(x=>f(x)!==''&&Number(f(x))!==0))return;
      const c=base(label);c[6]=f('volume');c[7]=f('retail_price');c[8]=f('total_gross');c[9]=f('discount_amount');c[11]=f('total_price');c[21]=f('discounted_price');sumC+=cents(f('total_price'));push(c);});
    const fee=cents(g(r,'fee'));if(fee){const c=base('Fee');c[10]='';c[11]=g(r,'fee');sumC+=fee;push(c);}
    const tot=cents(g(r,'total'));meta.billedC+=tot;
    if(cents(g(r,'sales_tax'))||cents(g(r,'sales_discount')))meta.taxed++;
    if(tot!==sumC){meta.mismatch.push(id);const c=base('Not itemised by Relay');c[10]='';c[11]=((tot-sumC)/100).toFixed(2);push(c);}   /* the provider's billed total is kept; the part Relay did not itemise is shown as its own line */
  });
  IM.parsed={sheets:[{name:'Relay',rows:out}]};IM.sheet=0;IM.head=0;IM.header=RELAY_HEAD.slice();IM.kind='purchases';IM.source='Relay';IM.map={...RELAY_MAP};IM.prodMap={'Not itemised by Relay':'Other'};IM.scope='all';IM.relay=meta;
  IM.confirmDates=false;IM.limit=false;IM.res=buildPreview();if(IM.res.detected)IM.range={...IM.res.detected};IM.step='preview';
}
/* Relay report with one row per product. Same identity as the other layout (transaction id / product), so a purchase
   that is in both reports is saved once. This report has no status, driver id or original time stamp. */
function relayReadLines(rows,h,g){
  const out=[{n:rows[0].n,c:RELAY_HEAD}],meta={lineFile:true,txns:0,settled:0,lines:0,notSettled:{},mismatch:[],taxed:0,orig:{},etShift:0,etWeekShift:0,billedC:0,ids:new Set(),dupIds:0},T=new Map(),seen=new Set();
  rows.slice(1).forEach(r=>{const id=g(r,'Transaction ID');if(!id)return;const k=id+'/'+r.c.map(c=>String(c??'').trim()).join('\u0001');if(seen.has(k)){meta.dupIds++;return;}seen.add(k);if(!T.has(id))T.set(id,[]);T.get(id).push(r);});   /* 1.1.9: only a row that is identical in every column is a repeat */
  /* 1.1.9: lines of the same product under one transaction ID get a number that depends on their content, not on the row order of the file */
  const lk119=r=>[g(r,'Product Quantity'),g(r,'Product total price'),g(r,'Product gross price'),g(r,'Transaction Time')].map(x=>{const v=Number(x);return x!==''&&isFinite(v)?('000000000000'+Math.round((v+1e6)*1000)).slice(-12):String(x);}).join('|');
  T.forEach((L,id)=>{const by={};L.forEach(r=>{const p=relayProd(g(r,'Product'));(by[p]=by[p]||[]).push(r);});Object.keys(by).forEach(p=>{by[p].sort((a,b)=>lk119(a)<lk119(b)?-1:lk119(a)>lk119(b)?1:0).forEach((r,i)=>{r.k119=i?p+'#'+(i+1):p;if(i)meta.sameProd=(meta.sameProd||0)+1;});});});
  T.forEach((L,id)=>{meta.txns++;meta.settled++;meta.ids.add(id);
    const fees=L.map(r=>cents(g(r,'Fee'))),feeC=fees.every(f=>f===fees[0])?fees[0]:fees.reduce((a,b)=>a+b,0),totC=L.reduce((a,r)=>a+cents(g(r,'Product total price')),0)+feeC,r0=L[0];
    const o={};h.forEach((k,i)=>{if(!k)return;const v=[...new Set(L.map(r=>String(r.c[i]??'').trim()))].filter(x=>x!=='');if(v.length)o[k]=v.join(' | ');});meta.orig[id]=scrub(o);
    const base=(r,k,pl)=>[g(r,'Transaction Date'),g(r,'Transaction Time'),id+'/'+k,g(r,'Truck #'),g(r,'Driver Name'),pl||k,'','','','','0.00','',g(r,'Vendor'),g(r,'Vendor City'),g(r,'Vendor State'),g(r,'Odometer'),id,'','','',(totC/100).toFixed(2),''];
    L.forEach(r=>{const c=base(r,r.k119||relayProd(g(r,'Product')),relayProd(g(r,'Product')));c[6]=g(r,'Product Quantity');c[7]=g(r,'Product retail price');c[8]=g(r,'Product gross price');c[9]=g(r,'Product discount');c[11]=g(r,'Product total price');c[21]=g(r,'Product discounted price');out.push({n:r.n,c});meta.lines++;});
    if(feeC){const c=base(r0,'Fee');c[10]='';c[11]=(feeC/100).toFixed(2);out.push({n:r0.n,c});meta.lines++;}
    meta.billedC+=totC;});
  IM.parsed={sheets:[{name:'Relay',rows:out}]};IM.sheet=0;IM.head=0;IM.header=RELAY_HEAD.slice();IM.kind='purchases';IM.source='Relay';IM.map={...RELAY_MAP};IM.prodMap={};IM.scope='all';IM.relay=meta;
  IM.confirmDates=false;IM.limit=false;IM.res=buildPreview();if(IM.res.detected)IM.range={...IM.res.detected};IM.step='preview';
}
/* after the normal row check: add the Relay identity fields and keep the original source row (once per transaction) */
function relayFinish(res){const meta=IM.relay,first=new Set();
  res.rows.forEach(o=>{if(!o.rec)return;const w=o.raw,id=w['Relay transaction'];
    Object.assign(o.rec,{ptxn:id,drvId:String(w['Relay Driver ID']||''),status:w.Status,tsOrig:w['Processed (original)'],workDate:o.rec.date,wdate:o.rec.date,etDate:relayEtDate(w['Processed (original)']),pTotalC:decToInt(w['Transaction total'],2).v,ppgRaw:w['Price per gallon'],dppgRaw:w['Discounted price per gallon']});
    if(o.rec.product==='Fee'||o.rec.productRaw==='Not itemised by Relay'){o.rec.feeC=null;if(o.rec.productRaw==='Not itemised by Relay')o.warns.push('Relay did not itemise this part of the billed total');}
    o.rec.raw=first.has(id)?{'Relay transaction':id,note:'source row is kept on the first line of this transaction'}:(first.add(id),meta.orig[id]||{});});
  return res;}
{const base=buildPreview;buildPreview=function(){const r=base();return IM.relay&&IM.source==='Relay'?relayFinish(r):r;};}

/* ---- Relay driver IDs -> PCS drivers (one-time link, reviewed by a person where it is not certain) ---- */
const RDRV={};
const nameTok=s=>String(s||'').toLowerCase().replace(/[^a-z ]/g,' ').split(/\s+/).filter(Boolean).sort().join(' ');
const digits10=s=>String(s||'').replace(/\D/g,'').slice(-10);
function relayDriverPropose(list){const P=HOST.drivers();
  return list.map(r=>{const nm=nameTok(r.first+' '+r.last),em=String(r.email||'').trim().toLowerCase(),ph=digits10(r.phone),hits={};
    P.forEach(d=>{const s=[],dp=String(d.phone||'').replace(/\D/g,'');
      if(nm&&nameTok((d.first||'')+' '+(d.last||''))===nm||nm&&nameTok(d.name)===nm)s.push('name');
      if(em&&String(d.email||'').trim().toLowerCase()===em)s.push('email');
      if(ph.length===10&&dp&&(dp.slice(-10)===ph||(dp.length===10&&dp[0]==='1'&&('1'+ph).indexOf(dp)===0)))s.push('phone');
      if(s.length)hits[d.id]=s;});
    const ids=Object.keys(hits),old=RDRV[r.id];let pcs='',how='none',sig='';
    if(old&&old.how==='manual'){pcs=old.pcs||'';how='manual';sig=old.sig||'';}                     /* a link a person chose is never replaced automatically */
    else if(ids.length===1){sig=hits[ids[0]].join('+');if(hits[ids[0]].includes('name')||hits[ids[0]].length>=2){pcs=ids[0];how='auto';}else how='review';}
    else if(ids.length>1){how='review';sig='more than one PCS driver fits';}
    return {id:String(r.id),name:(r.first+' '+r.last).replace(/\s+/g,' ').trim(),truck:r.truck||'',pcs,how,sig,cand:ids};});}
function relayDriverOps(){const at=nowIso();return IM.rd.map(r=>({s:'rdrivers',put:{id:r.id,name:r.name,truck:r.truck,pcs:r.pcs||'',how:r.pcs?(r.how==='auto'?'auto':'manual'):(r.how==='review'?'review':'none'),sig:r.sig||'',by:S.demoBy,at}}));}
async function relayDriverSave(){const ops=relayDriverOps(),n=ops.filter(o=>o.put.pcs).length;
  await Store.commit(ops,{action:'relay driver links',file:IM.file?IM.file.name:'',linked:n,open:ops.length-n});
  ops.forEach(o=>{RDRV[o.put.id]=o.put;});return {n,open:ops.length-n};}
function relayDriversHtml(err){const P=HOST.drivers().slice().sort((a,b)=>String(a.name).localeCompare(String(b.name))),R=IM.rd,auto=R.filter(r=>r.how==='auto').length,man=R.filter(r=>r.how==='manual'&&r.pcs).length,open=R.filter(r=>!r.pcs).length;
  const lab={auto:'Linked automatically',manual:'Chosen by hand',review:'Please check',none:'No PCS driver found'},order={review:0,none:1,manual:2,auto:3};
  return `<p><b>${esc(IM.file.name)}</b> · Relay driver list · ${R.length} drivers</p>
    <div class="finance-values six"><div><small>Linked automatically</small><b class="green">${auto}</b></div><div><small>Chosen by hand</small><b>${man}</b></div><div><small>Not linked</small><b class="${open?'amber':''}">${open}</b></div></div>
    <p class="inline-muted">A driver is linked automatically only when the name matches one PCS driver, or two of name / e-mail / phone agree. Everything else waits for you. Linking never changes a driver, a truck or a current assignment in PCS; purchases always keep the driver name Relay recorded.</p>
    <div class="scrollbox tall"><table class="mini"><thead><tr><th>Relay driver</th><th>Relay Driver ID</th><th>Truck in Relay</th><th>PCS driver</th><th>Match</th></tr></thead><tbody>${R.slice().sort((a,b)=>order[a.how]-order[b.how]||a.name.localeCompare(b.name)).map(r=>`<tr><td>${esc(r.name)}</td><td class="mut">${esc(r.id)}</td><td>${esc(r.truck)}</td>
      <td><select data-rdrv="${esc(r.id)}" aria-label="PCS driver for ${esc(r.name)}"><option value="">— not linked —</option>${P.map(d=>`<option value="${esc(d.id)}" ${d.id===r.pcs?'selected':''}>${esc(d.name)}${d.status&&d.status!=='Active'?' ('+esc(d.status)+')':''}</option>`).join('')}</select></td>
      <td class="${r.how==='auto'?'green':r.pcs?'':'amber'}">${lab[r.pcs&&r.how!=='auto'?'manual':r.how]}${r.sig?' <span class="mut">· '+esc(r.sig)+'</span>':''}</td></tr>`).join('')}</tbody></table></div>${err}`;}

/* 1.0.994: the odometer / Samsara miles source was removed from the Fuel window. The two empty helpers below are only
   referenced by older, no longer used Report code that a later clean-up build removes. */
const odSrc=()=>'', odS=()=>'';
/* a weekly report whose fuel figures are, to the cent, the transaction totals of ANOTHER week: its dates are probably wrong */
function periodMismatch(d){const out=[];d.plan.entries.forEach(e=>{if(!e.rowsS||e.rowsBilledC==null)return;
    [-14,-7,7,14].forEach(sh=>{const q={start:plus(e.period.start,sh),end:plus(e.period.end,sh)},L=PURCHASES.filter(x=>live(x)&&within(x,q));if(!L.length)return;
      const all=sum(L,x=>x.netC),dz=sum(L.filter(x=>x.product==='Diesel'),effQtyK);
      if(all===e.rowsBilledC&&Math.abs(dz-e.rowsQtyK)<=50)out.push({summary:e.period,matches:q,billedC:all});});});
  return out;}
/* ---- helpers used by the wizard and the report ---- */
const pcsDriver=id=>{const l=RDRV[String(id||'')];if(!l||!l.pcs)return null;return HOST.drivers().find(d=>String(d.id)===String(l.pcs))||null;};
/* drivers seen on new Relay lines that have no link yet: linked now when the name fits exactly one PCS driver */
function relayAutoLinks(recs){const seen={};recs.forEach(r=>{if(r.drvId&&!RDRV[r.drvId]&&!seen[r.drvId])seen[r.drvId]={id:r.drvId,first:r.driver||'',last:'',phone:'',email:'',truck:''};});
  const at=nowIso();return relayDriverPropose(Object.values(seen)).map(r=>({s:'rdrivers',put:{id:r.id,name:r.name,truck:'',pcs:r.pcs||'',how:r.pcs?'auto':r.how,sig:r.sig||'',by:S.demoBy,at,from:'transactions'}}));}
function relayDriverReview(){const L=Object.values(RDRV).map(r=>({id:String(r.id),name:r.name||'',truck:r.truck||'',pcs:r.pcs||'',how:r.pcs?(r.how==='auto'?'auto':'manual'):(r.how||'none'),sig:r.sig||'',cand:[]}));
  resetIM('file');IM.source='Relay';IM.kind='rdrivers';IM.file={name:'Saved Relay driver links'};IM.rd=L;IM.step='rdrivers';drawImport();}
function relayNote(){const m=IM.relay,ns=Object.entries(m.notSettled).map(([k,v])=>v+' '+k).join(', '),ok=IM.res.ok,chk=IM.res.counts.existing?null:sum(ok,o=>o.rec.netC);
  return `<p class="inline-muted"><b>Relay export recognised automatically</b> – no columns to map. ${m.settled} ${m.lineFile?'':'settled '}transaction${m.settled===1?'':'s'} → ${m.lines} product line${m.lines===1?'':'s'} (each product of a transaction is its own line; the transaction total is not added again).`+
    (ns?` <span class="amber">${esc(ns)} transaction(s) are not settled and are left out.</span>`:'')+(m.dupIds?` <span class="amber">${m.dupIds} repeated ${m.lineFile?'identical line(s)':'transaction ID(s)'} in the file ignored.</span>`:'')+(m.sameProd?` ${m.sameProd} line(s) are a second line of the same product under one transaction ID; each is kept as its own line.`:'')+
    ` Transaction totals on the file: <b>${usdC(m.billedC)}</b>`+(chk==null?'':chk===m.billedC?' <span class="green">✓ equal to the lines below</span>':` <span class="red">≠ lines ${usdC(chk)}</span>`)+'.'+
    (m.mismatch.length?` <span class="amber">${m.mismatch.length} transaction(s) have a total that differs from their products + fee; the difference is kept as its own line.</span>`:'')+
    (m.lineFile?' Reporting date = the transaction date on the report.':` Reporting date = Relay work date (the day at the fuel station). ${m.etShift?m.etShift+' transaction(s) fall on the next or previous day in Eastern time'+(m.etWeekShift?', '+m.etWeekShift+' of them in a different week':', none in a different week')+'; the original time stamp is kept on every line.':'The original time stamp is kept on every line.'}`)+'</p>';}
/* State Mileage tab when there are no state records: say why, and show what PCS does have (odometer readings) */
function stateEmpty(d){const M=stMonths().filter(m=>m.monthly),pt=stPartial(S.p),wk=days(S.p)<28;
  if(pt.length)return `<div class="empty" id="fa9-stWhy" style="text-align:left"><p><b>State mileage is on file per calendar month.</b> ${wk?'A week':'Part of a month'} cannot be shown by state: the file gives one figure per truck, state and month, and PCS does not estimate or divide it.</p><p>Choose a whole month above${M.length>1?', or several whole months':''}.</p></div>`;
  return `<div class="empty" id="fa9-stWhy" style="text-align:left"><p><b>No miles-by-state records for ${label(S.p)}.</b> ${M.length?'On file: '+esc(M.map(m=>ymName(m.ym)).join(', '))+'.':'State miles come only from an imported state-mileage file.'} They are shown on this tab and are not used for the Report miles.</p></div>`;}

/* ============================ 1.0.980 ============================
   One rule: every purchase is stored once with its own date and time in US Eastern; a week is Monday–Sunday Eastern;
   every figure on the Report is summed live from the purchases and miles inside the selected dates.
   This layer adds: the yellow band, the condition picker, automatic import, "not in PCS" underlines, the A4 print preview. */
const notOurs=x=>!x.vehicleId&&!!MARKS['X|'+normUnit(x.unitRaw)];
const pKey=x=>x.vehicleId||(normUnit(x.unitRaw)?'U:'+normUnit(x.unitRaw):'UNMAPPED');
const X980=()=>window.FA980||null;
const EN='<span class="mut">–</span>';
const nameTokA=s=>String(s||'').toLowerCase().replace(/[^a-z ]/g,' ').split(/\s+/).filter(Boolean);
let DRVIX=null;
const drvKnown=name=>{const a=nameTokA(name);if(!a.length)return true;{const k=a.slice().sort().join(' ');if(MARKS['I|'+k]||MARKS['N|'+k])return true;}
  if(!DRVIX){const P=HOST.drivers();DRVIX=P.flatMap(p=>[nameTokA([p.first,p.last].join(' ')),nameTokA(p.name)]).filter(t=>t.length);DRVIX.n=P.length;}
  if(!DRVIX.n)return true;
  return DRVIX.some(b=>{const s=a.length<=b.length?a:b,l=s===a?b:a;return s.length>=Math.min(2,l.length)&&s.every(t=>l.includes(t));});};
const drvUnknown=L=>[...new Set(L.filter(x=>x.driver&&!(x.drvId&&RDRV[x.drvId]&&RDRV[x.drvId].pcs)&&!drvKnown(x.driver)).map(x=>x.driver))];
const NIPT='Not in PCS · double-click to add';
const nipU=x=>x.vehicleId||!normUnit(x.unitRaw)?esc(x.unitRaw):`<span class="v980-nip" data-nip="truck" data-v="${esc(normUnit(x.unitRaw))}" title="${NIPT}">${esc(x.unitRaw)}</span>`;
const nipD=(nm,unit)=>!nm?EN:drvKnown(nm)?esc(nm):`<span class="v980-nip" data-nip="driver" data-v="${esc(nm)}" data-u="${esc(unit||'')}" title="${NIPT}">${esc(nm)}</span>`;

/* ---- condition: picked by the app, changeable by a person; the manual choice is saved with the company fuel data ---- */
const CONDS=['Normal','Need to check','Inactive'], CCLS={'Normal':'c-ok','Need to check':'c-chk','Inactive':'c-in','No data':'c-nd'};
const rowAct=r=>r.L.length>0||r.m.length>0||r.S.length>0||r.mi>0;
/* 1.1.3: a truck with no purchase and no miles record in the period is "No data", not "Normal" */
const condAuto=r=>(!r.v&&r.unitLevel&&r.L.length)?'Need to check':!rowAct(r)?((r.v&&!r.v.active)?'Inactive':'No data'):(r.status==='OK'||r.status==='Explained')?'Normal':r.status==='No data'?'No data':'Need to check';
/* 1.0.993: the Condition is a saved value of the truck (the same in every period). Imports never change it; only a person does.
   A truck that has no saved value yet shows what the earlier rule gave and gets exactly that saved once. */
const condKeyOld=r=>'K|'+explKey(r.key,S.p);
const condKey=r=>'KT|'+r.key;
/* 1.1.3 – three separate things:
   · the truck's activity (PCS truck list, or "Inactive" set here by a person: kept for the truck until a person changes it);
   · the audit condition, calculated for the period on screen and never saved;
   · a person's decision: "Normal" / "Need to check" belongs to the period it was made for ('K|truck|period', with the
     findings it covered). A decision saved for the whole truck by 1.0.993–1.1.2 covers the periods that had started
     when it was saved; later periods are calculated again. Conditions saved by the app itself (no name) are not used.
   Nothing saved earlier is changed or removed by reading it. */
const fcodes=r=>[...new Set(r.active.map(f=>f.code))].sort();
function condInfo(r){if(r.notOurs)return {c:'Normal',src:'notours'};
  const a=condAuto(r),pm=MARKS[condKeyOld(r)],tm=MARKS[condKey(r)];
  if(pm&&CONDS.includes(pm.c)&&!pm.first){
    if(pm.c==='Normal'&&Array.isArray(pm.f)&&a==='Need to check'){const nw=fcodes(r).filter(c=>!pm.f.includes(c));if(nw.length)return {c:'Need to check',src:'new',m:pm};}
    return {c:pm.c,src:'period',m:pm};}
  if(tm&&tm.by&&CONDS.includes(tm.c)){
    if(tm.c==='Inactive')return rowAct(r)?{c:'Need to check',src:'inactiveActive',m:tm}:{c:'Inactive',src:'truck',m:tm};
    if(tm.c==='Need to check')return {c:tm.c,src:'truck',m:tm};
    if(S.p.start<=String(tm.at||'').slice(0,10))return {c:'Normal',src:'truck',m:tm};
    return a==='Need to check'?{c:a,src:'later',m:tm}:{c:a,src:'auto'};}
  return {c:a,src:'auto'};}
const condOf=r=>condInfo(r).c;
const whoWhen=m=>(m&&m.by?m.by+' · ':'')+(m&&m.at?String(m.at).slice(0,10):'');
const condTip=r=>{const i=r.ci||condInfo(r);return i.src==='period'?'Set by '+whoWhen(i.m)+' for this period':i.src==='truck'?'Set by '+whoWhen(i.m)+(i.m.c==='Normal'?' – applies to the periods up to that day':' – stays until someone changes it'):i.src==='new'?'Marked Normal by '+whoWhen(i.m)+'. A new finding appeared after that.':i.src==='later'?'Calculated for this period. (Marked Normal by '+whoWhen(i.m)+' for earlier periods.)':i.src==='inactiveActive'?'Marked Inactive by '+whoWhen(i.m)+', but it has purchases or miles in this period':'Calculated for this period from its purchases and miles';};
/* what has to be saved when a person picks a condition (c = null: back to the calculation) */
function condOps(r,c,at){const ops=[],pid=condKeyOld(r),tid=condKey(r),pm=MARKS[pid],tm=MARKS[tid],man=tm&&tm.by,put=(id,v)=>ops.push({id,v,prev:MARKS[id]==null?null:MARKS[id]});
  if(c==null){if(pm)put(pid,null);if(man)put(tid,null);return ops;}
  if(c==='Inactive'){put(tid,{c,by:S.demoBy,at});if(pm)put(pid,null);return ops;}
  put(pid,{c,by:S.demoBy,at,f:fcodes(r)});if(man&&tm.c!=='Normal')put(tid,null);return ops;}
let v993t=0,v993busy=false;
function v993freeze(){return;   /* 1.1.3: a calculated condition is not saved – opening a report writes nothing */
  if(!PERM.write)return;clearTimeout(v993t);
  v993t=setTimeout(async()=>{try{if(v993busy||!__d||IM.busy||S.tab!=='report'||!(HOST.cloudLive&&HOST.cloudLive()))return;const R=__d.rows.filter(r=>r.key&&!r.notOurs&&!MARKS[condKey(r)]);
    if(!R.length)return;const at=nowIso(),put=R.map(r=>({id:condKey(r),v:{c:condOf(r),at,first:1}}));v993busy=true;
    await Store.commit(put.map(x=>({s:'marks',put:x})),{action:'fuel condition saved per truck',trucks:put.length,period:S.p});put.forEach(x=>{MARKS[x.id]=x.v;});}catch(e){}v993busy=false;},4000);}
async function setMark(id,v,log){await Store.commit([{s:'marks',put:{id,v}}],log);if(v==null)delete MARKS[id];else MARKS[id]=v;}

/* ---- the yellow band: eight figures, all summed from the purchases and miles of the period ---- */
function band(d){const z=d.dz,g=z.gK/1000,has=d.lines.length>0||d.slines.length>0;
  return {has,miles:d.mileTrucks?d.miles:null,retail:has?z.retailC:null,disc:has?z.discC:null,paid:has&&z.cnt?z.netC:null,billed:has?d.spendC:null,ppg:has&&g>0?z.netC/100/g:null,gal:has&&z.gK>0?z.gK:null,dpg:has&&g>0&&z.discC!=null?z.discC/100/g:null,pct:has&&z.retailC>0&&z.discC!=null?z.discC/z.retailC*100:null};}
const BAND=[['miles','Miles driven','',v=>miT(v),1,'Miles of the trucks that have a miles record in the period, from the uploaded miles files.'],['retail','Diesel before discount','',v=>usdC(v),-1,'Diesel at the pump price, before the card discount. All cards.'],['disc','Total saved','green',v=>usdC(v),1,'Card discount on diesel: diesel before discount − diesel cost. Diesel only.'],
  ['paid','Diesel cost','blue',v=>usdC(v),-1,'What was billed for diesel (before discount − discount). DEF and other expenses are not in this figure; they are in Total billed.'],['ppg','Diesel price / gal','',v=>'$'+n(v,2),-1,'Diesel cost ÷ diesel gallons. Diesel only.'],['gal','Diesel gallons','',v=>n(v/1000,2),0,'Diesel gallons. DEF is never counted in the gallons used for MPG.'],
  ['dpg','Saved / gal','green',v=>'$'+n(v,2),1,'Total saved ÷ diesel gallons. Diesel only.'],['pct','Diesel savings %','',v=>n(v,2)+'%',1,'Total saved ÷ diesel before discount × 100.']];
/* 1.1.6: the screen shows nine figures; the printed report keeps the eight of BAND */
const BANDS=[...BAND.slice(0,4),['billed','Total billed','',v=>usdC(v),0,'Everything the cards billed in this period: diesel + DEF + other products and fees. The figure to match against the card statement.'],...BAND.slice(4)];
/* 1.1.8: the screen shows six figures in one row; Diesel before discount, Diesel cost and Diesel savings % are in Details.
   Nothing is calculated differently: every figure is the one band() already gave. */
const HEAD118=['miles','billed','disc','gal','ppg','dpg'],HIC118={miles:'road',billed:'card',disc:'leaf',gal:'pump',ppg:'tag',dpg:'leaf'},HGOOD118={miles:0,billed:0,disc:1,gal:0,ppg:-1,dpg:1};
/* the trucks that have a miles record, by truck number, in the two periods that are compared */
/* 1.1.9: the billed total split so that every line is in exactly one category (nothing counted twice, nothing left out) */
function cat119(d){const L=d.lines,nc=L.filter(x=>!x.credit),sp=f=>sum(nc.filter(f),x=>x.netC),K=['Diesel','DEF','Reefer','Fee'];
  const c={diesel:sp(x=>x.product==='Diesel')+sum(d.slines,x=>x.netC),def:sp(x=>x.product==='DEF'),reefer:sp(x=>x.product==='Reefer'),fees:sp(x=>x.product==='Fee'),other:sp(x=>!K.includes(x.product)),credits:sum(L.filter(x=>x.credit),x=>x.netC)};
  c.sum=c.diesel+c.def+c.reefer+c.fees+c.other+c.credits;c.ok=c.sum===d.spendC;return c;}
function sets118(d,c){const A=new Set(d.rows.filter(r=>r.mi!=null).map(r=>r.key)),Bs=new Set(c.rows.filter(r=>r.mi!=null).map(r=>r.key));let both=0,onlyA=0,onlyB=0;A.forEach(k=>{if(Bs.has(k))both++;else onlyA++;});Bs.forEach(k=>{if(!A.has(k))onlyB++;});return {both,onlyA,onlyB,diff:onlyA+onlyB>0};}
function star118(st,lab,print){if(!st||!st.diff)return '';const w=String(lab||'').replace(/^vs /,'');
  return print?'<i class="v118-star">*</i>':`<i class="v118-star" tabindex="0" title="${esc('Not the same trucks in both periods.\n'+st.both+' truck'+(st.both===1?'':'s')+' reported miles in both · '+st.onlyA+' only in this period · '+st.onlyB+' only in '+(w||'the other period')+'.\nThe totals are shown as recorded and are not adjusted.')}">*</i>`;}
function head118(d,B){const K=finCmp();let c=null;if(B.has&&K.ok){const dc=derive(K.cp);if(dc.hasData)c=dc;}
  const Bc=c?band(c):null,st=c?sets118(d,c):null,z=d.dz,L=d.lines,def=sum(L.filter(x=>!x.credit&&x.product==='DEF'),x=>x.netC),tot=d.spendC,fees=tot-cat119(d).diesel-def;
  const P=d.providers.filter(x=>x.gK>0).map(x=>({k:x.k,off:x.discC!=null&&x.gDiscK>0?x.discC/(x.gDiscK/1000):null})).sort((a,b)=>(b.k==='Relay')-(a.k==='Relay')||(b.off||0)-(a.off||0));
  const sub={};
  if(Bc&&B.miles!=null&&Bc.miles!=null){const dm=B.miles-Bc.miles;sub.miles=(Math.abs(dm)<0.05?'same':(dm>0?'↑ ':'↓ ')+n(Math.abs(dm),0))+' '+esc(K.lab)+star118(st,K.lab);}
  if(B.has)sub.billed='Diesel '+wd(cat119(d).diesel)+' · DEF '+wd(def)+' · Other '+wd(fees);
  if(B.pct!=null)sub.disc=n(B.pct,2)+'% diesel savings';
  if(Bc&&B.ppg!=null&&Bc.ppg!=null){const dc=Math.round(Math.abs(B.ppg-Bc.ppg)*100);sub.ppg=dc<1?'same price '+esc(K.lab):`<em class="${B.ppg<Bc.ppg?'g':'a'}">${B.ppg<Bc.ppg?'↓':'↑'} ${dc}¢</em> ${esc(K.lab)}`;}
  if(B.dpg!=null&&P.length)sub.dpg=P.length===1?esc(P[0].k)+' discount':P.slice(0,2).map(x=>esc(x.k)+' '+(x.off==null?'–':Math.round(x.off)+'¢')).join(' · ');
  return {K,c,Bc,st,sub,def,fees,tot,P};}
function bandHtml(B,Bc,cmp,d){const H=d?head118(d,B):{sub:{}},anim=S._finAnim;S._finAnim=0;S._head118=H;
  return `<div class="v980-bw v118-bw"><div class="v118-band" id="fa9-band">${HEAD118.map(k=>{const [,l,cls,f,,tip]=BANDS.find(x=>x[0]===k),v=B[k],o=Bc?Bc[k]:null,good=HGOOD118[k];let dl='';
    if(cmp){if(v!=null&&o!=null&&o!==0){const ch=(v-o)/Math.abs(o)*100,up=ch>0,flat=Math.abs(ch)<0.005;dl=`<i class="dl ${flat||!good?'':(up?good>0:good<0)?'g':'a'}">${flat?'=':(up?'▲':'▼')+' '+n(Math.abs(ch),1)+'%'}</i>`;}else dl='<i class="dl">–</i>';}
    return `<div class="bc" data-b="${k}" title="${esc(tip)}"><label>${ico(HIC118[k])}${l}</label><b class="${cls}">${v==null?'–':f(v)}</b>${cmp?dl.replace('</i>',(k==='miles'&&H.st?star118(H.st,H.K.lab):'')+'</i>'):`<small>${H.sub[k]||'&nbsp;'}</small>`}</div>`;}).join('')}<button class="v118-dt${S.fin?' on':''}" id="fa9-finTog" title="${S.fin?'Hide the details':'Show the billed breakdown, the diesel savings and the comparison'}" aria-expanded="${S.fin?'true':'false'}">Details${ico('chev')}</button></div>${S.fin&&d?det118(d,B,H,false,anim):''}</div>`;}
/* Details: one band under the six figures. The same numbers as before, each shown once. */
function det118(d,B,H,print,anim){if(!B.has)return `<div class="v118-det" id="fa9-fin"><div class="none">No fuel purchases in this period.</div></div>`;
  const z=d.dz,tot=H.tot,pc=x=>tot>0?' · '+n(x/tot*100,2)+'%':'',sh=B.retail>0&&B.disc!=null?Math.max(0,Math.min(100,(B.retail-B.disc)/B.retail*100)):100,T=(c,cls)=>`<b${cls?` class="${cls}"`:''}>${ct(c)}</b>`;
  const K9=cat119(d),it9=(l,v,always,cls)=>(always||v)?`<span${cls?` class="${cls}"`:''}>${l} ${T(v,cls)}${v>0?pc(v):''}</span>`:'';
  let h=`<div class="blk" id="fa9-cat119" data-ok="${K9.ok?1:0}"><h5>Billed breakdown</h5><div class="ln">${it9('Diesel',K9.diesel,1)}${it9('DEF',K9.def,1)}${it9('Reefer',K9.reefer)}${it9('Fees',K9.fees,1)}${it9('Other charges',K9.other)}${it9('Refunds and credits',K9.credits,0,'green')}</div>${K9.ok?'':`<div class="amber">The categories do not add up to Total billed (${ct(K9.sum)} against ${ct(d.spendC)}).</div>`}</div>`;
  h+=`<div class="blk"><h5>Diesel savings</h5><div class="ln"><span>Before discount ${B.retail==null?'–':T(B.retail)}</span><span>Diesel cost ${B.paid==null?'–':T(B.paid,'blue')}</span><span class="green">Saved ${B.pct==null?'–':n(B.pct,2)+'%'}</span></div><div class="bar"><i class="p" style="width:${sh.toFixed(2)}%"></i><i class="s" style="width:${(100-sh).toFixed(2)}%"></i></div></div>`;
  if(H.c){const c=H.c,Bc=H.Bc,dB=tot-c.spendC,sg=v=>(v>0?'+':v<0?'−':''),it=[];
    it.push(`<span>Total billed <b>${sg(dB)}${wd(Math.abs(dB)).replace('−','')}</b></span>`);
    if(B.miles!=null&&Bc.miles!=null){const dm=B.miles-Bc.miles;it.push(`<span>Miles <b>${sg(dm)}${n(Math.abs(dm),0)}</b>${star118(H.st,H.K.lab,print)}</span>`);}
    if(B.ppg!=null&&Bc.ppg!=null){const dc=Math.round((B.ppg-Bc.ppg)*100);it.push(`<span>Price <b class="${dc<0?'green':dc>0?'amber':''}">${sg(dc)}${Math.abs(dc)}¢</b> / gal</span>`);}
    h+=`<div class="blk"><h5>Compared to ${esc(String(H.K.lab).replace(/^vs /,''))}</h5><div class="ln">${it.join('')}</div></div>`;}
  const R=d.rows.filter(r=>r.L.length&&condOf(r)==='Need to check'),x=sum(R,r=>(r.costC||0)+(r.otherC||0));let ex='';
  const M9=d.C.matched,nO9=d.rows.filter(r=>r.notOurs&&r.L.length).length,uA9=d.rows.filter(r=>!r.v&&!r.notOurs&&r.L.length).length,rf9=d.lines.some(x=>x.product==='Reefer'),lo9=[d.part119?d.part119+' truck'+(d.part119===1?'':'s')+' with partial miles':'',nO9?'Not ours':'',uA9?'Unassigned / not matched':'',rf9?'reefer gallons':''].filter(Boolean);
  const fl9=`<div class="fl119" id="fa9-fl119"><h5>Fleet efficiency · ${M9.n} truck${M9.n===1?'':'s'} with complete miles and diesel${print||!M9.n?'':` <button class="lk" id="fa9-flChip" title="${S.only?'Show all trucks again':'Show only these trucks'}">${S.only?'show all trucks':'which trucks?'}</button>`}</h5><div class="ln">${M9.n?`<span title="Total miles ÷ total diesel gallons of these trucks. Not an average of the trucks' MPG.">MPG <b>${n(d.mpgAll,2)}</b> <i>miles ÷ diesel gallons, summed</i></span><span>Diesel $ / mi <b>${usd3(d.cpmAll)}</b></span><span title="The same definition as the $/mi column of the table.">All-in $ / mi <b>${usd3(d.cpmAllIn)}</b> <i>diesel + DEF + fees</i></span>`:'<span class="mut">No truck has both complete miles and diesel in this period.</span>'}${lo9.length?`<span class="mut">Left out: ${lo9.join(' · ')}</span>`:''}</div></div>`;
  if(H.P.length>1)ex+=`<span class="x">${ico('card')}${H.P.map(q=>esc(q.k)+' '+(q.off==null?'–':Math.round(q.off)+'¢ off / gal')).join(' · ')}</span>`;
  if(R.length)ex+=print?`<span class="x">${ico('warn')}${R.length} truck${R.length===1?'':'s'} to check · ${wd(x)} billed</span>`:`<button class="x" id="fa9-finChk" title="Show these trucks">${ico('warn')}${R.length} truck${R.length===1?'':'s'} to check · ${wd(x)} billed on these trucks</button>`;
  if(Math.abs(z.difC||0)>=100)ex+=`<span class="x mut">Reconciliation difference ${ct(z.difC)} · what the card billed minus (before discount − discount + fees), diesel lines</span>`;
  return `<div class="v118-det${anim?' anim':''}" id="fa9-fin"><div class="row3">${h}</div>${fl9}${ex?`<div class="xr">${ex}</div>`:''}</div>`;}
const usd3=v=>v==null?'–':'$'+Number(v).toFixed(3);
/* idle = nothing bought and a miles record of exactly 0. A truck with fuel, with any miles, without a miles record,
   or with something a person wrote for the period is never idle. */
const idle118=r=>!!(r.unitLevel&&!r.L.length&&!r.S.some(x=>x.fuel)&&!(r.gK>0)&&!((r.costC||0)+(r.otherC||0))&&r.mi===0&&!r.ex&&!r.note&&!r.rcond&&(r.cond||(r.ci&&r.ci.c))!=='Need to check');
const vis118=r=>!!(S.idle||S.q||S.only||!idle118(r));
const lastIn=d=>d.lines.map(x=>x.ts).sort().pop()||'';
const tsNice=ts=>ts?md(ts.slice(0,10))+(ts.length>10?', '+(()=>{const h=+ts.slice(11,13),m=ts.slice(14,16);return ((h+11)%12+1)+':'+m+' '+(h<12?'AM':'PM');})():''):'';
function wipNote(d){const t=todayRT(),p=S.p,newest=PURCHASES.filter(x=>live(x)&&!x.live).map(x=>x.date).sort().pop()||'';
  if(!d.lines.length)return '';const open=p.end>=t||!(newest>p.end);
  return open?`<div class="v980-wip" id="fa9-wip">${S.mode==='week'?'Week':'Period'} in progress — last purchase imported: ${esc(tsNice(lastIn(d)))} Eastern</div>`:'';}

const pKey116=()=>S.mode+'|'+S.p.start+'|'+S.p.end;
const emptyOn116=d=>!d.hasData&&!S.q&&S.filter==='all'&&!S.only&&S.showEmpty!==pKey116();
function latest116(){let m='';for(const x of PURCHASES){if(!x.void&&x.date>m)m=x.date;}for(const x of MILEAGE){if(x.day&&!x.void&&x.date>m)m=x.date;}return m;}
function emptyHtml116(d){const PW=S.mode==='week'?'week':S.mode==='month'?'month':'period',L=latest116(),lp=L?weekOf(L):null,here=lp&&lp.start===S.p.start&&lp.end===S.p.end;
  return `<div class="v116-empty" id="fa9-empty"><b>Nothing imported for ${esc(label(S.p))}</b><span>No fuel purchases and no miles are on file for this ${PW}.</span><div class="v116-er"><button class="primary" id="fa9-bandImport" ${PERM.write?'':'disabled'}>Import a file</button>${lp&&!here?`<button id="fa9-emLatest" data-d="${esc(L)}">Go to latest data · ${esc(label(lp))}</button>`:''}<button id="fa9-emList">Show truck list</button></div></div>`;}
ROOT.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(!b)return;const id=fid(b);
  if(id==='emLatest'){S.mode='week';S.p=weekOf(b.dataset.d);render();return;}
  if(id==='emList'){S.showEmpty=pKey116();render();return;}});
function renderReport(d,c,cp,cOK){
  const z=d.dz,dif=z.difC,B=band(d),same=cp&&days(cp)===days(S.p),Bc=cOK&&same?band(c):null;
  let h=bandHtml(B,Bc,!!cp,d);
  const E116=emptyOn116(d);
  if(!B.has&&!E116)h+=`<div class="v980-none" id="fa9-none"><span>No fuel purchases imported for this period</span><button id="fa9-bandImport" ${PERM.write?'':'disabled'}>Import</button></div>`;
  $('filters').innerHTML='';
  const prev=new Map(cOK?c.rows.map(r=>[r.key,r]):[]);
  d.rows.forEach(r=>{const o=prev.get(r.key);r.delta=(r.mpg!=null&&o&&o.mpg!=null)?r.mpg-o.mpg:null;r.ci=condInfo(r);r.cond=r.ci.c;r.manual=r.ci.src==='period'||r.ci.src==='truck';r.priority=({'Need to check':0,'Normal':1,'No data':2,'Inactive':3})[r.cond];
    r.nip=!r.v&&r.unitLevel&&r.L.length>0;r.fuelC=(r.costC==null&&!r.L.length)?null:(r.costC||0)+(r.otherC||0);r.cpmF=r.cpmA;   /* 1.1.9: the table's $/mi = diesel + DEF + fees ÷ miles, the same definition as the fleet figure */r.gSort=r.gK>0?r.gK:null;});
  v993freeze();
  {const nI=d.rows.filter(idle118).length;S._idleN=nI;h+=chipsHtml(d,nI);$('top').innerHTML=h;
   if(S._finGrow){S._finGrow=0;const el=$('fin');if(el&&el.classList.contains('anim')){const hh=el.scrollHeight;el.style.height='0px';el.getBoundingClientRect();el.style.height=hh+'px';const done=()=>{el.style.height='';el.classList.remove('anim');};el.addEventListener('transitionend',done,{once:true});setTimeout(done,260);}}}
  const WIPD=wip(S.p),FC113=cov(S.p),FZ113=FC113.byFile&&FC113.prov.length>0&&FC113.prov.every(x=>x.all);if(S.only&&S.only.p!==S.p.start+S.p.end)S.only=null;
  const rows=d.rows.filter(r=>(r.unit+' '+r.driver).toLowerCase().includes(S.q)&&v7match(r)&&(!S.only||S.only.keys.has(r.key))&&vis118(r)).sort((a,b)=>{
    const k=S.sort; if(k==='priority') return (a.priority-b.priority)*S.dir||a.unit.localeCompare(b.unit,undefined,{numeric:true});
    const x=a[k],y=b[k]; if(x==null||x==='')return (y==null||y==='')?0:1; if(y==null||y==='')return -1;
    return (typeof x==='number'?x-y:String(x).localeCompare(String(y),undefined,{numeric:true}))*S.dir;});
  const cols=[['unit','Unit','84px'],['driver','Driver',ROOT.clientWidth<900?'126px':'168px'],['mi','Miles','80px',1],['fuelC','Total billed','112px',1,'Everything billed on the card for this truck: diesel + DEF + other · click a value to see the purchases'],['gSort','Gallons','88px',1,'Diesel gallons'],['cpmF','$/mi','64px',1,'Total billed (diesel + DEF + other) ÷ miles. Diesel only is in the truck window.'],['mpg','MPG',(wip(S.p)?'100px':'62px'),1,'Miles ÷ diesel gallons · click a value for history'],
    ...(cp?[['delta','Δ MPG','66px',1,'Change vs '+label(cp)]]:[]),['priority','Condition','138px'],['finding','Audit Finding','210px'],['rcond','Report Cond.','110px',0,'Condition as written on the weekly report'],['note','Report Note','',0,'Note as written on the weekly report']];
  $('gridwrap').innerHTML=`<table class="grid v980-grid" id="fa9-grid">${th(cols)}<tbody>${rows.map(r=>{
    const out=r.mpg!=null&&(r.mpg<RULES.mpgMin||r.mpg>RULES.mpgMax), full=r.findings.map(f=>f.text).join(' · ')||r.finding, unk=new Set(drvUnknown(r.L));
    const drv=r.cond==='Inactive'&&!rowAct(r)?`<td class="v982-ina" title="${esc(r.driver)}">Inactive</td>`:`<td class="v986-dn" title="${esc(r.driver)}">${r.drivers.length?r.drivers.map(nm=>unk.has(nm)?nipD(nm,r.unit):esc(nm)).join(', '):(esc(r.driver)||(r.v&&PERM.write?`<button class="v982-adrv" data-adrv="${esc(r.unit)}" title="Choose or add the driver of this truck">+ driver</button>`:EN))}</td>`;
    return `<tr data-row="${esc(r.key)}" tabindex="0" class="${S.sel===r.key||(S.child&&S.child.type==='truck'&&S.child.key===r.key)?'f9sel':''}"><td class="strong">${r.nip?`<span class="v980-nip" data-nip="truck" data-v="${esc(r.unit)}" title="${NIPT}">${esc(r.unit)}</span>`:esc(r.unit)}</td>${drv}`+
      `<td class="num" title="${r.m.length?'Miles file: '+r.m.length+' of '+r.pDays+' day'+(r.pDays===1?'':'s'):'No miles record for this truck in this period (not the same as 0 miles)'}">${r.mi==null?EN:miF(r.mi)}${r.mPart?`<small class="v119-pt">${r.mDays} of ${r.pDays} days</small>`:''}</td><td class="num" title="${r.L.length?'Diesel '+usdC(r.costC||0)+' · DEF and other '+usdC(r.otherC||0):''}"><span class="f9lk" data-go="pur">${r.fuelC==null?(FZ113&&r.unitLevel?'<span class="mut" title="The card files cover every day of this period and have no purchase for this truck">$0.00</span>':EN):usdC(r.fuelC)}</span></td><td class="num">${r.gK>0?gal(r.gK):(FZ113&&r.unitLevel?'<span class="mut" title="The card files cover every day of this period and have no diesel for this truck">0</span>':EN)}</td><td class="num${!WIPD&&!r.mPart&&r.cpmF>RULES.costPerMileMax?' red':''}">${r.cpmF==null?EN:r.mPart?`<span class="v119-part" title="Miles are recorded on ${r.mDays} of the ${r.pDays} uploaded days, so $/mi is not reliable. From the recorded days only: ${usd(r.cpmF)}">partial</span>`:usd(r.cpmF)}</td><td class="num${WIPD?' v982-sofar':out?' v980-mpg':''}"${WIPD&&r.mpg!=null?' title="The period is not finished or its fuel is not fully imported yet, so this MPG is not final."':''}><span class="f9lk" data-go="hist">${r.mpg==null?EN:r.mPart?`<span class="v119-part" title="Miles are recorded on ${r.mDays} of the ${r.pDays} uploaded days, so MPG is not reliable. From the recorded days only: ${n(r.mpg,2)}">partial</span>`:n(r.mpg,2)+(WIPD?'<small>so far</small>':'')}</span></td>`+
      (cp?`<td class="num mut">${r.delta==null?EN:(r.delta>=0?'+':'−')+n(Math.abs(r.delta),2)}</td>`:'')+
      `<td class="v980-cc">${condBtn(r)}</td><td title="${esc(full)}">${r.key==='UNMAPPED'?`${r.L.length} purchase${r.L.length===1?'':'s'} without a truck number`+(PERM.write?` · <button class="lk v119-asg" id="fa9-asgBtn">Assign truck…</button>`:''):r.notOurs?'<span class="mut">In Total billed · not in fleet MPG or $/mi</span>':(full?'<span class="f9lk" data-go="inv">':'')+(v7finding(r)||EN)+(full?'</span>':'')}</td><td class="mut" title="${esc(r.rcond)}">${esc(r.rcond)}</td><td title="${esc(r.note)}">${esc(r.note)}</td></tr>`;}).join('')||`<tr><td colspan="${cols.length}" class="empty">${d.hasData?'No trucks match.':'No purchases or mileage recorded for '+label(S.p)+'.'}</td></tr>`}</tbody></table>`;
  S._rows=rows;S._band=B;
  if(E116)$('gridwrap').innerHTML=emptyHtml116(d);
  const cn=c=>d.rows.filter(r=>r.cond===c&&(S.idle||!idle118(r))).length,hid118=S.idle?0:(S._idleN||0);
  $('foot').textContent=`${rows.length===d.rows.length?d.rows.length:rows.length+' of '+d.rows.length} trucks · ${cn('Need to check')} need to check · ${cn('Normal')} normal${cn('No data')?' · '+cn('No data')+' no data':''} · ${cn('Inactive')} inactive${hid118?' · '+hid118+' idle hidden':''}`+(()=>{const pv=[...new Set(d.lines.map(x=>x.provider))].sort();return pv.length?' · cards: '+pv.join(' + '):'';})();$('foot').dataset.more=`All products recorded ${usdC(d.spendC).replace(/<[^>]+>/g,'')}`+(d.notListed?` · ${d.notListed} unit(s) not in truck list`:'');
}

/* ---- everything drawn on top of the three tabs: import result line, Undo last import, "not ours" lines ---- */
const lastBatch=()=>BATCHES.filter(b=>!b.undone).slice(-1)[0]||null;
function decor(){
  if(S.tab==='purchases'){const b=lastBatch(),f=$('filters');
    if(f&&b&&PERM.write)f.insertAdjacentHTML('beforeend',`<button id="fa9-undoLast" title="${esc('Removes everything the last upload added: '+(b.name||'manual entry')+' · '+String(b.at||'').slice(0,16).replace('T',' '))}">Undo last import</button>`);
}
}
{const base=render;render=function(){DRVIX=null;titleTint();base();try{decor();}catch(e){console.error(e);}};}
{const t=setInterval(titleTint,900);CLEAN.push(()=>clearInterval(t));}
{const base=renderPurchases;renderPurchases=function(d){base({...d,lines:d.lines.concat(d.gone)});};}

/* ============================ 1.0.994 ============================
   Report miles come only from uploaded "Truck Mileage" files (a Vehicle column, one column per day, a Total column).
   One record per truck and day, kept in one list per week ('mdy<Monday>'). A newer file replaces the figure of the same
   truck and day (the old value stays in the record's history); figures of two files are never added together.
   The Fuel window reads no odometer and asks Samsara nothing. State-mileage files feed the State Mileage tab only. */
const r1=x=>Math.round(x*10)/10;
const dayKey=x=>normUnit(x.unitRaw)+'|'+x.date;   /* one figure per vehicle number and day */
let COVD=null;
/* every day that has an uploaded miles figure (any truck) */
const covDays=()=>{if(!COVD){COVD=new Set();for(const x of MILEAGE){if(x.day&&!x.void)COVD.add(x.date);}}return COVD;};
function cov(p){const t=todayRT(),C=covDays();let mLast='',all=true,any=false;for(let d=p.start;d<=p.end;d=plus(d,1)){if(C.has(d)){mLast=d;any=true;}else all=false;}
  let nw='';for(const x of PURCHASES){if(!x.void&&!x.live&&x.date>nw)nw=x.date;}
  /* 1.1.3: fuel coverage comes from the date range of each imported file (per card provider). A hole of more than two
     days between two files of a provider is shown as not imported. Lines that came without a file range (typed by hand)
     count by their own dates, as before. */
  const SC=fuelScope(),prov=Object.keys(SC).sort().map(k=>{const R=SC[k];let last='',miss=[];const In=d=>R.some(q=>d>=q.start&&d<=q.end),gapOK=d=>{let a='',b='';R.forEach(q=>{if(q.end<d&&q.end>a)a=q.end;if(q.start>d&&(!b||q.start<b))b=q.start;});return !!a&&!!b&&days({start:a,end:b})-2<=2;};
      for(let d=p.start;d<=p.end;d=plus(d,1)){if(In(d)||gapOK(d))last=d;else miss.push(d);}
      return {k,last,miss,all:!miss.length};});
  if(!prov.length){const fLast=!nw||nw<p.start?'':(nw>p.end?p.end:nw);return {mAny:any,mLast,mAll:all&&p.end<t,fLast,fAll:!!nw&&nw>=p.end&&p.end<t,prov,byFile:false};}
  const fLast=prov.map(x=>x.last).sort().pop()||'';
  return {mAny:any,mLast,mAll:all&&p.end<t,fLast,fAll:prov.every(x=>x.all)&&p.end<t,prov,byFile:true};}
let COVF=null;
function fuelScope(){const o={};BATCHES.forEach(b=>{if(!b||b.undone||b.kind!=='purchases'||!b.range||!b.range.start||!b.range.end)return;(o[b.source||'Other']=o[b.source||'Other']||[]).push(b.range);});return o;}
/* miles coverage of each truck that should have miles: the active trucks of the list and every truck with fuel or miles */
function truckCov(d){const R=d.rows.filter(r=>r.unitLevel&&!r.notOurs&&((r.v&&r.v.active)||r.L.length||r.m.length)),full=R.filter(r=>r.mDays>=r.pDays),part=R.filter(r=>r.mPart),none=R.filter(r=>!r.mDays);
  return {n:R.length,full:full.length,part:part.map(r=>r.unit),none:none.map(r=>r.unit)};}
/* 1.1.3: a truck number whose VIN is no longer the one it had when its records were imported */
function vinChanged(){return VEHICLES.filter(v=>{const m=MARKS['V|'+v.id],x=String(v.vin||'').replace(/\s/g,'').toUpperCase().slice(-8);return m&&m.vin&&x&&m.vin!==x;}).map(v=>({unit:v.unit,since:String(MARKS['V|'+v.id].at||'').slice(0,10)}));}
function vinOps(ids,at){const out=[];[...new Set(ids)].forEach(id=>{const v=VEHICLES.find(v=>v.id===id),x=v?String(v.vin||'').replace(/\s/g,'').toUpperCase().slice(-8):'';if(x&&!MARKS['V|'+id])out.push({s:'marks',put:{id:'V|'+id,v:{vin:x,at}}});});return out;}
const v113c=async(vo,ops,log)=>{const r=await Store.commit(ops,log);vo.forEach(o=>{MARKS[o.put.id]=o.put.v;});return r;};
/* a column heading that is a day: "Nov 30", "Dec 01, 2026", "30 Nov", "11/30", "2026-11-30" */
function v994hd(s){s=String(s??'').trim();let m;
  if((m=/^(?:[A-Za-z]{3,9},?\s+)?([A-Za-z]{3})[a-z]*\.?[ \-\/](\d{1,2})(?:,?[ \-\/](\d{4}))?$/.exec(s))){const mo=MONTHS[m[1].toLowerCase()];return mo&&+m[2]>=1&&+m[2]<=31?{mo,d:+m[2],y:m[3]?+m[3]:0}:null;}
  if((m=/^(\d{1,2})[ \-]([A-Za-z]{3})[a-z]*(?:[ \-,]+(\d{4}))?$/.exec(s))){const mo=MONTHS[m[2].toLowerCase()];return mo&&+m[1]>=1&&+m[1]<=31?{mo,d:+m[1],y:m[3]?+m[3]:0}:null;}
  if((m=/^(\d{4})-(\d\d)-(\d\d)(?:[ T]00:00(?::00)?)?$/.exec(s)))return {mo:+m[2],d:+m[3],y:+m[1]};
  if((m=/^(\d{1,2})\/(\d{1,2})(?:\/(\d{2,4}))?$/.exec(s))&&+m[1]>=1&&+m[1]<=12&&+m[2]>=1&&+m[2]<=31)return {mo:+m[1],d:+m[2],y:m[3]?(+m[3]<100?2000+ +m[3]:+m[3]):0};
  return null;}
/* Is this a "Truck Mileage" sheet? -> {sheet,head,vcol,tcol,days:[{i,date}]} or null. Headings without a year take the
   year in the file name, otherwise the latest year that does not put the last day in the future. */
function milesKind(p,fileName){if(!p||!p.sheets)return null;const VC=/^(vehicle|vehicle name|truck|unit|unit number|truck number|name)$/,TC=/^(total|total miles|total mi|miles total|total distance|total distance mi)$/;
  for(let si=0;si<Math.min(p.sheets.length,6);si++){const rows=p.sheets[si].rows;
    for(let hi=0;hi<Math.min(rows.length,15);hi++){const c=rows[hi].c,H=c.map(normH),vcol=H.findIndex(h=>VC.test(h));if(vcol<0)continue;
      if(H.some(h=>/^(state|st|jurisdiction|state prov|state province)$/.test(h)))continue;
      const tcol=H.findIndex((h,i)=>i!==vcol&&TC.test(h)),D=c.map((x,i)=>({i,h:i===vcol||i===tcol?null:v994hd(x)})).filter(x=>x.h);
      if(D.length<2&&!(D.length===1&&tcol>=0))continue;
      const t=todayRT(),hint=(/(20\d\d)/.exec(String(fileName||''))||[])[1],last=D[D.length-1].h;let y=last.y||(hint?+hint:+t.slice(0,4));
      const mk=(yy,h)=>yy+'-'+p2(h.mo)+'-'+p2(h.d);if(!last.y&&!hint&&mk(y,last)>plus(t,1))y--;
      let prev=null,ok=true;for(let k=D.length-1;k>=0;k--){const h=D[k].h;if(h.y)y=h.y;else if(prev&&h.mo>prev.mo)y--;D[k].date=mk(y,h);prev=h;const dt=new Date(Date.UTC(y,h.mo-1,h.d));if(dt.getUTCDate()!==h.d)ok=false;}
      if(!ok||new Set(D.map(x=>x.date)).size!==D.length)continue;
      return {sheet:si,head:hi,vcol,tcol,days:D.map(x=>({i:x.i,date:x.date}))};}}
  return null;}
/* read the sheet: one entry per vehicle row; the fleet total row is only compared, never imported */
function milesRead(p,K){const rows=p.sheets[K.sheet].rows.slice(K.head+1),by=new Map(),out={trucks:[],bad:[],sumBad:[],merged:0,fleet:null,rowsTotal:0,range:{start:K.days.map(d=>d.date).sort()[0],end:K.days.map(d=>d.date).sort().pop()}};
  rows.forEach(r=>{const name=String(r.c[K.vcol]??'').replace(/\s+/g,' ').trim();if(!name)return;
    const vals=K.days.map(d=>numOrNull(r.c[d.i])),tot=K.tcol>=0?numOrNull(r.c[K.tcol]):{v:null};
    if(/^(fleet|grand|all|report)?\s*(sub)?\s*totals?\b/i.test(name)||/^total\b/i.test(name)){const s=vals.reduce((a,x)=>a+(x.v||0),0);out.fleet=tot.v!=null?tot.v:s;return;}
    if(vals.some(x=>x.bad||x.v<0)){out.bad.push({line:r.n,why:'a day figure is not a number'});return;}
    const unit=v992unit(name,'mileage'),v=vehicleByUnit(unit),key=normUnit(unit),sum=r1(vals.reduce((a,x)=>a+(x.v||0),0));
    out.rowsTotal+=sum;if(tot.v!=null&&Math.abs(sum-tot.v)>0.05*K.days.length+0.051)out.sumBad.push({unit:v?v.unit:unit,days:sum,total:tot.v});
    let e=by.get(key);if(e){out.merged++;e.names.push(name);}else{e={key,unit:v?v.unit:unit,unitRaw:unit,v,names:[name],mi:K.days.map(()=>null)};by.set(key,e);out.trucks.push(e);}
    vals.forEach((x,i)=>{if(x.v!=null)e.mi[i]=r1((e.mi[i]||0)+x.v);});});
  out.rowsTotal=r1(out.rowsTotal);return out;}
/* save one miles file: new days are added, changed days replace the older figure (kept in hist), equal days are left alone */
async function milesCommit(p,K,file,hash){const R=milesRead(p,K),stamp=nowIso(),id='B'+Date.now().toString(36)+Math.floor(Math.random()*1e4),have=new Map();
  MILEAGE.forEach(x=>{if(x.day&&!x.void){const k=dayKey(x),o=have.get(k);if(!o||String(x.at)>String(o.at))have.set(k,x);}});
  const puts=[];let neu=0,upd=0,same=0,total=0;const unm=new Set();
  R.trucks.forEach(e=>{if(!e.v&&!MARKS['X|'+normUnit(e.unitRaw)])unm.add(normUnit(e.unitRaw));
    K.days.forEach((d,i)=>{const mi=e.mi[i];if(mi==null)return;total+=mi;const old=have.get(e.key+'|'+d.date);
      if(old&&old.miles===mi){same++;return;}
      const rec={id:old?old.id:'MD|'+e.key+'|'+d.date,day:1,date:d.date,unitRaw:e.unitRaw,vehicleId:e.v?e.v.id:null,miles:mi,name:e.names.join(' + '),provider:'Truck mileage file',batch:id,batchName:file.name,by:S.demoBy,at:stamp};
      if(old){rec.hist=(old.hist||[]).concat({miles:old.miles,batch:old.batch,batchName:old.batchName||'',by:old.by||'',at:old.at||''});upd++;}else neu++;
      puts.push(rec);});});
  const warn=[];if(R.sumBad.length)warn.push(R.sumBad.length+' truck'+(R.sumBad.length===1?'':'s')+': the day columns do not add up to Total miles ('+R.sumBad.slice(0,6).map(x=>x.unit).join(', ')+(R.sumBad.length>6?'…':'')+')');
  if(R.fleet!=null&&R.fleet-R.rowsTotal>0.5)warn.push('file total is '+n(r1(R.fleet-R.rowsTotal),1)+' higher than its rows');
  if(R.merged)warn.push(R.merged+' row'+(R.merged===1?'':'s')+' in the file repeat a vehicle that is already in the file – added together');
  if(R.bad.length)warn.push(R.bad.length+' row'+(R.bad.length===1?'':'s')+' could not be read');
  const days={};R.trucks.forEach(e=>K.days.forEach((d,i)=>{if(e.mi[i]!=null)days[e.key+'|'+d.date]=e.mi[i];}));   /* for the message only: every truck and day of this file */
  const gap=R.fleet!=null&&R.fleet-R.rowsTotal>0.5?r1(R.fleet-R.rowsTotal):0;
  const info={file:file.name,trucks:R.trucks.length,range:R.range,total:r1(total),neu,upd,same,unm:[...unm],warn,batch:null,days,gap,other:warn.filter(w=>!/^file total is /.test(w))};
  if(!puts.length)return info;
  const batch={id,name:file.name,size:file.size||0,sha256:hash||'',blob:null,source:'Samsara',kind:'miles',mapping:null,range:R.range,counts:{new:puts.length,trucks:R.trucks.length,added:neu,updated:upd,same,unmatched:unm.size},totals:{miles:r1(total)},warn,review:R.bad.slice(0,200),by:S.demoBy,at:stamp};
  const vo113=vinOps(puts.map(r=>r.vehicleId).filter(Boolean),stamp);await v113c(vo113,[...puts.map(r=>({s:'miles',put:r})),{s:'batches',put:batch},...vo113],{action:'miles import',batch:id,file:file.name,trucks:R.trucks.length,days:K.days.length,added:neu,updated:upd,total:r1(total)});
  puts.forEach(r=>{const i=MILEAGE.findIndex(x=>x.id===r.id);if(i>=0)MILEAGE.splice(i,1);MILEAGE.push(r);});BATCHES.push(batch);COVD=null;info.batch=id;return info;}
/* the message after a miles file: a small card with Undo */
/* 1.0.996: how a file is named in the message: "Truck_Mileage_Nov30-Dec11_2026.xlsx" -> "Nov30-Dec11 file" */
const milesLabel=f=>{const s=String(f||'').replace(/\.[A-Za-z0-9]+$/,'').replace(/\s*\(\d+\)$/,'').replace(/^truck[_ \-]*mileage[_ \-]*/i,'').replace(/[_ \-]*20\d\d$/,'').replace(/_/g,' ').trim();return (s||String(f||'file'))+' file';};
function milesToast(M,T,ids){ROOT.querySelectorAll(':scope>.v982-toast').forEach(x=>x.remove());const el=document.createElement('div');el.className='v982-toast v994-toast';el.setAttribute('role','status');
  /* several files at once: a truck is counted once, and a truck's day is counted once (the later file's figure, as stored) */
  const D={};M.forEach(x=>Object.assign(D,x.days||{}));const K=Object.keys(D),tr=new Set(K.map(k=>k.slice(0,k.lastIndexOf('|')))).size,tot=r1(K.reduce((a,k)=>a+D[k],0));
  const s=M.map(x=>x.range.start).sort()[0],e=M.map(x=>x.range.end).sort().pop(),neu=M.reduce((a,x)=>a+x.neu,0),upd=M.reduce((a,x)=>a+x.upd,0),unm=new Set(M.flatMap(x=>x.unm)).size,any=neu+upd>0;
  const L=[];if(unm)L.push(unm+' truck'+(unm===1?'':'s')+' not in PCS');if(upd)L.push(n(upd)+' day'+(upd===1?'':'s')+' updated');
  const W=[];M.forEach(x=>{const nm=milesLabel(x.file);if(x.gap)W.push(nm+': total is '+n(x.gap,1)+' mi higher than its rows. A truck may be missing.');(x.other||[]).forEach(w=>W.push(nm+': '+w));});
  if(T.files)L.push(n(T.neu)+' purchase'+(T.neu===1?'':'s')+' imported'+(T.ex?' · '+n(T.ex)+' already imported':''));T.err.forEach(x=>L.push(x));
  el.innerHTML=`${ico('check')}<div class="tx"><b>${any?'Miles imported':'Nothing new · these miles were already imported'}</b><span class="ln">${M.length>1?M.length+' files · ':''}${n(tr)} truck${tr===1?'':'s'} · ${esc(md(s)+' – '+md(e))} · ${miF(tot)} mi</span>${L.map(x=>`<span class="wn">${esc(x)}</span>`).join('')}${W.map(x=>`<span class="wn wi">${ico('warn')}<span>${esc(x)}</span></span>`).join('')}${ids.length&&PERM.write?'<button data-u>Undo</button>':''}</div><button data-x aria-label="Close">×</button>`;
  ROOT.appendChild(el);const t=setTimeout(()=>{el.classList.add('out');setTimeout(()=>el.remove(),450);},L.length+W.length?20000:10000);
  el.addEventListener('click',async ev=>{if(ev.target.closest('[data-x]')){clearTimeout(t);el.remove();}else if(ev.target.closest('[data-u]')){clearTimeout(t);el.remove();try{for(const id of ids.slice().reverse())await undoBatch(id,'Undo import');S.imp=null;render();toast('Import undone',null,5000);}catch(err){HOST.notice(err.message||String(err));}}});}
/* choose a miles file from the "No miles file" chip */
function milesPick(){if(!PERM.write){HOST.notice('View only: importing is not available to your account.');return;}const i=document.createElement('input');i.type='file';i.multiple=true;i.accept='.xlsx,.xlsm,.csv';i.style.display='none';
  i.addEventListener('change',()=>{const f=[...i.files];i.remove();if(f.length)autoImport(f);});ROOT.appendChild(i);i.click();}
/* trucks in a miles file that are not in the truck list, for Needs review */
function milesUnmatched(){const U={};for(const x of MILEAGE){if(!x.day||x.void||x.vehicleId)continue;const u=normUnit(x.unitRaw);if(!u||MARKS['X|'+u])continue;(U[u]=U[u]||[]).push(x);}return U;}
const milesFacts=M=>{const ds=[...new Set(M.map(x=>x.date))].sort();return ds.length+' day'+(ds.length===1?'':'s')+' of miles · '+n(r1(sum(M,x=>x.miles)),1)+' mi not counted yet · '+(ds.length<=1?md(ds[0]):md(ds[0])+' – '+md(ds[ds.length-1]));};

/* ---- automatic import: recognised files are saved at once, with one result line ---- */
/* a driver's fuel card / Relay id is never kept in full: a short one-way code plus the last four digits identifies it */
const cid=v=>{v=String(v??'').trim();if(!v||v.indexOf('rd:')===0)return v;const dg=v.replace(/\D/g,'');if(dg.length<8)return v;let h=7;for(let i=0;i<dg.length;i++)h=(Math.imul(h,31)+dg.charCodeAt(i))>>>0;let g=11;for(let i=dg.length-1;i>=0;i--)g=(Math.imul(g,131)+dg.charCodeAt(i))>>>0;return 'rd:'+h.toString(36)+g.toString(36)+':'+dg.slice(-4);};
function titleTint(){try{const w=ROOT.closest('.mdi-child');if(!w||!w.classList.contains('active'))return;const c=getComputedStyle(w.querySelector('.mdi-title')),v=c.backgroundImage!=='none'?c.backgroundImage:c.backgroundColor;if(v&&ROOT.style.getPropertyValue('--v980-th')!==v)ROOT.style.setProperty('--v980-th',v);}catch(e){}}
const scrub=o=>{const r={};Object.keys(o).forEach(k=>{if(/phone|e-?mail/i.test(k))return;let v=o[k];if(/driver card|driver id/i.test(k)){r[k]=String(v).split(' | ').map(cid).join(' | ');return;}if(/card/i.test(k)&&/\d{6,}/.test(String(v).replace(/[\s-]/g,'')))v='…'+String(v).replace(/\D/g,'').slice(-4);r[k]=v;});return r;};
function relayEt(ts){const m=String(ts||'').match(/^(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d)(?:\.\d+)? ([+-])(\d\d)(\d\d)/);if(!m)return null;
  const utc=Date.UTC(+m[1],+m[2]-1,+m[3],+m[4],+m[5],+m[6])-(m[7]==='-'?-1:1)*((+m[8])*60+(+m[9]))*60000;
  try{const p={};new Intl.DateTimeFormat('en-CA',{timeZone:REPORT_TZ,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date(utc)).forEach(x=>p[x.type]=x.value);
    return {date:p.year+'-'+p.month+'-'+p.day,time:(p.hour==='24'?'00':p.hour)+':'+p.minute};}catch(e){return null;}}
const twinKey=x=>[x.ts,x.product,x.qtyK].join('|');
/* Relay PDF "Transaction Report": one line per product, Eastern time, no transaction id and no truck number */
function relayPdfRows(lines){let ok=false,xo=null,xt=null;const out=[];
  lines.forEach(L=>{const s=L.items.map(i=>i.s).join(' ').replace(/\s+/g,' ').trim();if(/Relay Transaction Report/i.test(s))ok=true;
    L.items.forEach(i=>{if(i.s==='Odometer'&&xo==null)xo=i.x;if(i.s==='Truck'&&xt==null)xt=i.x;});
    if(!/^\d\d\/\d\d\/\d{4} \d\d?:\d\d/.test(s))return;
    const m=s.match(/^(\d\d)\/(\d\d)\/(\d{4}) (\d\d?):(\d\d) ?(AM|PM) ?[A-Z]{2,4} (.+?) (\d{4})-(\d{4})-(\d{4}) (.+) ([A-Z]{2}) (Diesel|DEF|Reefer[A-Za-z ]*?) ([\d,.]+) \$([\d,.]+) \$([\d,.]+) \$([\d,.]+) \$([\d,.]+) \$([\d,.]+)(?: \$([\d,.]+))?((?: [^$ ]+){0,2})$/);
    if(!m){out.push({bad:1,page:L.page});return;}
    let h=+m[4]%12;if(m[6]==='PM')h+=12;const num=x=>x.replace(/,/g,''),tail=m[21].trim()?m[21].trim().split(' '):[],ti=L.items.slice(L.items.length-tail.length);let truck='',odo='';
    ti.forEach(i=>{const isT=tail.length===2?i===ti[1]:(xt==null||xo==null||Math.abs(i.x-xt)<=Math.abs(i.x-xo));if(isT)truck=i.s;else odo=i.s;});
    out.push({date:m[3]+'-'+m[1]+'-'+m[2],time:String(h).padStart(2,'0')+':'+m[5],driver:m[7].trim(),card4:m[10],place:m[11].trim(),state:m[12],product:relayProd(m[13]),qty:num(m[14]),ppg:num(m[15]),dppg:num(m[16]),gross:num(m[17]),saved:num(m[19]),total:m[20]?num(m[20]):'',truck,odo});});
  return ok?out:null;}
function relayPdfRead(rows){
  const have=new Set(PURCHASES.filter(x=>live(x)&&!x.fromPdf&&x.provider==='Relay').map(twinKey)),V=HOST.vehicles(),byDrv=nm=>{const a=nameTokA(nm).sort().join(' ');const v=a&&V.find(v=>nameTokA(v.driver).sort().join(' ')===a);return v?v.unit:'';};
  const out=[{n:0,c:RELAY_HEAD}],meta={pdf:true,lineFile:true,txns:0,settled:0,lines:0,notSettled:{},mismatch:[],taxed:0,orig:{},etShift:0,etWeekShift:0,billedC:0,ids:new Set(),dupIds:0,csvHas:0,csvStops:new Set(),bad:rows.filter(r=>r.bad).length,stops:new Set()};
  rows.filter(r=>!r.bad).forEach((r,i)=>{const qk=decToInt(r.qty,3).v,ts=r.date+'T'+r.time;
    if(have.has([ts,r.product,qk].join('|'))){meta.csvStops.add(ts+'|'+r.card4);meta.csvHas=meta.csvStops.size;return;}
    const paid=r.total!==''?r.total:((cents(r.gross)-cents(r.saved))/100).toFixed(2);meta.lines++;meta.billedC+=cents(paid);meta.stops.add(ts+'|'+r.card4);
    out.push({n:i+1,c:[r.date,r.time,'',r.truck||byDrv(r.driver)||'(no truck on PDF)',r.driver,r.product,r.qty,r.ppg,r.gross,r.saved,'0.00',paid,r.place,'',r.state,r.odo,'','','settled','','',r.dppg]});});
  meta.txns=meta.settled=meta.stops.size;meta.card4=Object.fromEntries(rows.filter(r=>!r.bad).map(r=>[[r.date+'T'+r.time,r.product,decToInt(r.qty,3).v].join('|'),r.card4]));
  IM.parsed={sheets:[{name:'Relay',rows:out}]};IM.sheet=0;IM.head=0;IM.header=RELAY_HEAD.slice();IM.kind='purchases';IM.source='Relay';IM.map={...RELAY_MAP};IM.prodMap={};IM.scope='all';IM.relay=meta;
  IM.confirmDates=false;IM.limit=false;IM.res=buildPreview();if(IM.res.detected)IM.range={...IM.res.detected};IM.step='preview';
}
{const base=buildPreview;buildPreview=function(){const r=base(),m=IM.relay;if(m&&IM.source==='Relay')r.rows.forEach(o=>{if(!o.rec)return;const x=o.rec;
    if(m.pdf){x.fromPdf=true;x.card=m.card4[twinKey(x)]||'';x.raw={source:'Relay PDF Transaction Report'};delete x.ptxn;}
    else{const og=m.orig[x.ptxn]||{};x.card=String(og.card_last_four||og['Driver Card']||'').replace(/\D/g,'').slice(-4);if(m.lineFile){/* 1.1.10: this report is Relay's own – no longer labelled "Other card" */x.drvId=String(og['Driver Card']||'').split(' | ')[0];}}});
  return r;};}
const txnCount=a=>new Set(a.map(o=>o.rec?(o.rec.ptxn||o.rec.ts+'|'+(o.rec.card||o.rec.unitRaw)):'row'+o.n)).size;
async function autoImport(files){
  if(!PERM.write){HOST.notice('View only: you can look at Fuel, but importing is not available to your account.');return;}
  if(IM.busy)return;const list=[...files],B0=new Set(BATCHES.map(b=>b.id)),T={neu:0,ex:0,review:[],unk:[],err:[],pend:0,files:0,mi:[]},keep={p:{...S.p},mode:S.mode},unkUnits=new Set();
  for(const f of list){resetIM('file');IM.range={...S.p};IM.busy=true;let ok=false;
    try{const buf=await f.arrayBuffer(),name=f.name.toLowerCase();IM.file=f;IM.hash=await sha256(buf);
      if(name.endsWith('.pdf')){const {lines}=await pdfLines(buf),rows=relayPdfRows(lines);if(rows){relayPdfRead(rows);ok=true;}}
      else if(/\.xls[xm]$/.test(name)){const p=await readXLSX(buf),rk=relayKind(p);let mk;if(rk==='txn'||rk==='lines'){IM.parsed=p;relayRead(p,rk);ok=true;}else if((mk=milesKind(p,f.name))){T.mi.push(await milesCommit(p,mk,f,IM.hash));IM.busy=false;continue;}}
      else if(!name.endsWith('.xls')){const p=parseCSV(new TextDecoder().decode(buf));if(p.unterminated)throw new Error('the file has an unclosed quotation mark');const rk=relayKind(p);let mk;if(rk==='txn'||rk==='lines'){IM.parsed=p;relayRead(p,rk);ok=true;}else if((mk=milesKind(p,f.name))){T.mi.push(await milesCommit(p,mk,f,IM.hash));IM.busy=false;continue;}}
      if(!ok){T.unk.push(f);IM.busy=false;continue;}
      const R=IM.res,m=IM.relay,isCsv=!m.pdf;T.files++;
      T.neu+=txnCount(R.ok.filter(o=>!o.corr));T.ex+=txnCount(R.rows.filter(o=>o.state==='existing'&&o.rec));if(m.pdf)T.ex+=m.csvHas;
      T.pend+=Object.values(m.notSettled||{}).reduce((a,b)=>a+b,0);
      R.rows.filter(o=>o.state==='error').forEach(o=>T.review.push({file:f.name,what:'Row '+o.n+' could not be read: '+o.errs.join('; ')}));
      if(m.bad)T.review.push({file:f.name,what:m.bad+' line(s) of the PDF could not be read'});
      R.rows.filter(o=>o.rec&&!o.rec.vehicleId&&o.state!=='error'&&normUnit(o.rec.unitRaw)).forEach(o=>unkUnits.add(normUnit(o.rec.unitRaw)));T.corr=(T.corr||0)+txnCount(R.ok.filter(o=>o.corr));T.unas=(T.unas||0)+txnCount(R.ok.filter(o=>o.unas));T.cred=(T.cred||0)+txnCount(R.ok.filter(o=>o.rec&&o.rec.credit));
      const csvKeys=isCsv?new Set(R.ok.map(o=>twinKey(o.rec))):null;
      if(R.ok.length)await commitImport();
      if(csvKeys){const tw=PURCHASES.filter(x=>live(x)&&x.fromPdf&&csvKeys.has(twinKey(x)));if(tw.length){const v={by:S.demoBy,at:nowIso(),reason:'replaced by the same purchase from the CSV export'};await Store.commit(tw.map(x=>({s:'purchases',put:{...x,void:v}})),{action:'PDF lines replaced by CSV',lines:tw.length});tw.forEach(x=>x.void=v);}}
    }catch(e){T.err.push(f.name+': '+(e.message||e));}
    IM.busy=false;}
  S.p=keep.p;S.mode=keep.mode;
  if(list.length===1&&T.unk.length===1&&!T.err.length){const f=list[0];openImport(/\.pdf$/i.test(f.name)?'pdf':'file');if($('importDialog').open)readChosenFile(f);return;}
  try{if($('importDialog').open)$('importDialog').close();}catch(e){}
  [...unkUnits].filter(u=>!MARKS['X|'+u]).forEach(u=>T.review.push({unit:u,what:'Truck '+u+' is not in the truck list (imported, shown underlined)'}));
  T.unk.forEach(f=>T.err.push(f.name+': this file was not recognised as a fuel card export. Nothing was imported from it.'));
  T.err.forEach(e=>T.review.push({what:e}));
  S.imp={text:(T.files?n(T.neu)+' new · '+n(T.ex)+' already imported'+(T.corr?' · '+n(T.corr)+' corrected by Relay':'')+(T.cred?' · '+n(T.cred)+' refund or credit':'')+(T.unas?' · '+n(T.unas)+' without truck number':'')+' · '+n(T.review.length)+' need review':(T.mi.length?'Miles file read':'Nothing imported'))+(T.err.length?' — '+T.err[0]:''),review:T.review,note:T.pend?T.pend+' not settled yet (left out)':'',at:nowIso()};
  render();{const ids=BATCHES.filter(b=>!B0.has(b.id)&&!b.undone).map(b=>b.id);if(T.mi.length)milesToast(T.mi,T,ids);else importToast(T,ids);}
}
function reviewDialog(){const d=__d,R=(S.imp&&S.imp.review)||[],units=[...new Set(PURCHASES.filter(x=>live(x)&&!x.vehicleId&&!notOurs(x)&&normUnit(x.unitRaw)).map(x=>normUnit(x.unitRaw)))].sort();
  const bl=BATCHES.filter(b=>!b.undone&&b.review&&b.review.length).slice(-5).flatMap(b=>b.review.map(r=>({file:b.name,what:'Row '+r.line+' could not be read: '+r.why})));
  const items=[...units.map(u=>({unit:u,what:'Truck '+u+' is not in the truck list'})),...(R.filter(r=>!r.unit).length?R.filter(r=>!r.unit):bl)];
  const el=document.createElement('div');el.className='v980-dlg';el.innerHTML=`<div class="box" role="dialog" aria-label="Needs review"><header><b>Needs review · ${items.length}</b><button class="v980-x" data-x title="Close">✕</button></header><div class="body">${items.length?items.map(i=>`<div class="it"${i.unit?` data-unit="${esc(i.unit)}"`:''}><span>${esc(i.what)}</span>${i.file?`<small>${esc(i.file)}</small>`:''}${i.unit?'<button data-fix>Open</button>':''}</div>`).join(''):'<p class="mut">Nothing needs review.</p>'}</div></div>`;
  el.addEventListener('click',e=>{if(e.target===el||e.target.closest('[data-x]')){el.remove();return;}const b=e.target.closest('[data-fix]');if(b){const u=b.closest('.it').dataset.unit;el.remove();truckFix(u);}});
  ROOT.querySelectorAll('.v980-dlg').forEach(x=>x.remove());ROOT.appendChild(el);}

/* ---- not in PCS: quick add (the app's own quick-add cards) and "Not my truck" ---- */
function truckFix(unit){const X=X980();if(!X||!X.canTruck()){HOST.notice('Truck '+unit+' is not in the truck list. Adding trucks is not available to your account.');return;}
  const L=PURCHASES.filter(x=>live(x)&&!x.vehicleId&&normUnit(x.unitRaw)===unit).sort((a,b)=>a.ts<b.ts?-1:1),cnt={};L.forEach(x=>{if(x.driver)cnt[x.driver]=(cnt[x.driver]||0)+1;});
  const driver=Object.keys(cnt).sort((a,b)=>cnt[b]-cnt[a])[0]||'',sam=false;
  X.addTruck({unit,driver,seen:L.length+' purchase line'+(L.length===1?'':'s')+(L.length?', first on '+md(L[0].date):''),sam,trucks:VEHICLES.map(v=>v.unit).sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}))},async res=>{
    try{if(res.map){await setMark('A|'+unit,{to:String(res.map),by:S.demoBy,at:nowIso()},{action:'fuel unit mapped',from:unit,to:String(res.map),lines:L.length});}
      else if(res.notOurs){await setMark('X|'+unit,{by:S.demoBy,at:nowIso()},{action:'fuel unit marked not ours',unit,lines:L.length});}
    }catch(e){HOST.notice(e.message||String(e));}
    loadAll();render();if(res.map)undoToast('Purchases moved to truck '+res.map,'A|'+unit);else if(res.notOurs)undoToast('Truck '+unit+' marked not ours','X|'+unit);});}
function driverFix(name,unit){const X=X980();if(!X||!X.canDriver()){HOST.notice(name+' is not in the driver list. Adding drivers is not available to your account.');return;}
  X.addDriver(name,unit,()=>{DRVIX=null;loadAll();render();});}
ROOT.addEventListener('dblclick',e=>{const s=e.target.closest&&e.target.closest('.v980-nip');
  if(s){e.stopPropagation();e.preventDefault();if(s.dataset.nip==='truck')truckFix(s.dataset.v);else driverFix(s.dataset.v,s.dataset.u);return;}
  if(e.target.closest&&e.target.closest('.v982-cd,.v982-adrv'))e.stopPropagation();},true);

ROOT.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(!b)return;const id=fid(b);
  if(id==='printBtn'&&S.tab==='report'){e.stopPropagation();e.preventDefault();$('printMenu').hidden=true;openPreview();return;}
  if(id==='impX'){S.imp=null;render();return;}
  if(id==='bandImport'){openImport('file');return;}
  if(id==='undoLast'){const bt=lastBatch();if(!bt)return;HOST.ask('Undo the last import ('+(bt.name||'manual entry')+')? Everything that upload added is removed from the report.').then(async ok=>{if(!ok)return;try{await undoBatch(bt.id,'Undo last import');S.imp=null;}catch(err){HOST.notice(err.message||String(err));}render();});return;}
  if(id==='delLine'){const x=PURCHASES.find(x=>x.id===(S.child&&S.child.id));if(!x)return;   /* the app's own Delete confirmation has already been answered with Yes when this runs */
    (async()=>{const v={by:S.demoBy,at:nowIso(),reason:'deleted by hand'};try{await Store.commit([{s:'purchases',put:{...x,void:v}}],{action:'purchase line deleted',id:x.id});x.void=v;S.dirty=false;openChild(null);}catch(err){HOST.notice(err.message||String(err));}render();})();return;}
},true);
{const base=drawChild;drawChild=function(){base();const c=S.child;if(!c)return;
  if(c.type==='purchase'){const x=PURCHASES.find(x=>x.id===c.id);if(x&&x.batch!=='pcs-live'&&PERM.write&&!$('delLine'))$('cbody').insertAdjacentHTML('beforeend','<div class="row" style="margin-top:10px"><button id="fa9-delLine">Delete this line</button><span class="saved">Removes the line from the report and the totals. The import history keeps a record.</span></div>');}
  if(c.type==='truck'){const r=__d&&__d.rows.find(r=>r.key===c.key);if(r&&r.L.length&&!$('split980')){const def=sum(r.L.filter(x=>x.product==='DEF'),x=>x.netC),oth=(r.otherC||0)-def;const el=$('cbody').querySelector('.four');
      if(el)el.insertAdjacentHTML('afterend',`<p class="saved" id="fa9-split980">Fuel cost ${usdC((r.costC||0)+(r.otherC||0))} = diesel ${usdC(r.costC||0)} + DEF ${usdC(def)}${oth?' + other '+usdC(oth):''} · MPG uses diesel gallons only</p>`);}}};}

/* ---- Fuel report: A4 print preview. The preview is the document that prints. ---- */
const PV={o:'portrait',page:1,n:1,fin:false};
function pvDoc(o){const B=S._band||band(__d),rows=S._rows||[],X=X980(),TH=(titleTint(),ROOT.style.getPropertyValue('--v980-th'))||'#4277b3';
  const co=(X&&X.company&&X.company())||'',who=(HOST.user&&(()=>{try{const u=HOST.user();return typeof u==='string'?u:(u&&(u.name||u.user))||'';}catch(e){return '';}})())||S.demoBy||'',when=new Date().toLocaleString('en-US',{timeZone:REPORT_TZ,month:'short',day:'numeric',year:'numeric',hour:'numeric',minute:'2-digit'});
  const W=o==='portrait'?[190,258,210,297]:[259,189,297,210],per=S.mode==='month'?D(S.p.start).toLocaleDateString('en-US',{month:'long',year:'numeric',timeZone:'UTC'}):label(S.p)+', '+S.p.end.slice(0,4);
  const tx=h=>String(h).replace(/<[^>]+>/g,''),cell=v=>v==null?'–':v;
  const WP=wip(S.p),body=rows.map(r=>{const out=r.mpg!=null&&(r.mpg<RULES.mpgMin||r.mpg>RULES.mpgMax);
    return `<tr><td class="b">${esc(r.unit)}</td>${r.cond==='Inactive'&&!rowAct(r)?'<td class="ina">Inactive</td>':`<td>${esc(String(r.driver||'').toUpperCase())||'–'}</td>`}<td class="n">${r.mi==null?'–':miT(r.mi)}</td><td class="n">${r.fuelC==null?'–':tx(usdC(r.fuelC))}</td><td class="n">${r.gK>0?galT(r.gK):'–'}</td><td class="n">${r.cpmF==null?'–':tx(usd(r.cpmF))}</td><td class="n${WP?' sofar':out?' mpg':''}">${r.mpg==null?'–':n(r.mpg,2)+(WP?'<small>so far</small>':'')}</td><td><span class="cd ${CCLS[r.cond]}">${r.cond}</span></td></tr>`;}).join('');
  const bandH=`<div class="band">${BAND.map(([k,l,cls,f])=>`<div class="bc"><label>${l}</label><b class="${cls}">${B[k]==null?'–':tx(f(B[k]))}</b></div>`).join('')}</div>`;
  return `<!doctype html><html><head><meta charset="utf-8"><title>Fuel report</title><style>
@page{size:A4 ${o};margin:10mm}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{font:9pt/1.25 'Segoe UI',Tahoma,Arial,sans-serif;color:#1c2733;-webkit-print-color-adjust:exact;print-color-adjust:exact;color-scheme:light;background:#fff}
.pg{width:${W[0]}mm;height:${W[1]}mm;margin:0 auto;position:relative;overflow:hidden;break-after:page;page-break-after:always;break-inside:avoid}
.sheet:last-child .pg{break-after:auto;page-break-after:auto}
.pg.meas{height:auto;overflow:visible}
.tl{display:flex;align-items:baseline;gap:8mm;border-bottom:.4mm solid #1c2733;padding-bottom:1.2mm;margin-bottom:2.5mm}
.tl h1{font-size:13pt;margin:0}.tl .co{font-weight:600}.tl .pe{margin-left:auto;font-weight:600}
.band{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));border:.35mm solid #d9a400;margin-bottom:3mm}
.band .bc{border-left:.3mm solid #d9a400;text-align:center}.band .bc:first-child{border-left:0}
.band label{display:block;background:#ffd84d;font-weight:700;font-size:${o==='portrait'?'7.4':'8.6'}pt;padding:1mm .5mm;border-bottom:.3mm solid #d9a400;white-space:nowrap}
.band b{display:block;background:#fff;font-size:${o==='portrait'?'8.6':'10.5'}pt;padding:1.4mm .5mm;white-space:nowrap}
.green{color:#1b7a3d}.blue{color:#1456b8}.red{color:#c0271f}
${PV.fin?FINCSS(o):''}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th{background:${TH};color:#fff;font-weight:600;text-align:left;padding:1.3mm 1.6mm;font-size:8.6pt;border:0}
td{padding:1mm 1.6mm;border-bottom:.2mm solid #dfe5ec;vertical-align:middle;overflow-wrap:anywhere}
tbody tr:nth-child(even) td{background:#f3f6fa}
th.n,td.n{text-align:right;white-space:nowrap}td.b{font-weight:600}
td.ina{color:#7a8696}
td.mpg{color:#9a5b00;font-weight:700}td.sofar{color:#7a8696}td.sofar small{font-size:6.5pt;margin-left:1mm}
.cd{display:inline-flex;align-items:center;gap:1.3mm;font-weight:600;font-size:8.2pt;white-space:nowrap}.cd:before{content:'';width:1.9mm;height:1.9mm;border-radius:50%;background:currentColor}
.cd.c-ok{color:#1b7a3d}.cd.c-chk{color:#a86a00}.cd.c-in{color:#c0271f}
.ft{position:absolute;left:0;right:0;bottom:0;height:6mm;border-top:.25mm solid #b9c4d0;display:flex;justify-content:space-between;align-items:flex-end;font-size:7.8pt;color:#4a5868}
col.c1{width:${o==='portrait'?'21':'26'}mm}td.b{white-space:nowrap}col.c3{width:${o==='portrait'?'19':'26'}mm}col.c4{width:${o==='portrait'?'25':'32'}mm}col.c5{width:${o==='portrait'?'21':'28'}mm}col.c6{width:${o==='portrait'?'15':'22'}mm}col.c7{width:${o==='portrait'?'15':'22'}mm}col.c8{width:${o==='portrait'?'30':'36'}mm}
@media screen{html{background:#59626e}body{background:transparent;zoom:var(--z,1)}.sheet{display:none;width:${W[2]}mm;height:${W[3]}mm;background:#fff;margin:5mm auto;padding:10mm 0;box-shadow:0 2mm 8mm #0007}.sheet.on{display:block}.sheet.meas{display:block}}
@media print{.sheet{display:contents}}
</style></head><body data-w="${W[0]}" data-h="${W[1]}" data-per="${esc(per)}" data-co="${esc(co)}" data-foot="${esc('Printed '+when+' Eastern'+(who?' · by '+who:''))}">
<div class="sheet meas"><div class="pg meas"><div class="tl"><h1>Fuel report</h1><span class="co">${esc(co)}</span><span class="pe">${esc(per)}</span></div>${bandH}${PV.fin?finHtml(finData(__d),true):''}
<table><colgroup><col class="c1"><col><col class="c3"><col class="c4"><col class="c5"><col class="c6"><col class="c7"><col class="c8"></colgroup><thead><tr><th>Unit</th><th>Driver</th><th class="n">Miles</th><th class="n">Total billed</th><th class="n">Gallons</th><th class="n">$/mi</th><th class="n">MPG</th><th>Condition</th></tr></thead><tbody>${body||'<tr><td colspan="8">No trucks in this view.</td></tr>'}</tbody></table>
<div class="ft"><span>x</span><span>x</span></div></div></div></body></html>`;}
/* split the measured rows into pages; every page gets the title line, the table header and the footer */
/* "This view" and the spreadsheet layout: the same markup and style rules as before, on a Letter sheet that scrolls */
function pvFlow(sheet,o){const st=[...document.querySelectorAll('style')].map(s=>s.textContent).join('\n').replace(/<\/style/gi,'<\\/style'),W=o==='portrait'?[215.9,279.4]:[279.4,215.9];
  return `<!doctype html><html><head><meta charset="utf-8"><title>Fuel · ${esc(label(S.p))}, ${D(S.p.end).getUTCFullYear()}</title><style>${st}</style><style>@page{size:letter ${o};margin:9mm}
html,body{overflow:visible!important;height:auto!important;background:#fff!important;user-select:text;padding:0;margin:0;color-scheme:light}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
#v116pad .fa9,#v116pad .fa9 .win{height:auto!important;overflow:visible!important}#v116pad #fa9-pur{min-width:0!important}#v116pad .milegrid{font-size:10.5px!important}#v116pad .milegrid th,#v116pad .milegrid td{padding:1px 2px!important;min-width:0!important;width:auto!important;font-size:10.5px!important}#v116pad .gridwrap{overflow:visible!important}
@media screen{html{background:#59626e!important;overflow:auto!important}body{background:transparent!important;zoom:var(--z,1)}#v116pad{width:${W[0]}mm;min-height:${W[1]}mm;background:#fff;margin:5mm auto;padding:9mm;box-shadow:0 2mm 8mm #0007;box-sizing:border-box}}
</style></head><body><div id="v116pad">${printHtml116(sheet,o)}</div></body></html>`;}
function pvFlowFit(doc){const pad=doc.getElementById('v116pad'),fa=pad&&pad.firstElementChild;if(!fa)return 1;fa.style.zoom='';
  const cs=getComputedStyle(pad),avail=pad.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);let need=fa.scrollWidth;fa.querySelectorAll('table').forEach(t=>{need=Math.max(need,t.offsetWidth);});
  const z=need>avail+1?Math.max(.25,avail/need):1;if(z<1)fa.style.zoom=String(z);PV.fz=z;return z;}
function pvPaginate(doc){const b=doc.body,pg=b.querySelector('.pg.meas'),mm=pg.getBoundingClientRect().width/(+b.dataset.w),H=(+b.dataset.h)*mm,hh=e=>e.getBoundingClientRect().height;
  const tl=pg.querySelector('.tl'),bd=pg.querySelector('.band'),tb=pg.querySelector('table'),thead=tb.tHead,rows=[...tb.tBodies[0].rows],ft=pg.querySelector('.ft');
  const st=e=>{const c=getComputedStyle(e);return hh(e)+parseFloat(c.marginTop)+parseFloat(c.marginBottom);},fp=pg.querySelector('.v981-fin'),fix=st(tl)+hh(thead)+hh(ft)+2*mm,first=fix+st(bd)+(fp?st(fp):0);
  const slack=(rows[0]?hh(rows[0]):0)+1.5*mm;/* keeps the last row clear of the footer line */
  const pages=[[]];let used=first;rows.forEach(r=>{const h=hh(r);if(used+h>H-slack&&pages[pages.length-1].length){pages.push([]);used=fix;}pages[pages.length-1].push(r);used+=h;});
  const cg=tb.querySelector('colgroup').outerHTML,th=thead.outerHTML,N=pages.length,frag=doc.createDocumentFragment();
  pages.forEach((rs,i)=>{const s=doc.createElement('div');s.className='sheet'+(i===0?' on':'');s.dataset.pg=i+1;
    s.innerHTML=`<div class="pg">${tl.outerHTML}${i===0?bd.outerHTML+(fp?fp.outerHTML:''):''}<table>${cg}${th}<tbody></tbody></table><div class="ft"><span>${esc(b.dataset.foot)}</span><span>Page ${i+1} of ${N}</span></div></div>`;
    const tbody=s.querySelector('tbody');rs.forEach(r=>tbody.appendChild(r));frag.appendChild(s);});
  b.querySelector('.sheet.meas').remove();b.appendChild(frag);return N;}
function pvFit(){const el=ROOT.querySelector('.v980-pv');if(!el)return;const f=el.querySelector('iframe'),doc=f.contentDocument;if(!doc||!doc.body)return;
  const land=PV.o==='landscape',wmm=(land?297:210)+12,hmm=(land?210:297)+12,pxmm=96/25.4,z=PV.kind==='report'?Math.min(f.clientWidth/(wmm*pxmm),f.clientHeight/(hmm*pxmm)):Math.min(1.15,f.clientWidth/(((land?279.4:215.9)+14)*pxmm));
  doc.documentElement.style.setProperty('--z',String(Math.max(.2,Math.min(1.6,z))));
  doc.querySelectorAll('.sheet').forEach(s=>s.classList.toggle('on',+s.dataset.pg===PV.page));
  el.querySelector('.pn').textContent='Page '+PV.page+' of '+PV.n;el.querySelector('[data-pv=prev]').disabled=PV.page<=1;el.querySelector('[data-pv=next]').disabled=PV.page>=PV.n;
  el.querySelectorAll('[data-o]').forEach(b=>b.classList.toggle('on',b.dataset.o===PV.o));}
function pvLoad(){const el=ROOT.querySelector('.v980-pv');if(!el)return Promise.resolve();const f=el.querySelector('iframe');PV.ready=false;
  return new Promise(res=>{f.onload=()=>{try{PV.n=PV.kind==='report'?pvPaginate(f.contentDocument):(pvFlowFit(f.contentDocument),1);PV.page=Math.min(PV.page,PV.n);PV.ready=true;pvFit();f.contentDocument.addEventListener('keydown',ev=>{if(ev.key==='Escape'){ev.preventDefault();el.remove();}else if(ev.key==='ArrowRight'||ev.key==='PageDown'){if(PV.page<PV.n){PV.page++;pvFit();}}else if(ev.key==='ArrowLeft'||ev.key==='PageUp'){if(PV.page>1){PV.page--;pvFit();}}});}catch(e){console.error(e);}res();};f.srcdoc=PV.kind==='report'?pvDoc(PV.o):pvFlow(PV.kind==='sheet',PV.o);});}
function openPreview(kind){PV.kind=['view','sheet'].includes(kind)?kind:'report';const RP=PV.kind==='report';ROOT.querySelectorAll('.v980-pv').forEach(x=>x.remove());PV.o=RP?'portrait':'landscape';PV.page=1;PV.fin=!!S.fin;
  const el=document.createElement('div');el.className='v980-pv'+(RP?'':' flow');el.dataset.kind=PV.kind;el.innerHTML=`<header><b>Print preview</b><span class="pvt">${RP?'Report':PV.kind==='sheet'?'Spreadsheet layout':S.tab==='purchases'?'Purchases':S.tab==='mileage'?'State mileage':'This view'}</span><span class="pap">${RP?'A4':'Letter'}</span><span class="seg"><button data-o="portrait">Portrait</button><button data-o="landscape">Landscape</button></span>${RP?`<label class="pvf"><input type="checkbox" data-pv="fin"${PV.fin?' checked':''}> Include financial details</label>`:''}<span class="sp"></span><button data-pv="prev" title="Previous page">◀</button><span class="pn">Page 1 of 1</span><button data-pv="next" title="Next page">▶</button><span class="sp"></span>${RP?'<button data-pv="sheet" title="The older weekly report in spreadsheet layout">Spreadsheet layout</button>':''}<button class="primary" data-pv="print">Print</button><button class="v980-x" data-pv="close" title="Close (Esc)">✕</button></header><div class="stage"><iframe title="Print preview"></iframe></div>`;
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;e.stopPropagation();
    if(b.dataset.o){if(b.dataset.o!==PV.o){PV.o=b.dataset.o;PV.page=1;pvLoad();}return;}
    const a=b.dataset.pv;if(a==='close'){el.remove();return;}if(a==='sheet'){el.remove();printDoc(true);return;}if(a==='prev'&&PV.page>1){PV.page--;pvFit();}if(a==='next'&&PV.page<PV.n){PV.page++;pvFit();}
    if(a==='print'&&PV.ready){const w=el.querySelector('iframe').contentWindow;try{w.focus();w.print();}catch(err){HOST.notice('Printing could not start: '+(err.message||err));}}});
  el.addEventListener('change',e=>{if(e.target&&e.target.dataset.pv==='fin'){PV.fin=e.target.checked;PV.page=1;pvLoad();}});
  ROOT.appendChild(el);const ro=new ResizeObserver(()=>pvFit());ro.observe(el);CLEAN.push(()=>ro.disconnect());return pvLoad();}

const FINCSS=o=>`.band{margin-bottom:0}.v981-fin{border:.35mm solid #d9a400;border-top:0;background:#fff;padding:2.5mm 3mm 2mm;margin-bottom:3mm;break-inside:avoid}
.v981-fin .tiles{display:flex;flex-wrap:wrap;gap:2mm}.v981-fin .tile{flex:1 1 ${o==='portrait'?'44%':'18%'};display:flex;align-items:center;gap:2mm;border:.25mm solid #d5dbe3;border-radius:1.6mm;padding:1.4mm 2mm;min-width:0}
.v981-fin .ic{flex:none;width:8mm;height:8mm;border-radius:50%;display:flex;align-items:center;justify-content:center}.v981-fin .ic svg{width:5mm;height:5mm}
.v981-fin .ic.g{background:#dff3e6;color:#1b7a3d}.v981-fin .ic.r{background:#fde3e1;color:#c0271f}.v981-fin .ic.b{background:#e1edfb;color:#1456b8}.v981-fin .ic.p{background:#ece4fa;color:#6a3fb5}.v981-fin .ic.w{background:#fff1cf;color:#9a5b00}.v981-fin .ic.n{background:#eceff3;color:#4a5868}
.v981-fin .tx{display:flex;flex-direction:column;min-width:0}.v981-fin .tx b{font-size:10pt}.v981-fin .tx small{font-size:8pt;color:#566373}.v981-fin small.amber{color:#a86a00}.v981-fin small.green{color:#1b7a3d}.v981-fin small.red{color:#c0271f}
.v981-fin .barrow{display:flex;align-items:center;gap:3mm;margin:2.5mm 0 2mm;font-size:9pt}.v981-fin .bar{flex:1;height:2.2mm;border:.2mm solid #9fb2c8;border-radius:1.2mm;display:flex;overflow:hidden}.v981-fin .bar .p{background:#a9c8ee}.v981-fin .bar .s{background:#2e8b57}
.v981-fin .bill{display:flex;flex-wrap:wrap;align-items:center;gap:1.5mm 2.5mm;border-top:.2mm solid #e1e6ec;padding-top:2mm;font-size:9pt}.v981-fin .bill svg{width:4mm;height:4mm;vertical-align:-0.8mm;margin-right:1mm}
.v981-fin .lb{color:#566373}.v981-fin .lb svg{color:#8a6a00}.v981-fin .it svg{color:#1456b8}.v981-fin em{font-style:normal;color:#7a8696}.v981-fin .tot{border:.3mm solid #d9a400;background:#fff6d6;border-radius:1mm;padding:.5mm 2.5mm;font-weight:700}.v981-fin .sp{flex:1}.v981-fin .vs{color:#7a8696;font-size:8pt}`;

/* ============================ 1.0.981 ============================
   Search box in the tab row (one box for the three tabs), financial details panel under the yellow band,
   the Metric guide as a normal app window, print with or without the panel. */
const X981=()=>window.FA981||null;
S.fin=!!PREF.fin;
const SPH={report:'Search unit or driver…',purchases:'Search unit, driver, vendor, city…',mileage:'Search unit or state…'};
function switchTab(t){S.tab=t;S.sort=t==='report'?'priority':t==='purchases'?'ts':'unit';S.dir=1;if(S.child&&S.child.type!=='sheet'){S.child=null;$('child').hidden=true;}render();}
{const base=render;render=function(){const s=$('search');if(s){s.placeholder=SPH[S.tab]||SPH.report;s.setAttribute('aria-label',s.placeholder.replace('…',''));if(s.value.toLowerCase().trim()!==S.q)s.value=S.q;}base();};}
onKey(e=>{if((e.ctrlKey||e.metaKey)&&!e.altKey&&String(e.key).toLowerCase()==='f'){const s=$('search');if(s){e.preventDefault();e.stopPropagation();s.focus();s.select();}}});

/* ---- financial details: short, written from the numbers of the period ---- */
const IC={pig:'<path d="M5 11.5C5 8.5 8 6.5 11.5 6.5c1 0 2 .2 2.900.500L17 5.500v2.900c.900.800 1.500 1.700 1.800 2.600H20.500v3.500h-1.900c-.500.900-1.200 1.600-2.100 2.100V19h-2.500v-1.300a8 8 0 0 1-3.500 0V19H8v-2.200C6.200 15.800 5 13.900 5 11.500z"/><path d="M15.500 11h.01"/><path d="M9.500 9.300c.900-.400 1.900-.500 2.900-.400"/>'.replace(/(\d)00\b/g,'$1'),
  up:'<path d="M3.5 16.5l6-6 4 4 7-7.500"/><path d="M15 7h5.500v5.500"/>'.replace(/(\d)00\b/g,'$1'),down:'<path d="M3.5 7.500l6 6 4-4 7 7.500"/><path d="M15 17h5.500v-5.500"/>'.replace(/(\d)00\b/g,'$1'),
  pump:'<path d="M5 20V6a2 2 0 0 1 2-2h5a2 2 0 0 1 2 2v14"/><path d="M4 20h11"/><path d="M7.500 8h4v3h-4z"/><path d="M14 10h1.500a1.500 1.500 0 0 1 1.500 1.500v4a1.500 1.500 0 0 0 3 0V9l-2.500-2.500"/>'.replace(/(\d)00\b/g,'$1'),
  card:'<rect x="3.500" y="6" width="17" height="12" rx="2"/><path d="M3.500 10h17"/><path d="M7 14.500h3"/>'.replace(/(\d)00\b/g,'$1'),
  rcpt:'<path d="M6.500 3.500h11v17l-2.200-1.400-1.700 1.400-1.600-1.400-1.600 1.400-1.700-1.400-2.200 1.400z"/><path d="M9.500 8h5M9.500 11.500h5M9.500 15h3"/>'.replace(/(\d)00\b/g,'$1'),
  drop:'<path d="M12 3.500c3 3.800 5.500 6.800 5.500 10a5.500 5.500 0 0 1-11 0c0-3.200 2.500-6.200 5.500-10z"/>'.replace(/(\d)00\b/g,'$1'),
  coin:'<circle cx="12" cy="12" r="8.500"/><path d="M14.300 9.500c-.400-.800-1.200-1.200-2.300-1.200-1.400 0-2.300.700-2.300 1.800 0 2.500 4.800 1.200 4.800 3.800 0 1.100-1 1.800-2.500 1.800-1.200 0-2.100-.500-2.500-1.300"/><path d="M12 6.800v1.500M12 15.700v1.500"/>'.replace(/(\d)00\b/g,'$1'),
  warn:'<path d="M12 4l9 15.500H3z"/><path d="M12 10v4.500"/><path d="M12 17h.01"/>'.replace(/(\d)00\b/g,'$1'),
  chev:'<path d="M6.500 9.500l5.500 5.500 5.500-5.500"/>'.replace(/(\d)00\b/g,'$1'),
  leaf:'<path d="M5 19c0-9 5-14 15-14 0 10-5 15-13 14"/><path d="M5 20c2-5 5-8 10-10"/>',tag:'<path d="M3.5 12.5V4.5h8l9 9-8 8z"/><circle cx="8" cy="9" r="1.3"/>'};
const ico=k=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[k]}</svg>`;
const wd=c=>(c<0?'−$':'$')+n(Math.round(Math.abs(c)/100),0), ct=c=>(c<0?'−$':'$')+n(Math.abs(c)/100,2), amt=(c,cls,pr)=>`<b${cls?` class="${cls}"`:''}${pr?'':` title="${ct(c)}"`}>${wd(c)}</b>`;
function finCmp(){const p=S.p,cp=comparePeriod()||(S.mode==='month'?monthOf(plus(monthOf(p.start).start,-1)):{start:plus(p.start,-days(p)),end:plus(p.start,-1)});
  const named=S.compare==='custom'||S.compare==='avg4',lab=named?'vs '+label(cp):(S.mode==='month'||S.compare==='lastMonth')?'vs last month':S.mode==='week'?'vs last week':'vs the period before';
  return {cp,lab,ok:(S.mode==='month'&&!named)||days(cp)===days(p)};}
function finData(d){const z=d.dz,B=band(d),L=d.lines,def=sum(L.filter(x=>!x.credit&&x.product==='DEF'),x=>x.netC),tot=d.spendC,diesel=cat119(d).diesel,fees=tot-diesel-def,g=z.gK/1000,K=finCmp();   /* 1.1.9: Diesel here is the Diesel category (refunds are in their own category) */
  let c=null;if(B.has&&K.ok){const dc=derive(K.cp);if((dc.lines.length||dc.slines.length)&&dc.dz.gK>0)c=dc;}
  const Bc=c?band(c):null,T=[],as=K.lab.replace(/^vs /,'as ');
  if(!B.has)return {has:false,tiles:[],lab:''};
  T.push({ic:'pig',tone:'g',h:'Saved '+wd(B.disc||0),ht:ct(B.disc||0),hc:'green',s:B.pct==null?'':n(B.pct,2)+'% diesel savings'});
  if(c){const ch=diesel-c.dz.netC,pc=c.dz.netC?ch/c.dz.netC*100:0;
    if(Math.abs(pc)<2)T.push({ic:ch>=0?'up':'down',tone:'n',h:'Diesel cost about the same',ht:ct(ch),s:as});
    else T.push({ic:ch>0?'up':'down',tone:'n',h:'Diesel cost '+(ch>0?'+':'−')+wd(Math.abs(ch)),ht:(ch>0?'+':'−')+ct(Math.abs(ch)),s:as.replace(/^as /,'compared to ')});}
  else T.push({ic:'up',tone:'n',h:'Diesel cost '+wd(diesel),ht:ct(diesel),s:''});
  {const p1=g>0?diesel/100/g:null;let s='',sc='';if(c&&p1!=null){const p0=c.dz.netC/100/(c.dz.gK/1000),dc=Math.round(Math.abs(p1-p0)*100);s=dc<1?'same price':dc+'¢ '+(p1<p0?'cheaper':'more');sc=dc<1?'':p1<p0?'green':'amber';}
    T.push({ic:'pump',tone:'b',h:p1==null?'No diesel bought':'$'+n(p1,2)+' a gallon',ht:p1==null?'':'$'+n(p1,4)+' per gallon',s,sc});}
  {const P=d.providers.filter(x=>x.gK>0).map(x=>({k:x.k,off:x.discC!=null&&x.gDiscK>0?x.discC/(x.gDiscK/1000):null})).sort((a,b)=>(b.k==='Relay')-(a.k==='Relay')||(b.off||0)-(a.off||0)),f=x=>x.off==null?'–':Math.round(x.off)+'¢';
    if(P.length>1)T.push({ic:'card',tone:'p',h:P.slice(0,2).map(x=>x.k+' '+f(x)).join(' · '),ht:P.map(x=>x.k+': $'+n((x.off||0)/100,4)+' off per gallon').join(' · '),s:Math.round(P[0].off||0)===Math.round(P[1].off||0)?'same discount':((P[0].off||0)>(P[1].off||0)?P[0]:P[1]).k+' gave more off'});}
  {const R=d.rows.filter(r=>r.L.length&&condOf(r)==='Need to check'),x=sum(R,r=>(r.costC||0)+(r.otherC||0));
    if(R.length)T.push({ic:'warn',tone:'w',h:R.length+' truck'+(R.length===1?'':'s')+' to check',ht:'',s:wd(x)+' billed on these trucks',st:ct(x),chk:1});}
  return {has:true,recon:d.dz.difC||0,tiles:T,lab:c?K.lab:'',paid:diesel,saved:B.disc||0,diesel,def,fees,tot};}
function finHtml(F,print){if(!F.has)return `<div class="v981-fin" id="fa9-fin"><div class="none">No fuel purchases in this period.</div></div>`;
  const sh=F.paid+F.saved>0?F.paid/(F.paid+F.saved)*100:100;
  return `<div class="v981-fin" id="fa9-fin"><div class="tiles n${F.tiles.length}">${F.tiles.map(t=>`<${t.chk&&!print?'button id="fa9-finChk" title="Show these trucks"':'div'} class="tile${t.chk?' chk':''}"><i class="ic ${t.tone}">${ico(t.ic)}</i><span class="tx"><b class="${t.hc||''}" ${t.ht&&!print?`title="${esc(t.ht)}"`:''}>${esc(t.h)}</b>${t.s?`<small class="${t.sc||''}" ${t.st&&!print?`title="${esc(t.st)}"`:''}>${esc(t.s)}</small>`:''}</span></${t.chk&&!print?'button':'div'}>`).join('')}</div>`+
    `<div class="barrow"><span class="l">Paid ${amt(F.paid,'blue',print)}</span><span class="bar"><i class="p" style="width:${sh.toFixed(2)}%"></i><i class="s" style="width:${(100-sh).toFixed(2)}%"></i></span><span class="r">Saved ${amt(F.saved,'green',print)}</span></div>`+
    `<div class="bill"><span class="lb">${ico('rcpt')}Billed breakdown</span><span class="it">${ico('pump')}Diesel ${amt(F.diesel,'',print)}</span><em>+</em><span class="it">${ico('drop')}DEF ${amt(F.def,'',print)}</span><em>+</em><span class="it">${ico('coin')}Fees ${amt(F.fees,'',print)}</span><em>=</em><span class="tot"${print?'':` title="${ct(F.tot)} · the figure that should match the card statement"`}>Total ${wd(F.tot)}</span><span class="sp"></span>${F.lab?`<span class="vs">${esc(F.lab)}</span>`:''}</div>${Math.abs(F.recon||0)>=100?`<div class="rcn">Reconciliation difference ${ct(F.recon)} · what the card billed minus (before discount − discount + fees), diesel lines</div>`:''}</div>`;}
ROOT.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(!b)return;const id=fid(b);
  if(id==='finTog'){e.stopPropagation();const calm=(()=>{try{return matchMedia('(prefers-reduced-motion: reduce)').matches;}catch(_){return false;}})();
    if(S.fin){const el=$('fin'),go=()=>{if(!S.fin)return;S.fin=false;render();};if(el&&!calm&&!S._finBusy){S._finBusy=1;el.style.height=el.offsetHeight+'px';el.getBoundingClientRect();el.classList.add('anim');el.style.height='0px';setTimeout(()=>{S._finBusy=0;go();},170);}else if(!S._finBusy)go();}
    else{S.fin=true;if(!calm){S._finAnim=1;S._finGrow=1;}render();}
    return;}
  if(id==='idleTog'){e.stopPropagation();S.idle=!S.idle;render();return;}
  if(id==='reconBtn'){e.stopPropagation();e.preventDefault();S.fin=true;render();return;}
  if(id==='finChk'){e.stopPropagation();S.filter='Review';S.q='';render();try{$('gridwrap').scrollTop=0;}catch(_){ }return;}
  if(id==='helpBtn'){e.stopPropagation();e.preventDefault();const X=X981();if(X)X.openGuide();return;}
},true);

/* ============================ 1.0.982 ============================
   Condition as coloured text with its own list, one chip row under the yellow band, the import message,
   "Needs review" and the truck detail as normal app windows, in-progress weeks without MPG limits. */
const X982=()=>window.FA982||null;
Object.assign(IC,{truck:'<path d="M3 7h10v9H3z"/><path d="M13 10h4l3 3v3h-7z"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="16.5" cy="17.5" r="1.8"/>',
  person:'<circle cx="12" cy="8" r="3.5"/><path d="M5 20c0-3.6 3.1-6 7-6s7 2.4 7 6"/>',file:'<path d="M7 3.5h7l4 4V20.5H7z"/><path d="M14 3.5v4h4"/><path d="M12 11v4"/><path d="M12 17.5h.01"/>',
  clock:'<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',road:'<path d="M8 4L5 20"/><path d="M16 4l3 16"/><path d="M12 5v2.5M12 10.5V13M12 16v3"/>',
  gauge:'<path d="M4.5 16a8 8 0 1 1 15 0"/><path d="M12 14l3.5-4.5"/><circle cx="12" cy="14.5" r="1.2"/>',check:'<circle cx="12" cy="12" r="8.5"/><path d="M8.3 12.3l2.6 2.6 4.8-5.4"/>',
  tick:'<path d="M5.5 12.5l4.2 4.2 8.8-9.4"/>',bulb:'<path d="M9 17h6"/><path d="M10 20h4"/><path d="M12 3.5a5.5 5.5 0 0 0-3.3 9.9c.5.4.8 1 .8 1.6h5c0-.6.3-1.2.8-1.6A5.5 5.5 0 0 0 12 3.5z"/>',chevr:'<path d="M9.5 6.5L15 12l-5.5 5.5"/>'});

/* a period is "in progress" until it has ended AND both the miles file and the fuel cover every day of it */
function wip(p){const c=cov(p);return !(c.mAll&&c.fAll);}

/* ---- small pop-up lists (condition, pick a truck, pick a driver): they live inside the window they belong to ---- */
let POP=null;
const popOut=e=>{if(POP&&!POP.el.contains(e.target)&&!(POP.anchor&&POP.anchor.contains(e.target)))closePop();};
function closePop(refocus){if(!POP)return;const a=POP.anchor;POP.el.remove();document.removeEventListener('pointerdown',popOut,true);POP=null;if(refocus&&a&&a.isConnected)try{a.focus();}catch(e){}}
function popAt(anchor,html,cls){closePop();const host=anchor.closest('.mdi-child')||document.body,el=document.createElement('div');el.className='v982-pop '+(cls||'');el.innerHTML=html;host.appendChild(el);
  const hr=host.getBoundingClientRect(),r=anchor.getBoundingClientRect(),w=el.offsetWidth,h=el.offsetHeight;let x=r.left-hr.left,y=r.bottom-hr.top+2;
  if(x+w>hr.width-4)x=Math.max(4,hr.width-w-4);if(y+h>hr.height-4)y=Math.max(4,r.top-hr.top-h-2);el.style.left=x+'px';el.style.top=y+'px';POP={el,anchor};
  setTimeout(()=>document.addEventListener('pointerdown',popOut,true),0);
  el.addEventListener('keydown',e=>{const B=[...el.querySelectorAll('button[data-o]:not([hidden])')],i=B.indexOf(document.activeElement);
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();e.stopPropagation();const k=e.key==='ArrowDown'?(i+1)%B.length:(i<=0?B.length-1:i-1);if(B[k])B[k].focus();}
    else if(e.key==='Tab'){closePop();}});
  return el;}
function pickList(anchor,items,o,cb){const el=popAt(anchor,`<input type="search" placeholder="${esc(o.ph||'Search…')}" aria-label="${esc(o.ph||'Search')}"><div class="ls">${items.map(x=>`<button data-o="${esc(x)}" class="o">${esc(x)}</button>`).join('')||'<p class="mut">Nothing to choose.</p>'}</div>${o.extra?`<hr><button data-o="\u0001" class="o rs">${esc(o.extra)}</button>`:''}`,'pk');
  const inp=el.querySelector('input');inp.addEventListener('input',()=>{const q=inp.value.toLowerCase().trim();el.querySelectorAll('.ls button').forEach(b=>b.hidden=!!q&&!b.dataset.o.toLowerCase().includes(q));});
  inp.addEventListener('keydown',e=>{if(e.key==='Enter'){const b=el.querySelector('.ls button:not([hidden])');if(b){e.preventDefault();b.click();}}});
  el.addEventListener('click',e=>{const b=e.target.closest('button[data-o]');if(!b)return;const v=b.dataset.o;closePop();cb(v==='\u0001'?null:v);});setTimeout(()=>inp.focus(),0);}

/* ---- condition: dot + coloured text; its own list with "Reset to automatic" ---- */
function condBtn(r){if(r.notOurs)return '<span class="tag mut" data-notours="1" title="Marked “not ours”. Its purchases are counted in every total.">Not ours</span>';return `<button class="v982-cd ${CCLS[r.cond]}" data-cond="${esc(r.key)}" aria-haspopup="listbox" aria-label="Condition: ${r.cond}" title="${esc(condTip(r))}" ${PERM.write?'':'disabled'}><i class="dot"></i><span>${r.cond}</span>${ico('chev')}</button>`;}
async function pickCond(key,c){const r=__d&&__d.rows.find(r=>r.key===key);if(!r||(c&&r.cond===c&&r.manual))return;if(!c&&!r.ci.m)return;
  const ops=condOps(r,c,nowIso());if(!ops.length)return;
  try{await Store.commit(ops.map(x=>({s:'marks',put:{id:x.id,v:x.v}})),{action:'fuel condition',unit:r.unit,period:S.p,condition:c||'automatic',was:r.cond,wasBy:(r.ci.m&&r.ci.m.by)||''});ops.forEach(x=>{if(x.v==null)delete MARKS[x.id];else MARKS[x.id]=x.v;});}catch(err){HOST.notice(err.message||String(err));}
  render();const b=[...ROOT.querySelectorAll('.v982-cd')].find(b=>b.dataset.cond===key);if(b)b.focus();}
/* 1.0.990: with several rows selected, a choice made on one of them applies to all the selected rows */
function condSel(btn){const tr=btn.closest('tr[data-row]');if(!tr||!tr.classList.contains('v114-ms'))return null;
  const ks=[...tr.parentNode.querySelectorAll('tr.v114-ms[data-row]')].map(t=>t.dataset.row),rs=ks.map(k=>__d&&__d.rows.find(r=>r.key===k)).filter(Boolean);return rs.length>1?rs:null;}
async function pickConds(rs,c,focusKey){const at=nowIso(),ch=[];
  rs.forEach(r=>{if(c&&r.cond===c&&r.manual)return;if(!c&&!r.ci.m)return;condOps(r,c,at).forEach(x=>ch.push({...x,unit:String(r.unit)}));});
  if(!ch.length){toast('Nothing to change – the selected trucks already have that condition',null,4000);return;}
  const put=k=>ch.map(x=>({s:'marks',put:{id:x.id,v:x[k]}})),set=k=>ch.forEach(x=>{if(x[k]==null)delete MARKS[x.id];else MARKS[x.id]=x[k];});
  try{await Store.commit(put('v'),{action:'fuel condition (several trucks)',units:ch.map(x=>x.unit),trucks:ch.length,period:S.p,condition:c||'automatic'});}catch(err){HOST.notice(err.message||String(err));return;}
  set('v');render();const b=[...ROOT.querySelectorAll('.v982-cd')].find(b=>b.dataset.cond===focusKey);if(b)b.focus();
  toast(n(rs.length)+' selected trucks '+(c?'are now '+c:'reset to automatic'),async()=>{try{await Store.commit(put('prev'),{action:'fuel condition (several trucks) undone',units:ch.map(x=>x.unit),trucks:ch.length,period:S.p});}catch(err){HOST.notice(err.message||String(err));return;}
    set('prev');render();toast('Condition put back for the '+n(rs.length)+' selected trucks',null,4000);},10000);}
function condMenu(btn){const r=__d&&__d.rows.find(r=>r.key===btn.dataset.cond);if(!r)return;const M=condSel(btn),same=M&&M.every(x=>x.cond===M[0].cond)?M[0].cond:null,cur0=M?same:r.cond;
  const el=popAt(btn,(M?`<div class="v990-mh">Change ${n(M.length)} selected trucks</div>`:'')+CONDS.map(c=>`<button role="option" aria-selected="${c===cur0}" data-o="${c}" class="o ${CCLS[c]}"><i class="dot"></i><span>${c}</span>${c===cur0?ico('tick'):''}</button>`).join('')+((M?M.some(x=>x.ci&&x.ci.m):(r.ci&&r.ci.m))?`<button role="option" aria-selected="false" data-o="" class="o v113-auto" title="Remove the saved choice and show what the app calculates for this period">Automatic</button>`:''),'cm');
  el.setAttribute('role','listbox');el.addEventListener('click',e=>{const b=e.target.closest('button[data-o]');if(!b||b.disabled)return;const v=b.dataset.o;closePop();if(M)pickConds(M,v||null,r.key);else pickCond(r.key,v||null);});
  const cur=el.querySelector('[aria-selected="true"]')||el.querySelector('button');setTimeout(()=>cur&&cur.focus(),0);}

/* ---- messages at the bottom right of a window ---- */
function toast(msg,undo,ms,host,extra){host=host&&host.isConnected?host:ROOT;host.querySelectorAll(':scope>.v982-toast').forEach(x=>x.remove());const el=document.createElement('div');el.className='v982-toast';el.setAttribute('role','status');
  el.innerHTML=`${ico('check')}<span>${esc(msg)}</span>${extra?`<button data-e>${esc(extra.label)}</button>`:''}${undo?'<button data-u>Undo</button>':''}<button data-x aria-label="Close">×</button>`;host.appendChild(el);
  const t=setTimeout(()=>{el.classList.add('out');setTimeout(()=>el.remove(),450);},ms||8000);
  el.addEventListener('click',e=>{if(e.target.closest('[data-x]')){clearTimeout(t);el.remove();}else if(e.target.closest('[data-e]')){clearTimeout(t);el.remove();extra.fn();}else if(e.target.closest('[data-u]')){clearTimeout(t);el.remove();Promise.resolve(undo()).catch(err=>HOST.notice(err.message||String(err)));}});}
const RV={g:null};
function undoToast(msg,markId){const prev=MARKS[markId];toast(msg,async()=>{await setMark(markId,null,{action:'fuel review undone',id:markId});loadAll();render();},8000,RV.g&&RV.g.isConnected&&X982()&&X982().isOpen('fuelreview')?RV.g:ROOT);}
function importToast(T,ids){const rb9=BATCHES.filter(b=>ids.includes(b.id)&&b.kind==='purchases'&&b.relay&&b.range);const extra=(rb9.length?' · file'+(rb9.length>1?'s cover ':' covers ')+rb9.map(b=>md(b.range.start)+' – '+md(b.range.end)).join(', '):'')+(T.err.length?' — '+T.err[0]:'')+(T.pend?' · '+T.pend+' not settled yet (left out)':'');
  const msg=!T.files?'Nothing imported'+extra:(!T.neu&&T.ex)?'Nothing new — all '+n(T.ex)+' were already imported'+extra:n(T.neu)+' purchase'+(T.neu===1?'':'s')+' imported'+(T.ex?' · '+n(T.ex)+' already imported':'')+extra;
  toast(msg,ids.length&&PERM.write?async()=>{for(const id of ids.slice().reverse())await undoBatch(id,'Undo import');S.imp=null;render();}:null,T.err.length?16000:rb9.length?14000:8000,null,rb9.length&&PERM.write?{label:'Check export dates…',fn:()=>range119(rb9.map(b=>b.id))}:null);}

/* ---- everything that needs a person: one list, used by the chip and by the window ---- */
const nameKey=nm=>nameTokA(nm).sort().join(' ');
const tcase=s=>String(s||'').toUpperCase(); /* 1.0.986: driver names are shown in capitals */
function reviewItems(){const out=[],U={},Dn={},known=new Map(),kn=nm=>{if(!known.has(nm))known.set(nm,drvKnown(nm));return known.get(nm);};
  for(const x of PURCHASES){if(x.void||notOurs(x))continue;
    if(!x.vehicleId){const u=normUnit(x.unitRaw);if(u)(U[u]=U[u]||[]).push(x);}
    if(x.driver&&!(x.drvId&&RDRV[x.drvId]&&RDRV[x.drvId].pcs)&&!kn(x.driver)){const k=nameKey(x.driver);if(k)(Dn[k]=Dn[k]||{name:x.driver,L:[]}).L.push(x);}}
  const MU=milesUnmatched();Object.keys(MU).forEach(u=>{U[u]=U[u]||[];});
  Object.keys(U).sort((a,b)=>a.localeCompare(b,undefined,{numeric:true})).forEach(u=>out.push({t:'truck',id:'T|'+u,unit:u,L:U[u],M:MU[u]||[]}));
  Object.keys(Dn).sort().forEach(k=>out.push({t:'driver',id:'D|'+k,k,name:Dn[k].name,L:Dn[k].L}));
  const seen=new Set();
  BATCHES.filter(b=>!b.undone&&b.review&&b.review.length).forEach(b=>b.review.forEach(r=>{seen.add(b.name+'|'+r.line);const id='S|'+b.id+'|'+r.line;if(!MARKS[id])out.push({t:'line',id,file:b.name||'',line:r.line,why:r.why});}));
  ((S.imp&&S.imp.review)||[]).forEach(r=>{if(r.unit)return;const m=/^Row (\d+) could not be read: (.*)$/.exec(r.what||'');if(m&&seen.has((r.file||'')+'|'+m[1]))return;const id='F|'+(r.file||'')+'|'+r.what;if(S.impSkip&&S.impSkip.has(id))return;
    out.push(m?{t:'line',id,file:r.file||'',line:+m[1],why:m[2],temp:true}:{t:'file',id,what:r.what,temp:true});});
  return out;}
const unitCore=u=>String(u).toUpperCase().replace(/[\s-]*SUB(UNIT)?\s*$/,'').replace(/[^A-Z0-9]/g,'');
function near(a,b){if(a===b)return 'same number';const la=a.length,lb=b.length;if(Math.abs(la-lb)>1)return '';
  if(la===lb){const d=[];for(let i=0;i<la;i++)if(a[i]!==b[i])d.push(i);if(d.length===1)return 'one digit different';if(d.length===2&&d[1]===d[0]+1&&a[d[0]]===b[d[1]]&&a[d[1]]===b[d[0]])return 'two digits swapped';return '';}
  const s=la<lb?a:b,l=la<lb?b:a;for(let i=0;i<l.length;i++)if(l.slice(0,i)+l.slice(i+1)===s)return la<lb?'a digit missing':'an extra digit';return '';}
function truckHint(it){const c=unitCore(it.unit);if(c.length<3)return null;const drv=new Set(it.L.map(x=>nameKey(x.driver)).filter(Boolean)),cards=new Set(it.L.map(x=>x.drvId||x.card).filter(Boolean)),C=[];
  VEHICLES.forEach(v=>{const why=near(c,unitCore(v.unit));if(!why)return;const o={v,why,sc:why==='same number'?3:1,ev:''};if(v.driver&&drv.has(nameKey(v.driver))){o.sc+=4;o.ev='same driver';}C.push(o);});
  if(!C.length)return null;
  if(C.some(o=>!o.ev)){const ids=new Map(C.map(o=>[o.v.id,o]));for(const x of PURCHASES){if(x.void||!x.vehicleId)continue;const o=ids.get(x.vehicleId);if(!o||o.ev==='same driver')continue;
    if(x.driver&&drv.has(nameKey(x.driver))){o.sc+=4;o.ev='same driver';}else if(!o.ev&&(x.drvId||x.card)&&cards.has(x.drvId||x.card)){o.sc+=2;o.ev='same fuel card';}}}
  C.sort((a,b)=>b.sc-a.sc);if(C.length>1&&C[0].sc===C[1].sc)return null;return {unit:C[0].v.unit,why:C[0].ev||C[0].why};}
function lev(a,b){const m=a.length,k=b.length;if(Math.abs(m-k)>2)return 9;let p=Array.from({length:k+1},(_,i)=>i);for(let i=1;i<=m;i++){const c=[i];for(let j=1;j<=k;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=c;}return p[k];}
function driverHint(it){const a=it.k;if(a.length<5)return null;let best=null,bd=3;HOST.drivers().forEach(p=>{const nm=p.name||[p.first,p.last].join(' '),b=nameKey(nm);if(!b)return;const d=lev(a,b);if(d<bd){bd=d;best=nm;}else if(d===bd)best=null;});return best&&bd<=2?{name:best,why:'spelling'}:null;}
function facts(L,extra){const tx=new Set(L.map(x=>x.ptxn||x.ts+'|'+(x.card||''))).size,ds=[...new Set(L.map(x=>x.date))].sort();
  return [tx+' purchase'+(tx===1?'':'s'),usdC(sum(L,x=>x.netC)),ds.length<=2?ds.map(md).join(' and '):md(ds[0])+' – '+md(ds[ds.length-1]),extra].filter(Boolean).join(' · ');}
const topOf=(L,f)=>{const c={};L.forEach(x=>{const v=f(x);if(v)c[v]=(c[v]||0)+1;});return Object.keys(c).sort((a,b)=>c[b]-c[a])[0]||'';};
function drawReview(g){RV.g=g;g.classList.add('v982-rvw');const items=reviewItems(),ro=PERM.write?'':'disabled',X=X980(),canT=!!(X&&X.canTruck()),canD=!!(X&&X.canDriver());RV.items=items;
  const free=items.filter(i=>i.t==='truck'&&!(i.hint=truckHint(i)));
  const rows=items.map(it=>{let ic,tone,h,sm,hint='',acts='';
    if(it.t==='truck'){ic='truck';tone='w';h=`Truck ${esc(it.unit)} isn't in your truck list`;const dn=topOf(it.L,x=>x.driver);sm=[it.L.length?facts(it.L,dn?'driver '+esc(tcase(dn)):''):'',it.M&&it.M.length?milesFacts(it.M):''].filter(Boolean).join(' · ');const H=it.hint;
      if(H)hint=`<span class="hint">${ico('bulb')}Looks like ${esc(H.unit)} (${esc(H.why)})</span>`;
      acts=(H?`<button class="primary" data-a="use" data-v="${esc(H.unit)}" ${ro}>Use ${esc(H.unit)}</button>`:'')+`<button class="${H?'':'primary'}" data-a="add" ${canT&&PERM.write?'':'disabled'}>Add as new truck</button><button data-a="pick" ${ro}>Pick truck…</button><button data-a="notours" ${ro}>Not ours</button>`;}
    else if(it.t==='driver'){ic='person';tone='b';h=`Driver ${esc(tcase(it.name))} isn't in HR`;const us=[...new Set(it.L.map(x=>normUnit(x.unitRaw)).filter(Boolean))];sm=facts(it.L,us.length?'truck '+esc(us.slice(0,3).join(', '))+(us.length>3?'…':''):'');const H=it.hint=driverHint(it);
      if(H)hint=`<span class="hint">${ico('bulb')}Looks like ${esc(tcase(H.name))} (${esc(H.why)})</span>`;
      acts=(H?`<button class="primary" data-a="dmap" data-v="${esc(H.name)}" ${ro}>Use ${esc(tcase(H.name))}</button>`:'')+`<button class="${H?'':'primary'}" data-a="dadd" ${canD&&PERM.write?'':'disabled'}>Add driver</button><button data-a="dpick" ${ro}>Pick existing</button><button data-a="dign" ${ro}>Ignore name</button>`;}
    else if(it.t==='line'){ic='file';tone='r';h="1 line couldn't be read";sm=[esc(it.file),'line '+it.line,esc(it.why)].filter(Boolean).join(' · ');acts=`<button class="primary" data-a="fix" ${ro}>Fix line</button><button data-a="skip" ${ro}>Skip line</button>`;}
    else{ic='file';tone='r';h='A file was not imported';sm=esc(it.what);acts=`<button data-a="skip">Dismiss</button>`;}
    return `<div class="rv" data-id="${esc(it.id)}"><i class="ic ${tone}">${ico(ic)}</i><div class="tx"><b>${h}</b><small>${sm}</small>${hint}<div class="acts">${acts}</div></div></div>`;}).join('');
  const sc=g.querySelector('.rl'),top=sc?sc.scrollTop:0;
  g.innerHTML=`<div class="rl">${free.length>1&&canT&&PERM.write?`<div class="bulk"><span>${free.length} truck numbers have no close match in your truck list.</span><button data-a="addall">Add all ${free.length} as new trucks</button></div>`:''}${rows||`<div class="none">${ico('check')}<b>Nothing to review</b></div>`}</div>`+
    `<div class="ft">${items.length?'These purchases are already counted in the totals. Resolving one puts it on the right truck or driver. Lines that could not be read are not in the totals. Miles of a truck that is not in the truck list are not counted until it is matched.':'Every imported purchase is matched to a truck and a driver.'}</div>`;
  if(top)g.querySelector('.rl').scrollTop=top;
  if(!g._b){g._b=1;g.addEventListener('click',e=>{const b=e.target.closest('button[data-a]');if(!b||b.disabled)return;const row=b.closest('.rv'),it=row&&(RV.items||[]).find(i=>i.id===row.dataset.id);reviewAct(b.dataset.a,it,b);});}}
async function markDo(id,v,log,msg){try{await setMark(id,v,log);}catch(e){HOST.notice(e.message||String(e));return;}loadAll();render();undoToast(msg,id);}
function reviewAct(a,it,btn){const by={by:S.demoBy,at:nowIso()};
  if(a==='addall'){const L=(RV.items||[]).filter(i=>i.t==='truck'&&!i.hint).map(i=>i.unit);HOST.ask('Add '+L.length+' trucks to the Truck list as active company trucks?\n'+L.join(', ')).then(ok=>{if(!ok)return;const r=X982().addTrucks(L.map(u=>({unit:u})));if(r===null){HOST.notice('The trucks could not be saved.');return;}loadAll();render();toast(r.length+' truck'+(r.length===1?'':'s')+' added to the Truck list',null,8000,RV.g);});return;}
  if(!it)return;
  if(it.t==='truck'){const u=it.unit,n_=it.L.length;
    if(a==='use')return markDo('A|'+u,{to:String(btn.dataset.v),...by},{action:'fuel unit mapped',from:u,to:String(btn.dataset.v),lines:n_},(it.L.length?'Purchases':'Miles')+' moved to truck '+btn.dataset.v);
    if(a==='pick')return pickList(btn,VEHICLES.map(v=>v.unit).sort((x,y)=>x.localeCompare(y,undefined,{numeric:true})),{ph:'Search truck…'},v=>{if(v)markDo('A|'+u,{to:String(v),...by},{action:'fuel unit mapped',from:u,to:String(v),lines:n_},(it.L.length?'Purchases':'Miles')+' moved to truck '+v);});
    if(a==='notours')return markDo('X|'+u,by,{action:'fuel unit marked not ours',unit:u,lines:n_},'Truck '+u+' marked not ours');
    if(a==='add')return truckFix(u);}
  if(it.t==='driver'){const k=it.k,nm=tcase(it.name);
    if(a==='dmap')return markDo('N|'+k,{to:btn.dataset.v,...by},{action:'fuel driver name matched',from:it.name,to:btn.dataset.v},nm+' matched to '+tcase(btn.dataset.v));
    if(a==='dpick')return pickList(btn,HOST.drivers().map(p=>p.name||[p.first,p.last].join(' ')).filter(Boolean).sort(),{ph:'Search driver…'},v=>{if(v)markDo('N|'+k,{to:v,...by},{action:'fuel driver name matched',from:it.name,to:v},nm+' matched to '+tcase(v));});
    if(a==='dign')return markDo('I|'+k,by,{action:'fuel driver name ignored',name:it.name},nm+' ignored');
    if(a==='dadd')return driverFix(it.name,normUnit((it.L[0]||{}).unitRaw));}
  if(a==='skip'){if(it.temp){(S.impSkip=S.impSkip||new Set()).add(it.id);render();return;}return markDo(it.id,by,{action:'fuel unreadable line skipped',file:it.file,line:it.line},'Line skipped');}
  if(a==='fix'){try{X982().focus('fuelpurchases');}catch(e){}openImport('manual');toast('Enter the purchase from '+(it.file||'the file')+', line '+it.line+', by hand. Then use “Skip line” in Needs review.',null,14000);}}
function openReview(){const X=X982();if(!X){return;}X.win('fuelreview','Needs review',{w:640,h:480,draw:drawReview,badge:reviewItems().length||'',esc:()=>{if(POP){closePop(true);return true;}return false;},onClose:()=>{RV.g=null;closePop();}});}

/* ---- one slim chip row under the yellow band ---- */
function dlg119(title,body,onClick){ROOT.querySelectorAll(':scope>.v119-dlg').forEach(x=>x.remove());const el=document.createElement('div');el.className='v119-dlg';el.id='fa9-dlg119';
  el.innerHTML=`<div class="box" role="dialog" aria-label="${esc(title)}"><h4>${esc(title)}<button class="cl" data-a="close" title="Close" aria-label="Close">×</button></h4><div class="bd">${body}</div></div>`;
  const close=()=>el.remove();el.addEventListener('click',e=>{if(e.target===el){close();return;}const b=e.target.closest('[data-a]');if(!b)return;if(b.dataset.a==='close'){close();return;}onClick(b,el,close);});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();close();}});ROOT.appendChild(el);const f=el.querySelector('select,button.primary,button');if(f)try{f.focus({preventScroll:true});}catch(e){}return el;}
/* purchases without a truck number: each can be given to a truck of the PCS list; the choice is a mark with its own history, the purchase itself is not changed */
function assign119(){if(!PERM.write)return;const L=PURCHASES.filter(x=>live(x)&&within(x,S.p)&&!normUnit(x.unitRaw)),T={};L.forEach(x=>{const k=x.ptxn||x.id;(T[k]=T[k]||[]).push(x);});
  const opt='<option value="">Leave unassigned</option>'+VEHICLES.slice().sort((a,b)=>String(a.unit).localeCompare(String(b.unit),undefined,{numeric:true})).map(v=>`<option value="${esc(v.unit)}">${esc(v.unit)}</option>`).join('');
  const rows=Object.entries(T).map(([k,a])=>{const cur=MARKS['T|'+a[0].id];return `<tr data-k="${esc(k)}"><td>${md(a[0].date)}</td><td>${esc(a[0].vendor||'')}${a[0].state?' · '+esc(a[0].state):''}</td><td>${esc(a.map(x=>x.product).join(', '))}</td><td class="num">${galT(sum(a.filter(x=>x.product==='Diesel'),effQtyK))}</td><td class="num">${usdC(sum(a,x=>x.netC))}</td><td><select>${opt.replace('value="'+esc(cur&&cur.to||'\u0000')+'"','value="'+esc(cur&&cur.to||'')+'" selected')}</select></td></tr>`;}).join('');
  dlg119('Purchases without a truck number · '+label(S.p),`<p class="mut">These purchases are counted in Total billed. Choose the truck to count them on that truck too. The purchase itself is not changed; who assigned it and when is kept.</p><table class="mini"><thead><tr><th>Date</th><th>Station</th><th>Products</th><th>Diesel gal</th><th>Billed</th><th>Truck</th></tr></thead><tbody>${rows||'<tr><td colspan="6" class="empty">None in this period.</td></tr>'}</tbody></table><div class="ft"><button data-a="close">Cancel</button><button class="primary" data-a="save">Save</button></div>`,async(b,el,close)=>{
    if(b.dataset.a!=='save')return;const ops=[],log=[];el.querySelectorAll('tr[data-k]').forEach(tr=>{const to=tr.querySelector('select').value;(T[tr.dataset.k]||[]).forEach(x=>{const old=MARKS['T|'+x.id]||null;if((old&&old.to||'')===to)return;
      const hist=[...((old&&old.hist)||[]),...(old?[{to:old.to,by:old.by,at:old.at}]:[])];ops.push({s:'marks',put:{id:'T|'+x.id,v:{to,by:S.demoBy,at:nowIso(),hist}}});log.push({line:x.id,txn:x.ptxn||'',from:(old&&old.to)||'',to});});});
    if(!ops.length){close();return;}
    try{await Store.commit(ops,{action:'fuel purchase assigned to truck',changes:log});}catch(e){HOST.notice(e.message||String(e));return;}
    close();loadAll();render();toast(log.length+' purchase line'+(log.length===1?'':'s')+' assigned');});}
/* typed purchases that look like a Relay purchase: the user decides; a typed purchase is never deleted, only marked "not counted" (with who and when), and can be counted again */
function mdup119(){const inP=PURCHASES.filter(x=>live(x)&&within(x,S.p)),pairs=manualDup119(inP.filter(x=>!MARKS['N|'+x.id])).filter(([x])=>!MARKS['K|'+x.id]),off=inP.filter(x=>MARKS['N|'+x.id]),u=x=>{const v=VEHICLES.find(v=>v.id===x.vehicleId);return v?v.unit:x.unitRaw;};
  const blk=pairs.map(([x,y])=>`<div class="pr" data-id="${esc(x.id)}"><b>Truck ${esc(u(x))} · ${md(x.date)}</b><table class="mini"><thead><tr><th>Source</th><th>Date</th><th>Gallons</th><th>Billed</th></tr></thead><tbody><tr><td>Relay import</td><td>${md(y.date)}${y.ts&&y.ts.length>10?' '+y.ts.slice(11,16):''}</td><td class="num">${galT(y.qtyK)}</td><td class="num">${usdC(y.netC)}</td></tr><tr><td>Typed in PCS</td><td>${md(x.date)}</td><td class="num">${galT(x.qtyK)}</td><td class="num">${usdC(x.netC)}</td></tr></tbody></table><div class="ft"><button data-a="keep">Keep both</button><button class="primary" data-a="relay">Count Relay only</button><span class="mut">the typed one is kept and marked “not counted”, never deleted</span></div></div>`).join('');
  const offH=off.length?`<h5>Typed purchases not counted</h5><table class="mini"><tbody>${off.map(x=>`<tr data-id="${esc(x.id)}"><td>Truck ${esc(u(x))}</td><td>${md(x.date)}</td><td class="num">${galT(x.qtyK)}</td><td class="num">${usdC(x.netC)}</td><td class="mut">by ${esc((MARKS['N|'+x.id]||{}).by||'')}</td><td><button data-a="again">Count again</button></td></tr>`).join('')}</tbody></table>`:'';
  dlg119('Typed purchases and Relay · '+label(S.p),(blk||'<p class="mut">No typed purchase looks like a Relay purchase in this period.</p>')+offH,async(b,el,close)=>{const h=b.closest('[data-id]');if(!h)return;const id=h.dataset.id,a=b.dataset.a,x=PURCHASES.find(p=>p.id===id);
    try{if(a==='keep')await setMark('K|'+id,{by:S.demoBy,at:nowIso()},{action:'fuel typed purchase kept next to Relay',line:id});
      else if(a==='relay')await setMark('N|'+id,{by:S.demoBy,at:nowIso(),qtyK:x&&x.qtyK,netC:x&&x.netC},{action:'fuel typed purchase not counted',line:id,gallonsK:x&&x.qtyK,billedC:x&&x.netC});
      else if(a==='again')await setMark('N|'+id,null,{action:'fuel typed purchase counted again',line:id});
    }catch(e){HOST.notice(e.message||String(e));return;}
    loadAll();render();mdup119();});}
/* the dates an export really covered (a day with no purchases is still "imported" when it is inside them); every change is logged and the old dates are kept on the file record */
function range119(only){const L=BATCHES.filter(b=>!b.undone&&b.kind==='purchases'&&b.range&&b.range.start&&(!only||only.includes(b.id))).sort((a,b)=>a.range.start<b.range.start?1:-1).slice(0,12);
  dlg119('Dates covered by each fuel card file',`<p class="mut">PCS takes the first and the last purchase day of a file as the days it covers. If your export covered more days (for example days when nothing was bought), set them here. Purchases are not changed.</p><table class="mini"><thead><tr><th>File</th><th>Purchases from – to</th><th>Export from</th><th>Export to</th></tr></thead><tbody>${L.map(b=>{const D0=PURCHASES.filter(x=>x.batch===b.id&&!x.void).map(x=>x.date).sort();return `<tr data-b="${esc(b.id)}"><td title="${esc(b.name)}">${esc(String(b.name).slice(0,34))}</td><td>${D0.length?md(D0[0])+' – '+md(D0[D0.length-1]):'–'}</td><td><input type="date" data-f="start" value="${esc(b.range.start)}"${PERM.write?'':' disabled'}></td><td><input type="date" data-f="end" value="${esc(b.range.end)}"${PERM.write?'':' disabled'}></td></tr>`;}).join('')||'<tr><td colspan="4" class="empty">No fuel card file is imported.</td></tr>'}</tbody></table><div class="ft"><button data-a="close">${PERM.write?'Cancel':'Close'}</button>${PERM.write?'<button class="primary" data-a="save">Confirm dates</button>':''}<span class="mut" data-m></span></div>`,async(b,el,close)=>{
    if(b.dataset.a!=='save')return;const ops=[],log=[];let bad='';el.querySelectorAll('tr[data-b]').forEach(tr=>{const B=BATCHES.find(x=>x.id===tr.dataset.b),st=tr.querySelector('[data-f=start]').value,en=tr.querySelector('[data-f=end]').value;if(!B)return;if(!/^\d{4}-\d\d-\d\d$/.test(st)||!/^\d{4}-\d\d-\d\d$/.test(en)||st>en){bad='Check the dates of '+B.name;return;}
      const same=st===B.range.start&&en===B.range.end;if(same&&B.rangeOk)return;ops.push({s:'batches',put:{...B,range:{start:st,end:en},rangeOk:{by:S.demoBy,at:nowIso()},...(same?{}:{rangeHist:[...(B.rangeHist||[]),{...B.range,by:(B.rangeOk&&B.rangeOk.by)||B.by,at:(B.rangeOk&&B.rangeOk.at)||B.at}]})}});log.push({file:B.name,batch:B.id,from:B.range,to:{start:st,end:en}});});
    if(bad){el.querySelector('[data-m]').textContent=bad;return;}if(!ops.length){close();return;}
    try{await Store.commit(ops,{action:'fuel export dates confirmed',changes:log});}catch(e){HOST.notice(e.message||String(e));return;}
    ops.forEach(o=>{const i=BATCHES.findIndex(x=>x.id===o.put.id);if(i>=0)BATCHES[i]=o.put;});close();render();toast('Export dates saved');});}
function chipsHtml(d,nI){const c=[];
  const CV=cov(S.p),PW=S.mode==='week'?'week':S.mode==='month'?'month':'period',dn=x=>dow(x)+' '+md(x);
  const TC=truckCov(d),tcT=TC.n?'\n'+TC.full+' of '+TC.n+' trucks have a miles record for every uploaded day of this '+PW+'.'+(TC.part.length?'\nOnly some days: '+TC.part.join(', '):'')+(TC.none.length?'\nNo miles record: '+TC.none.join(', '):''):'';
  if(CV.mAny)c.push(`<span class="v982-chip ${TC.n&&TC.full<TC.n?'g':'ok'}" id="fa9-covM" title="${esc((CV.mAll?'A miles file covers every day of this '+PW+'.':'Miles are uploaded up to this day. MPG and cost-per-mile checks start when miles and fuel cover the whole '+PW+'.')+tcT)}">${ico('road')}Miles through ${esc(dn(CV.mLast))}${TC.n?' · '+TC.full+' of '+TC.n+' trucks':''}</span>`);
  else c.push(`<button class="v982-chip a" id="fa9-noMiles" title="Miles, $/mi and MPG show “–” until the miles file is uploaded.&#10;Drop the Samsara Truck Mileage file on this window, or click here to choose it.">${ico('warn')}No miles file for this ${PW} · Upload</button>`);
  if(CV.fLast)c.push(`<button type="button" class="v982-chip ok" id="fa9-covF" title="${esc('Click to check the dates each file covers.\n'+(CV.fAll?'Fuel is imported for every day of this '+PW+'.':'Fuel is imported up to this day.')+(CV.byFile?'\nBy the date range of the imported files: '+CV.prov.map(x=>x.k+(x.last?' through '+dn(x.last):' – nothing')).join(' · '):'\nBy the dates of the purchases (no file range is recorded).'))}">${ico('pump')}Fuel through ${esc(dn(CV.fLast))}</button>`);
  (CV.prov||[]).forEach(x=>{const t=todayRT(),ms=x.miss.filter(d2=>d2<t&&(!x.last||d2<x.last||S.p.end<t));if(!ms.length)return;c.push(`<span class="v982-chip r" data-covgap="${esc(x.k)}" title="${esc('No '+x.k+' file covers: '+ms.map(dn).join(', ')+'.\nPurchases of these days may be missing from every total of this '+PW+'.')}">${ico('warn')}${esc(x.k)}: ${ms.length===days(S.p)?'no file for this '+PW:ms.length+' day'+(ms.length>1?'s':'')+' not imported'}</span>`);});
  {const V=vinChanged();if(V.length)c.push(`<span class="v982-chip r" id="fa9-vinChip" title="${esc('The VIN in the truck list is not the one this truck number had when its fuel or miles were imported.\nRecords are kept under the truck number as printed on the statement. Check that the earlier records belong to this truck.\n'+V.map(x=>x.unit+' (first imported '+x.since+')').join(', '))}">${ico('warn')}Truck number reused: ${esc(V.slice(0,3).map(x=>x.unit).join(', '))}${V.length>3?' +'+(V.length-3):''}</span>`);}
  periodMismatch(d).forEach(m=>c.push(`<span class="v982-chip r" title="Weekly report dated ${esc(fmtP(m.summary))} has the fuel totals of ${esc(fmtP(m.matches))}.">${ico('warn')}Weekly report dates look wrong</span>`));
  const nr=reviewItems().length;if(nr)c.push(`<button class="v982-chip a" id="fa9-revChip" title="Open Needs review">${ico('warn')}${nr} need review${ico('chevr')}</button>`);
  if(d.odoNA.length){const why=['These trucks bought fuel but have no miles in the uploaded miles file for this period.'];c.push(`<button class="v982-chip g${S.only&&!S.only.fl?' on':''}" id="fa9-nmChip" title="${esc(why.join('\n'))}\n\n${esc(d.odoNA.map(r=>r.unit).join(', '))}\n${S.only&&!S.only.fl?'Click to show all trucks again.':'Click to show only these trucks.'}">${ico('road')}${d.odoNA.length} truck${d.odoNA.length>1?'s':''} fuelled, no miles${ico('chevr')}</button>`);}
  else if(S.only&&!S.only.fl)S.only=null;
  if(d.flaggedLines.length)c.push(`<button class="v982-chip g" id="fa9-reviewBtn" title="These purchases stay in every total until someone verifies or corrects them.">${ico('rcpt')}${d.flaggedLines.length} purchase${d.flaggedLines.length>1?'s':''} to verify${ico('chevr')}</button>`);
  {const g=d.lines.filter(notOurs);if(g.length)c.push(`<span class="v982-chip g" id="fa9-notOurs" title="Bought on a unit marked “not ours”. These purchases are counted in the Report and in every total.">${g.length} line${g.length>1?'s':''} marked not ours · ${usdC(sum(g,x=>x.netC))} included</span>`);}
  {const md9=manualDup119(PURCHASES.filter(x=>live(x)&&within(x,S.p)&&!MARKS['N|'+x.id])).filter(([x])=>!MARKS['K|'+x.id]).length,nc9=PURCHASES.filter(x=>live(x)&&within(x,S.p)&&MARKS['N|'+x.id]).length;
    if(md9||nc9)c.push(`<button class="v982-chip ${md9?'a':'g'}" id="fa9-mdChip" title="A purchase typed in PCS that has the same truck, day and gallons as a Relay purchase may be the same fill counted twice.&#10;Nothing is removed automatically.">${ico('warn')}${md9?md9+' typed purchase'+(md9>1?'s look':' looks')+' like a Relay line':nc9+' typed purchase'+(nc9>1?'s':'')+' not counted'}${ico('chevr')}</button>`);}
  if(nI)c.push(`<button class="v982-chip v118-idle${S.idle?' on':''}" id="fa9-idleTog" role="switch" aria-checked="${S.idle?'true':'false'}" title="${esc('Idle = nothing bought on a card, a miles record of exactly 0 in this period and nothing to check.\nA truck that bought fuel, drove any miles, has no miles record or needs checking is always shown.')}"><i class="sw"></i>${S.idle?'Idle trucks shown · '+nI:'Show idle trucks · '+nI+' hidden'}</button>`);
  return (c.length?`<div class="v982-chips" id="fa9-chips">${c.join('')}</div>`:'');}

/* ---- truck detail: a normal window ---- */
const UW={key:null,tab:'ov',sel:null,note:null,dirty:false,saved:0,err:''};
const RLAB={FILLED_END:'Filled up at end of week',HALF_TANK:'Ended week on half tank',OTHER_CARD:'Fuelled on another card or cash',TRUCK_CHANGED:'Truck changed',DRIVER_LEFT:'Driver left or swapped',OTHER:'Other'};
const unitTitle=r=>r?(r.unitLevel?'Unit '+r.unit:'Unmatched purchases')+' · '+label(S.p):'Truck';
function wrongs(r){const a=[];let unk=false;r.findings.filter(f=>f.open!==false&&!f.info).forEach(f=>{let t=f.text;
    if(f.code==='NO_FUEL')t='Drove '+n(r.mi,0)+' miles, but no fuel purchases';
    else if(f.code==='INACTIVE_ACTIVITY')t='Marked inactive, but it '+(r.mi>0?'was driven':'bought fuel')+' this '+(S.mode==='week'?'week':'period');
    else if(f.code==='NO_MILES')t='Bought fuel, but no miles'+(r.od&&r.od.why?' ('+r.od.why+')':'');
    else if(f.code==='MPG_LOW'||f.code==='MPG_HIGH')t=(f.code==='MPG_LOW'?'Low':'High')+' purchase MPG: '+n(r.mpg,2)+' (usual range '+RULES.mpgMin.toFixed(1)+' to '+RULES.mpgMax.toFixed(1)+'). Gallons bought ÷ miles of the same days – a fill-up just before or after the period changes it.';
    else if(f.code==='CPM_HIGH')t='Total billed is $'+n(r.cpmA,2)+' per mile (diesel + DEF + other), above $'+RULES.costPerMileMax.toFixed(2);
    else if(f.code==='UNMAPPED'){if(unk)return;unk=true;t='Truck '+r.unit+" isn't in your truck list";}
    a.push({t,txn:f.code==='UNMAPPED'?null:f.txnId});});
  return a;}
function unitState(r){if(UW.sel==null){UW.sel=new Set(r.ex?r.ex.reasons:[]);UW.note=r.ex?r.ex.note||'':'';UW.o=uwSig();UW.dirty=false;UW.err='';}}
/* 1.0.986: "unsaved" only while the reasons or the note really differ from what the window opened with */
function uwSig(){return [...(UW.sel||[])].sort().join('|')+'\n'+String(UW.note||'').trim();}
function uwCalc(){UW.dirty=uwSig()!==UW.o;}
function drawUnit(g){g.classList.add('v982-uw');const d=__d,r=d&&d.rows.find(r=>r.key===UW.key);
  if(!r){g.innerHTML='<div class="none"><b>This truck has no data in the selected period.</b></div>';return;}
  unitState(r);const ro=PERM.write?'':'disabled',W=wip(S.p),cond=condOf(r),dash='<span class="mut">–</span>';
  const who=r.unitLevel?[(r.driver?esc(tcase(r.driver.split(',')[0])):'No driver'),r.v?(r.v.active?'':'marked inactive'):'not in the truck list'].filter(Boolean).join(' · '):'purchases without a truck number';
  const tile=(ic,tone,lab,val,tip)=>`<div class="tl" ${tip?`title="${esc(tip)}"`:''}><i class="ic ${tone}">${ico(ic)}</i><span><small>${lab}</small><b>${val}</b></span></div>`;
  const fuelC=(r.costC==null&&!r.L.length)?null:(r.costC||0)+(r.otherC||0),cpm=ratio(fuelC==null?null:fuelC/100,r.mi);
  const tiles=tile('road','b','Miles',r.mi==null?dash:miT(r.mi),r.m.length?'From the miles file · '+r.m.length+' day'+(r.m.length===1?'':'s'):'No miles uploaded for this period')+
    tile('pump','n','Gallons',r.gK>0?galT(r.gK):dash,'Diesel gallons')+tile('coin','g','Total billed',fuelC==null?dash:usdC(fuelC),r.L.length?'Diesel '+ct(r.costC||0)+' · DEF and other '+ct(r.otherC||0):'')+
    tile('gauge','p','MPG',r.mpg==null?dash:(W?`<span class="mut">${n(r.mpg,2)} so far</span>`:n(r.mpg,2)),cpm==null?'':'Total billed $/mi '+ct(Math.round(cpm*100))+(r.cpm==null?'':' · diesel only $/mi '+ct(Math.round(r.cpm*100))));
  let body='',foot='';
  if(UW.tab==='ov'){const w=wrongs(r);
    body=`<h4>To check</h4>${w.length?w.map(x=>`<p class="wr">${ico('warn')}<span>${esc(x.t)}</span>${x.txn?`<button data-upur="${esc(x.txn)}">Open purchase ›</button>`:''}</p>`).join(''):`<p class="okl">${ico('check')}<span>Nothing to check</span></p>`}`+
      (W&&r.mpg!=null?`<p class="mut sm">${S.mode==='week'?'Week':'Period'} in progress: the MPG and cost-per-mile limits apply once its fuel is fully imported.</p>`:'')+
      `<h4>Reason</h4><div class="rs">${Object.keys(REASONS).map(k=>`<button class="rc${UW.sel.has(k)?' on':''}" data-ur="${k}" aria-pressed="${UW.sel.has(k)}" ${ro}>${UW.sel.has(k)?ico('tick'):''}${RLAB[k]||REASONS[k]}</button>`).join('')}</div>`+
      `<textarea data-unote placeholder="Add a note…" aria-label="Note" ${ro}>${esc(UW.note)}</textarea>${UW.err?`<p class="er">${esc(UW.err)}</p>`:''}`;
    const fresh=Date.now()-UW.saved<1700;
    foot=`<div class="uf"><span>Saving a reason doesn't change any amounts.${r.ex?`<small>Saved by ${esc(r.ex.by||'')} · ${esc((()=>{try{return new Date(r.ex.at).toLocaleString('en-US',{timeZone:'America/New_York',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})}catch(e){return r.ex.at||''}})())}</small>`:''}</span><span class="v988-fb">${PERM.write&&r.unitLevel&&r.v?'<button class="v988-del" data-udel data-v16-detail-delete="1">Delete truck…</button>':''}<button class="primary" data-usave ${PERM.write?'':'disabled'}>${fresh?'Saved':'Save'}</button></span></div>`;
    if(fresh)setTimeout(()=>{const X=X982();if(X&&X.isOpen('fuelunit'))X.redraw('fuelunit');},1750-(Date.now()-UW.saved));}
  else if(UW.tab==='pur'){const L=r.L.slice().sort((a,b)=>a.ts<b.ts?-1:1),tb=(a,ttl)=>a.length?`<h4>${ttl} · ${a.length}</h4><table class="mini"><thead><tr><th>Date</th><th>Time</th><th>Vendor</th><th>City</th><th>State</th><th>Product</th><th class="num">Gallons</th><th class="num">Paid</th><th>Card</th></tr></thead><tbody>${a.map(x=>{const vp=String(x.vendor||'').split(' – ');
        return `<tr><td>${dow(x.date)} ${md(x.date)}</td><td>${x.ts.length>10?esc(tsNice(x.ts).split(', ')[1]||''):''}</td><td>${esc(vp[0]||'')}</td><td>${esc(vp.slice(1).join(' – '))}</td><td>${esc(x.state||'')}</td><td>${x.credit?'Credit':esc(x.product)}</td><td class="num">${x.qtyK?galT(effQtyK(x)):''}</td><td class="num">${usdC(x.netC)}</td><td>${x.card?'…'+esc(String(x.card).slice(-4)):''}</td></tr>`;}).join('')}<tr class="tot"><td colspan="6">Total</td><td class="num">${galT(sum(a,effQtyK))}</td><td class="num">${usdC(sum(a,x=>x.netC))}</td><td></td></tr></tbody></table>`:'';
    body=L.length?tb(L.filter(x=>x.product==='Diesel'),'Diesel')+tb(L.filter(x=>x.product!=='Diesel'),'DEF and other')+`<p><button data-ugo>Open in Purchases ›</button></p>`:`<p class="mut">${r.S.length?'No individual purchase lines: this period comes from a weekly summary.':'No purchases on any card in this period.'}</p>`;}
  else{const anchor=weekOf(S.p.end).start,hist=Array.from({length:8},(_,i)=>{const w={start:plus(anchor,-7*i),end:plus(anchor,-7*i+6)},o=derive(w).rows.find(x=>x.key===r.key)||{};return{w,mi:o.mi??null,g:o.g??null,mpg:o.mpg??null,wip:wip(w),e:EXPLANATIONS[explKey(r.key,w)]};}).reverse(),mx=Math.max(12,...hist.map(h=>h.mpg||0));
    body=`<h4>Last 8 weeks</h4><div class="bars">${hist.map(h=>`<div class="bar" title="${md(h.w.start)}: ${h.mpg==null?'no MPG':n(h.mpg,2)+' MPG'}"><i class="${h.mpg==null?'na':h.wip?'wip':(h.mpg<RULES.mpgMin||h.mpg>RULES.mpgMax)?'out':''}" style="height:${h.mpg==null?2:Math.max(3,Math.round(h.mpg/mx*56))}px"></i><small>${md(h.w.start)}</small></div>`).join('')}</div>`+
      `<table class="mini"><thead><tr><th>Week of</th><th class="num">Miles</th><th class="num">Gallons</th><th class="num">MPG</th><th>Reason</th></tr></thead><tbody>${hist.slice().reverse().map(h=>`<tr><td>${md(h.w.start)}</td><td class="num">${h.mi==null?dash:miT(h.mi)}</td><td class="num">${h.g>0?n(h.g,2):dash}</td><td class="num">${h.mpg==null?dash:n(h.mpg,2)+(h.wip?' <span class="mut">so far</span>':'')}</td><td class="mut">${h.e?esc(h.e.reasons.map(x=>RLAB[x]||REASONS[x]).join('; ')||'Note'):''}</td></tr>`).join('')}</tbody></table>`+
      `<h4>Truck</h4><div class="kv"><span>VIN</span><b>${r.v&&r.v.vin?esc(r.v.vin):dash}</b><span>Truck list</span><b>${r.v?(r.v.active?'Active':'Marked inactive'):'Not in the truck list'}</b><span>Driver</span><b>${r.driver?esc(tcase(r.driver)):dash}</b><span>$/mi this period</span><b>${cpm==null?dash:'$'+n(cpm,2)}</b></div>`;}
  const sc=g.querySelector('.ub'),top=sc?sc.scrollTop:0;
  g.innerHTML=`<div class="uh"><b class="un">${esc(r.unit)}</b><span class="ud">${who}</span><span class="sp"></span><span class="v982-cd static ${CCLS[cond]}"><i class="dot"></i><span>${cond}</span></span></div><div class="ut">${tiles}</div>`+
    `<div class="tabs utabs" role="tablist">${[['ov','Overview'],['pur','Purchases · '+r.L.length],['hist','History']].map(([k,l])=>`<button class="tab${UW.tab===k?' active':''}" role="tab" aria-selected="${UW.tab===k}" data-ut="${k}">${l}</button>`).join('')}</div><div class="ub">${body}</div>${foot}`;
  if(top)g.querySelector('.ub').scrollTop=top;
  if(!g._b){g._b=1;
    g.addEventListener('input',e=>{if(e.target.matches('[data-unote]')){UW.note=e.target.value;uwCalc();}});
    g.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const X=X982();
      if(b.dataset.ut){UW.tab=b.dataset.ut;X.redraw('fuelunit');return;}
      if(b.dataset.ur){const k=b.dataset.ur;if(UW.sel.has(k))UW.sel.delete(k);else UW.sel.add(k);uwCalc();UW.err='';X.redraw('fuelunit');return;}
      if(b.dataset.upur){X.focus('fuelpurchases');openChild({type:'purchase',id:b.dataset.upur});return;}
      if('ugo' in b.dataset){const rr=__d&&__d.rows.find(x=>x.key===UW.key);X.focus('fuelpurchases');S.q=rr?String(rr.unit).toLowerCase():'';switchTab('purchases');return;}
      if('udel' in b.dataset){truckAsk(UW.key,true);return;}
      if('usave' in b.dataset){const note=String(UW.note||'').trim(),reasons=Object.keys(REASONS).filter(k=>UW.sel.has(k));
        if(reasons.includes('OTHER')&&!note){UW.err='“Other” needs a note.';X.redraw('fuelunit');const t=g.querySelector('[data-unote]');if(t)t.focus();return;}
        const k=explKey(UW.key,S.p),val={reasons,note,by:S.demoBy,at:now()};
        saveNote('E',k,val,'explanation').then(()=>{EXPLANATIONS[k]=val;UW.dirty=false;UW.err='';UW.saved=Date.now();UW.sel=null;render();}).catch(err=>HOST.notice('Not saved. '+(err.message||err)));return;}});}}
function openUnit(key,focus){const X=X982();if(!X)return false;const go=()=>{UW.key=key;UW.tab=focus==='pur'?'pur':focus==='hist'?'hist':'ov';UW.sel=null;UW.dirty=false;UW.err='';UW.pk=S.p.start+S.p.end;S.sel=key;
    const r=__d&&__d.rows.find(r=>r.key===key);
    X.win('fuelunit',unitTitle(r),{w:660,h:560,draw:drawUnit,badge:'',esc:()=>{if(POP){closePop(true);return true;}return false;},
      canClose:()=>{if(!UW.dirty)return true;HOST.ask('You have unsaved changes for this truck. Close without saving?').then(ok=>{if(ok){UW.dirty=false;X.close('fuelunit',true);}});return false;},onClose:()=>{UW.key=null;UW.sel=null;UW.dirty=false;}});
    ROOT.querySelectorAll('tr[data-row]').forEach(t=>t.classList.toggle('f9sel',t.dataset.row===key));};
  if(UW.dirty&&UW.key&&UW.key!==key&&X.isOpen('fuelunit')){HOST.ask('You have unsaved changes for the open truck. Discard them?').then(ok=>{if(ok)go();});return true;}
  go();return true;}
{const base=openChild;openChild=function(c){if(c&&c.type==='truck'&&openUnit(c.key,c.focus))return;return base(c);};}
function syncWins(){const X=X982();if(!X)return;
  if(X.isOpen('fuelreview'))X.setTitle('fuelreview','Needs review',reviewItems().length||'');
  if(X.isOpen('fuelunit')&&UW.key){const pk=S.p.start+S.p.end;if(UW.pk!==pk){UW.pk=pk;if(!UW.dirty)UW.sel=null;}
    const ae=document.activeElement,typing=UW.dirty&&ae&&ae.matches&&ae.matches('[data-unote]');if(!typing)X.setTitle('fuelunit',unitTitle(__d&&__d.rows.find(r=>r.key===UW.key)),'');}}
{const base=render;render=function(){closePop();base();try{syncWins();}catch(e){console.error(e);}};}
CLEAN.push(()=>{closePop();});

/* ---- clicks in the Fuel window ---- */
ROOT.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(!b)return;const id=fid(b);
  if(b.classList.contains('v982-cd')){e.stopPropagation();e.preventDefault();if(POP&&POP.anchor===b)closePop();else condMenu(b);return;}
  if(b.classList.contains('v982-adrv')){e.stopPropagation();e.preventDefault();const unit=b.dataset.adrv;
    pickList(b,HOST.drivers().filter(p=>!/inactive|terminated/i.test(p.status||'')).map(p=>p.name||[p.first,p.last].join(' ')).filter(Boolean).sort(),{ph:'Search driver…',extra:'Add a new driver…'},v=>{
      const set=nm=>{if(!nm)return;if(!X982().setTruckDriver(unit,nm)){HOST.notice('The driver could not be saved on truck '+unit+'.');return;}loadAll();render();toast(tcase(nm)+' is now the driver of truck '+unit);};
      if(v)set(v);else{const X=X980();if(X&&X.canDriver())X.addDriver('',unit,nm=>{DRVIX=null;set(nm);});else HOST.notice('Adding drivers is not available to your account.');}});return;}
  if(id==='revChip'){e.stopPropagation();openReview();return;}
  if(id==='noMiles'){e.stopPropagation();milesPick();return;}
  if(id==='covF'){e.stopPropagation();range119();return;}
  if(id==='flChip'){e.stopPropagation();S.only=S.only?null:{p:S.p.start+S.p.end,fl:1,keys:new Set(__d.C.matched.keys)};S.filter='all';render();return;}
  if(id==='asgBtn'){e.stopPropagation();assign119();return;}
  if(id==='mdChip'){e.stopPropagation();mdup119();return;}
  if(id==='nmChip'){e.stopPropagation();S.only=S.only?null:{p:S.p.start+S.p.end,keys:new Set(__d.odoNA.map(r=>r.key))};render();return;}
},true);

/* ============================ 1.0.985 ============================
   Fuel > Report: right-click menu on a row (header, icons, key hints) and "Delete purchases…" for the shown period. */
Object.assign(IC,{mdet:'<path d="M9 4.5h6v3H9z"/><path d="M9 6H6.5v14H11"/><path d="M15 6h2.5v4.5"/><circle cx="15.5" cy="16" r="3"/><path d="M17.8 18.3L20 20.5"/>',
  mnote:'<path d="M4.5 5.5h15v10h-9l-4 3.5v-3.5h-2z"/><path d="M12 8v5M9.5 10.5h5"/>',mbars:'<path d="M5 20v-7h4v7zM10 20V5h4v15zM15 20v-10h4v10z"/>',
  mmap:'<path d="M4 6.5l5-2 6 2 5-2v13l-5 2-6-2-5 2z"/><path d="M9 4.5v13M15 6.5v13"/>',mcopy:'<rect x="8.5" y="8.5" width="11" height="11" rx="2"/><path d="M5 15.5V6.5a2 2 0 0 1 2-2h9"/>',
  mtrash:'<path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 13h9l1-13"/><path d="M10 10.5v6M14 10.5v6"/>'});
const RM={row:null,geo:''};
const rmLines=r=>r?r.L.filter(x=>!x.void&&x.batch!=='pcs-live'):[];
const rmTx=L=>new Set(L.map(x=>x.ptxn||x.ts+'|'+(x.card||''))).size;
const rmHost=()=>ROOT.closest('.mdi-child')||document.body;
const rmGeo=()=>{const r=rmHost().getBoundingClientRect();return [r.left,r.top,r.width,r.height].map(Math.round).join(',');};
function rmRun(a,k){const m=$('ctx');m.innerHTML=`<button data-ctx="${a}" data-key="${esc(k)}"></button>`;m.firstChild.click();m.innerHTML='';m.hidden=true;}   /* the same code the old menu ran */
function rowMenu(tr,x,y){const key=tr.dataset.row,r=__d&&__d.rows.find(r=>r.key===key);if(!r)return;closePop();rmCloseAsk();
  S.sel=key;ROOT.querySelectorAll('tr[data-row]').forEach(t=>{t.classList.toggle('f9sel',t===tr);t.classList.remove('v982-off');});
  const L=rmLines(r),it=(a,ic,lab,hint,cls,dis,tip)=>`<button class="o ${cls||''}" role="menuitem" data-o="${a}" data-v16-detail-delete="1" ${dis?'disabled':''} ${tip?`title="${esc(tip)}"`:''}>${ico(ic)}<span>${lab}</span>${hint?`<kbd>${hint}</kbd>`:''}</button>`;
  const host=rmHost(),el=document.createElement('div');el.className='v982-pop v985-rm';el.setAttribute('role','menu');el.setAttribute('aria-label','Truck '+r.unit);
  el.innerHTML=`<div class="hd"><b>${esc(r.unit)}</b><span>${esc(tcase(r.driver||(r.drivers||[]).join(', '))||'No driver')}</span></div>`+
    it('audit','mdet','Open details','Enter')+it('note','mnote','Add reason or note')+'<hr>'+it('pur','pump','Show purchases')+it('hist','mbars','MPG history')+it('mil','mmap','Show state mileage')+'<hr>'+it('copy','mcopy','Copy unit number','Ctrl+C')+
    (PERM.write?'<hr>'+it('del','mtrash',L.length?'Delete purchases…':'Delete purchases…',L.length?'Del':'','dng',!L.length,L.length?'':'No purchases in this period')+(L.length?'':'<p class="mut">No purchases in this period</p>')+(r.unitLevel&&r.v?it('deltruck','mtrash','Delete truck '+esc(r.unit)+'…','','dng'):''):'');
  host.appendChild(el);const hr=host.getBoundingClientRect(),w=el.offsetWidth,h=el.offsetHeight,fr=(ROOT.closest('.mdi-child')?hr:ROOT.getBoundingClientRect());
  let px=x-hr.left,py=y-hr.top;px=Math.max(4,Math.min(px,fr.right-hr.left-w-4));py=Math.max(4,Math.min(py,fr.bottom-hr.top-h-4));el.style.left=px+'px';el.style.top=py+'px';
  POP={el,anchor:null,row:tr};RM.geo=rmGeo();setTimeout(()=>document.addEventListener('pointerdown',popOut,true),0);
  const B=()=>[...el.querySelectorAll('button[data-o]:not(:disabled)')];
  el.addEventListener('keydown',e=>{const b=B(),i=b.indexOf(document.activeElement);
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();e.stopPropagation();const k=e.key==='ArrowDown'?(i+1)%b.length:(i<=0?b.length-1:i-1);b[k].focus();}
    else if(e.key==='Home'||e.key==='End'){e.preventDefault();b[e.key==='Home'?0:b.length-1].focus();}
    else if(e.key==='Tab'){e.preventDefault();closePop();try{tr.focus();}catch(x){}}
    else if(e.key==='Delete'&&PERM.write&&L.length){e.preventDefault();e.stopPropagation();closePop();rmAsk(key);}});
  el.addEventListener('contextmenu',e=>e.preventDefault());
  el.addEventListener('click',e=>{const b=e.target.closest('button[data-o]');if(!b||b.disabled)return;const a=b.dataset.o;closePop();
    if(a==='del')return rmAsk(key);
    if(a==='deltruck')return truckAsk(key);
    if(a==='copy')return rmRun('copy',String(r.unit));
    if(a==='note'){rmRun('audit',key);setTimeout(()=>{const t=document.querySelector('.mdi-child[data-mdi-key="fuelunit"] [data-unote]');if(t)t.focus();},350);return;}
    rmRun(a,key);});
  setTimeout(()=>{const b=B()[0];if(b)b.focus();},0);}
/* the menu closes when the table scrolls or the window moves or changes size */
ROOT.addEventListener('scroll',()=>{if(POP&&POP.el.classList.contains('v985-rm'))closePop();},true);
ROOT.addEventListener('wheel',()=>{if(POP&&POP.el.classList.contains('v985-rm'))closePop();},{capture:true,passive:true});
setInterval(()=>{if(POP&&POP.el.classList.contains('v985-rm')&&(!ROOT.isConnected||rmGeo()!==RM.geo))closePop();if(RM.ask&&!ROOT.isConnected)rmCloseAsk();},200);
ROOT.addEventListener('contextmenu',e=>{const t=e.target;if(!t.closest||t.closest('input,textarea,select,[contenteditable=""],[contenteditable="true"]'))return;   /* text fields keep the browser menu */
  const tr=t.closest('#fa9-gridwrap tr[data-row]');if(!tr||S.tab!=='report')return;e.preventDefault();e.stopImmediatePropagation();
  let x=e.clientX,y=e.clientY;if(!x&&!y){const r=tr.getBoundingClientRect();x=r.left+60;y=r.bottom-2;}rowMenu(tr,x,y);},true);
const rmSelRow=()=>{const a=document.activeElement;if(a&&a.matches&&a.matches('#fa9-gridwrap tr[data-row]'))return a;return S.sel?[...ROOT.querySelectorAll('#fa9-gridwrap tr[data-row]')].find(t=>t.dataset.row===S.sel)||null:null;};
ROOT.addEventListener('keydown',e=>{if(S.tab!=='report'||POP||RM.ask)return;const t=e.target;if(t.closest&&t.closest('input,textarea,select,[contenteditable=""],[contenteditable="true"],.v982-cd'))return;
  const menuKey=e.key==='ContextMenu'||(e.shiftKey&&e.key==='F10'),del=e.key==='Delete',cp=(e.ctrlKey||e.metaKey)&&!e.shiftKey&&!e.altKey&&e.key.toLowerCase()==='c';if(!menuKey&&!del&&!cp)return;
  const tr=rmSelRow();if(!tr)return;const r=__d&&__d.rows.find(r=>r.key===tr.dataset.row);if(!r)return;
  if(cp){if(String(window.getSelection&&window.getSelection()||'').trim())return;e.preventDefault();rmRun('copy',String(r.unit));toast('Unit number '+r.unit+' copied',null,2500);return;}
  e.preventDefault();e.stopPropagation();
  if(menuKey){tr.scrollIntoView({block:'nearest'});const b=tr.getBoundingClientRect();rowMenu(tr,b.left+60,b.bottom-2);return;}
  if(del&&PERM.write&&rmLines(r).length)rmAsk(r.key);},true);

/* ---- Delete purchases… : only this truck's purchases inside the period shown ---- */
function rmCloseAsk(){if(!RM.ask)return;const a=RM.ask;RM.ask=null;a.el.remove();document.removeEventListener('keydown',a.key,true);}
function rmAsk(key){const r=__d&&__d.rows.find(r=>r.key===key);if(!r||!PERM.write)return;const L=rmLines(r);if(!L.length)return;rmCloseAsk();
  const nT=rmTx(L),amt=usdC(sum(L,x=>x.netC)),p={...S.p},host=rmHost(),el=document.createElement('div');el.className='v985-ask';el.setAttribute('role','alertdialog');el.setAttribute('aria-label','Delete purchases?');
  el.innerHTML=`<header>Delete purchases?</header><p>This removes ${n(nT)} fuel purchase${nT===1?'':'s'} (${amt}) for truck ${esc(r.unit)} in ${esc(label(p))}. The truck itself stays.</p><footer><button data-c>Cancel</button><button class="dng" data-d data-v16-detail-delete="1">Delete</button></footer>`;
  host.appendChild(el);const hr=host.getBoundingClientRect(),fr=ROOT.getBoundingClientRect(),tr=[...ROOT.querySelectorAll('#fa9-gridwrap tr[data-row]')].find(t=>t.dataset.row===key);
  let x=fr.left+fr.width/2-el.offsetWidth/2,y=fr.top+fr.height/2-el.offsetHeight/2;if(tr){const b=tr.getBoundingClientRect();y=Math.min(Math.max(b.bottom+8,fr.top+8),fr.bottom-el.offsetHeight-8);}
  el.style.left=Math.max(4,x-hr.left)+'px';el.style.top=Math.max(4,y-hr.top)+'px';
  const keyh=e=>{if(!RM.ask)return;if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();rmCloseAsk();if(tr&&tr.isConnected)tr.focus();}
    else if(e.key==='Tab'){e.preventDefault();const b=[...el.querySelectorAll('button')],i=b.indexOf(document.activeElement);b[(i+1)%b.length].focus();}
    else if(!el.contains(e.target)&&e.key!=='Shift'&&e.key!=='Control'&&e.key!=='Alt'){e.preventDefault();e.stopImmediatePropagation();}};
  document.addEventListener('keydown',keyh,true);RM.ask={el,key:keyh};
  el.querySelector('[data-c]').addEventListener('click',()=>{rmCloseAsk();if(tr&&tr.isConnected)tr.focus();});
  el.querySelector('[data-d]').addEventListener('click',()=>{rmCloseAsk();rmDelete(r.unit,L.map(x=>x.id),p,nT,amt);});
  setTimeout(()=>el.querySelector('[data-c]').focus(),0);}
async function rmDelete(unit,ids,p,nT,amt){const v={by:S.demoBy,at:nowIso(),reason:'deleted from the report: truck '+unit+', '+label(p)},X=PURCHASES.filter(x=>ids.includes(x.id)&&!x.void);if(!X.length)return;
  try{await Store.commit(X.map(x=>({s:'purchases',put:{...x,void:v}})),{action:'fuel purchases deleted for a truck',unit:String(unit),period:p,purchases:nT,lines:X.length,amount:amt});}catch(err){HOST.notice(err.message||String(err));return;}
  X.forEach(x=>{x.void=v;});S.dirty=false;try{loadAll();}catch(e){}render();
  toast(n(nT)+' purchase'+(nT===1?'':'s')+' ('+amt+') deleted for truck '+unit,async()=>{const Y=PURCHASES.filter(x=>ids.includes(x.id)&&x.void&&x.void.at===v.at);if(!Y.length)return;
    await Store.commit(Y.map(x=>{const c={...x};delete c.void;return {s:'purchases',put:c};}),{action:'fuel purchases restored for a truck (undo)',unit:String(unit),period:p,purchases:nT,lines:Y.length,amount:amt});
    Y.forEach(x=>{delete x.void;});try{loadAll();}catch(e){}render();toast(n(nT)+' purchase'+(nT===1?'':'s')+' restored for truck '+unit,null,4000);},10000);}

/* ============================ 1.0.988 ============================
   Delete a truck from the Truck list (right-click menu and the truck window). Purchases and mileage history are never touched. */
function truckAsk(key,inWin){const r=__d&&__d.rows.find(r=>r.key===key),X=X982();if(!r||!r.unitLevel||!r.v||!PERM.write||!X||!X.deleteTruck)return;rmCloseAsk();closePop();
  const unit=String(r.unit),k=X.truckLinks(unit)||{loads:0,wos:0},linked=k.loads||k.wos,nP=PURCHASES.filter(x=>!x.void&&((r.v.id!=null&&x.vehicleId===r.v.id)||String(x.unitRaw||'').trim()===unit)).length;
  const parts=[k.loads?n(k.loads)+' load'+(k.loads===1?'':'s'):'',k.wos?n(k.wos)+' work order'+(k.wos===1?'':'s'):''].filter(Boolean).join(' and ');
  const uw=inWin&&document.querySelector('.mdi-child[data-mdi-key="fuelunit"]'),host=uw||rmHost(),el=document.createElement('div');el.className='v985-ask v988-ask';el.setAttribute('role','alertdialog');
  el.setAttribute('aria-label',linked?'This truck can’t be deleted':'Delete truck '+unit+'?');
  el.innerHTML=linked?`<header>Truck ${esc(unit)} can’t be deleted</header><p>It is used on ${parts}. Mark it inactive instead.</p><footer><button data-c>OK</button></footer>`
    :`<header>Delete truck ${esc(unit)}?</header><p>This removes truck <b>${esc(unit)}</b> from the truck list everywhere in the app, so it no longer shows in Fuel.</p><p class="sm">${nP?`Its ${n(nP)} fuel purchase line${nP===1?'':'s'} stay${nP===1?'s':''} and will show as “not in the truck list”.`:'It has no fuel purchases, loads or work orders.'} Saved mileage history is not touched. You can undo right after.</p><footer><button data-c>Cancel</button><button class="dng" data-d data-v16-detail-delete="1">Delete truck</button></footer>`;
  host.appendChild(el);const hr=host.getBoundingClientRect(),fr=uw?hr:ROOT.getBoundingClientRect(),tr=uw?null:[...ROOT.querySelectorAll('#fa9-gridwrap tr[data-row]')].find(t=>t.dataset.row===key);
  let x=fr.left+fr.width/2-el.offsetWidth/2,y=fr.top+fr.height/2-el.offsetHeight/2;if(tr){const b=tr.getBoundingClientRect();y=Math.min(Math.max(b.bottom+8,fr.top+8),fr.bottom-el.offsetHeight-8);}
  el.style.left=Math.max(4,x-hr.left)+'px';el.style.top=Math.max(4,y-hr.top)+'px';
  const back=()=>{if(tr&&tr.isConnected)tr.focus();};
  const keyh=e=>{if(!RM.ask)return;if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();rmCloseAsk();back();}
    else if(e.key==='Tab'){e.preventDefault();const b=[...el.querySelectorAll('button')],i=b.indexOf(document.activeElement);b[(i+1)%b.length].focus();}
    else if(!el.contains(e.target)&&e.key!=='Shift'&&e.key!=='Control'&&e.key!=='Alt'){e.preventDefault();e.stopImmediatePropagation();}};
  document.addEventListener('keydown',keyh,true);RM.ask={el,key:keyh};
  el.querySelector('[data-c]').addEventListener('click',()=>{rmCloseAsk();back();});
  const d=el.querySelector('[data-d]');if(d)d.addEventListener('click',()=>{rmCloseAsk();truckDelete(unit);});
  setTimeout(()=>el.querySelector('[data-c]').focus(),0);}
function truckLog(action,unit){try{return Store.commit([],{action,unit:String(unit)}).catch(()=>{});}catch(e){return Promise.resolve();}}
function truckDelete(unit){const X=X982(),r=X.deleteTruck(unit);
  if(!r||!r.ok){HOST.notice(r&&r.err==='linked'?'Truck '+unit+' is used on a load or a work order, so it can’t be deleted. Mark it inactive instead.':r&&r.err==='gone'?'Truck '+unit+' is no longer in the truck list.':'The truck could not be deleted – nothing was changed.');return;}
  truckLog('truck deleted from the Truck list (from Fuel)',unit);
  try{if(X.isOpen('fuelunit')&&UW.key&&UW.key==='T:'+unit){UW.dirty=false;X.close('fuelunit',true);}}catch(e){}
  if(S.sel==='T:'+unit)S.sel=null;try{loadAll();}catch(e){}render();
  toast('Truck '+unit+' deleted from the truck list',()=>{if(!X.restoreTruck(r.rec,r.at)){HOST.notice('Truck '+unit+' could not be put back.');return;}
    truckLog('truck put back in the Truck list (undo)',unit);try{loadAll();}catch(e){}render();toast('Truck '+unit+' is back in the truck list',null,4000);},10000);}

/* ---------------------------------- start-up for one open Fuel window ---------------------------------- */
ROOT.addEventListener('click',e=>{const c=e.target.closest('[data-dclose]');if(c){const d=c.closest('dialog');if(d)d.close();return;}
  const b=e.target.closest('button'),id=b&&fid(b);
  if(id==='liveEdit'||id==='liveDel'){const x=PURCHASES.find(x=>x.id===(S.child&&S.child.id));if(x&&x.live){if(id==='liveEdit')HOST.editLive(x.live);else HOST.deleteLive(x.live);}}});
/* a purchase that was entered in PCS keeps its own PCS form for editing and deleting */
{const base=drawChild;drawChild=function(){base();const c=S.child;if(c&&c.type==='purchase'){const x=PURCHASES.find(x=>x.id===c.id);
  if(x&&x.batch==='pcs-live'&&x.live&&!$('liveEdit'))$('cbody').insertAdjacentHTML('afterbegin',`<div class="row" style="margin-bottom:8px"><button id="fa9-liveEdit" ${PERM.write?'':'disabled'}>Edit this purchase</button><button id="fa9-liveDel" ${PERM.write?'':'disabled'}>Delete</button><span class="saved">Entered in PCS · price × gallons, no billed amount on record</span></div>`);}};}
function escStep(){        /* one Esc = one step back; returns true when something was closed */
  if(RM.ask){rmCloseAsk();return true;}if(POP){const rw=POP.row;closePop(true);if(rw&&rw.isConnected)try{rw.focus();}catch(e){}return true;}
  const pv=ROOT.querySelector('.v980-dlg')||ROOT.querySelector('.v980-pv'); if(pv){pv.remove();return true;}
  const dl=[...ROOT.querySelectorAll('dialog[open]')].pop(); if(dl){dl.close();return true;}
  if(S.q||($('search')&&$('search').value)){S.q='';$('search').value='';render();return true;}
  for(const m of ['ctx','eyeMenu','printMenu']) if(!$(m).hidden){$(m).hidden=true;return true;}
  if(S.child){openChild(null);return true;}
  if(S.fin){S.fin=false;render();return true;}
  if(S.sel||S.selP){S.sel=null;S.selP=null;ROOT.querySelectorAll('tr.f9sel').forEach(t=>t.classList.remove('f9sel'));return true;}
  return false;}
const API={SHORT,setMark,cat119,manualDup119,range119,assign119,mdup119,MARKS,idle118,vis118,sets118,head118,band,finCmp,LOADS115,PV115,PV,openPreview,emptyOn116,latest116,purTable,purDraw,stRecs,stMonths,stPicks,stPartial,RDRV,cov,covDays,condInfo,condOps,truckCov,vinChanged,vinOps,fuelScope,pickCond,WEEKLY_ON,milesKind,milesRead,periodMismatch,S,derive,PURCHASES,MILEAGE,VEHICLES,SUMMARIES,BATCHES,AUDIT,EXPLANATIONS,VERIFIED,CORRECTIONS,render,openChild,Store,IM,PERM,loadAll,reload,parseCSV,readXLSX,parseDate,decToInt,weeklyFromPdf,buildPreview,commitImport,undoBatch,readChosenFile,autoImport,MARKS,band,openPreview,PV,pvDoc,RULES,finData,finHtml,rowMenu,rmAsk,rmLines,wip,reviewItems,openReview,openUnit,UW,truckHint,driverHint,toast,relayPdfRows,truckFix,driverFix,drvKnown,condOf,drawImport,fromLivePurchase,summaryPlan,escStep,savePrefs,get d(){return __d;},root:ROOT,ready:false,
  show(tab){if(tab&&tab!==S.tab)switchTab(tab);},
  unmount(){CLEAN.splice(0).forEach(f=>{try{f();}catch(e){}});try{ROOT.querySelectorAll('dialog[open]').forEach(d=>d.close());}catch(e){}ROOT.replaceChildren();API.ready=false;}};
if($('rulesTxt'))$('rulesTxt').textContent='A truck is marked Review when: purchase MPG is below '+RULES.mpgMin.toFixed(1)+' or above '+RULES.mpgMax.toFixed(1)+'; fuel cost is above $'+RULES.costPerMileMax.toFixed(2)+' per mile; it has '+RULES.noFuelMinMiles+' miles or more and no fuel; it has fuel and no mileage; it bought more than '+n(RULES.periodGallonsPerWeek,0)+' gallons in a week; one purchase is over '+RULES.singlePurchaseGallons+' gallons, looks like a duplicate or is not matched to a truck; the truck is inactive but has activity; or the weekly report itself says it needs checking.';
loadAll();
S.mode=PREF.mode==='month'||PREF.mode==='custom'?PREF.mode:'week';
S.mode='week';S.p=weekOf(todayRT());   /* 1.0.980: the window always opens on the current Eastern week */   /* first opening: the newest week that has data; afterwards the user's last period */
if(PREF.hid)Object.assign(S.hid,PREF.hid); if(PREF.cw)Object.assign(S.cw,PREF.cw);
if(HOST.startTab&&['report','purchases','mileage'].includes(HOST.startTab)){S.tab=HOST.startTab;S.sort=S.tab==='report'?'priority':S.tab==='purchases'?'ts':'unit';}
/* ---- drop a file anywhere on the Fuel window: the import opens and reads it at once ---- */
(function(){let n=0;const has=e=>e.dataTransfer&&[...(e.dataTransfer.types||[])].includes('Files'),veil=document.createElement('div');
  veil.className='v978-drop';veil.hidden=true;veil.innerHTML='<div><b>Drop the files to import them</b><span>Relay report, Excel, CSV or PDF</span></div>';ROOT.appendChild(veil);
  const show=v=>{veil.hidden=!v;};
  ROOT.addEventListener('dragenter',e=>{if(!has(e))return;e.preventDefault();n++;show(true);});
  ROOT.addEventListener('dragover',e=>{if(!has(e))return;e.preventDefault();e.dataTransfer.dropEffect=PERM.write?'copy':'none';});
  ROOT.addEventListener('dragleave',e=>{if(!has(e))return;n=Math.max(0,n-1);if(!n)show(false);});
  ROOT.addEventListener('drop',e=>{if(!has(e))return;e.preventDefault();e.stopPropagation();n=0;show(false);const f=e.dataTransfer.files;if(!f||!f.length)return;
    autoImport([...f]);});
})();
/* ---- 1.0.979: Period-and-filters button, Ask AI button ---- */
S.pbar=PREF.pbar!==false;
{const ai=()=>window.AIW&&typeof window.AIW.toggle==='function'?window.AIW:null,aiMark=()=>{try{$('aiBtn').classList.toggle('on',!!(ai()&&ai().isOpen('fuel')));}catch(e){}};
 if(!ai())$('aiBtn').hidden=true;
 ROOT.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(!b)return;
   if(b.id==='fa9-pbarBtn'){S.pbar=S.pbar===false;render();return;}
   if(b.id==='fa9-aiBtn'){try{ai()&&ai().toggle('fuel');}catch(err){}setTimeout(aiMark,60);return;}
   if(b.id==='fa9-eyeBtn')setTimeout(()=>menuAt('eyeMenu','eyeBtn'),0);});
 const t=setInterval(aiMark,700);CLEAN.push(()=>clearInterval(t));}
render(); API.ready=true;
return API;

}
return {mount(root,host){if(CUR)try{CUR.unmount();}catch(e){}CUR=mount(root,host);return CUR;},unmount(){if(CUR){try{CUR.unmount();}catch(e){}CUR=null;}},get cur(){return CUR;}};
})();
