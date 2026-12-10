"""1.0.976 - Maintenance Reports > Mileage: three views behind the existing Mileage History button: Odometer | Distance | By State.

Additive only.
- Odometer is the existing Mileage screen, produced by the existing code; this module only adds the row of view buttons above
  the existing History row.
- Distance and By State READ the odometer history PCS already saves (db.mileHist) and the state-mileage records of the Fuel
  window. They never write to the history, to the Truck Database or to the cloud, they start no timer and make no network call.
- The automatic odometer update from Samsara, the daily history record and the sync rules are not touched.
- One calculation (PCSMILE.calc) gives the miles of a period; the Fuel window uses the same one.
"""
import os

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

CSS = r"""
.v976m-v{padding-bottom:5px!important;border-bottom:0!important}.v976m-v+.v33h-bar{padding-top:0!important}
.v976m-seg{display:inline-flex;border:1px solid #cfd6de;border-radius:14px;overflow:hidden}
.v976m-seg button{border:0;background:#fff;padding:4px 12px;font:12px Tahoma,Arial,sans-serif;color:#1f2a37;cursor:pointer;white-space:nowrap}
.v976m-seg button+button{border-left:1px solid #cfd6de}.v976m-seg button.on{background:#3f5368;color:#fff}
.v976m-ar{border:1px solid #cfd6de;background:#fff;border-radius:3px;height:24px;width:24px;padding:0;cursor:pointer;font:14px Tahoma,Arial,sans-serif;color:#1f2a37;line-height:20px}
.v976m-lbl{font-weight:bold;white-space:nowrap}.v976m-sp{flex:1 1 0}
.v976m-in{height:24px;border:1px solid #cfd6de;border-radius:3px;padding:0 6px;font:12px Tahoma,Arial,sans-serif;background:#fff;color:#1f2a37}
input.v976m-in{width:120px}
.v976m-ck{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;cursor:pointer}
.v976m-sum{padding:4px 14px;font:12px Tahoma,Arial,sans-serif;color:#333;background:#fff;border-bottom:1px solid #d5d5d5}
.v976m-sum b{font-weight:bold}.v976m-na{color:#9a5b00}.v976m-pt{color:#6b7683;font-style:normal}
.v976m .v33m-head>b{font:bold 13px Tahoma,Arial,sans-serif;text-transform:uppercase;flex:1 1 60px;min-width:0;padding:1px 3px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.v976m .v33m-t tfoot td{font-weight:bold;position:sticky;bottom:0;background:#ececec;border-top:1px solid #cfd6de}
.v976m-st{margin:8px 12px;border:1px solid #d5dbe3;overflow:auto;flex:1 1 0;min-height:120px;background:#fff}
.v976m-stt{border-collapse:separate;border-spacing:0;font:12px Tahoma,Arial,sans-serif;min-width:100%}
.v976m-stt th,.v976m-stt td{padding:3px 8px;border-bottom:1px solid #e1e6ec;border-right:1px solid #eef1f4;text-align:right;white-space:nowrap;background:#fff;color:#1f2a37}
.v976m-stt th{position:sticky;top:0;z-index:2;background:#ececec;font-weight:normal;cursor:pointer;user-select:none}
.v976m-stt th:first-child,.v976m-stt td:first-child{position:sticky;left:0;z-index:1;text-align:left;font-weight:bold;border-right:1px solid #cfd6de}
.v976m-stt th:first-child{z-index:3}.v976m-stt td:nth-child(2),.v976m-stt th:nth-child(2){text-align:left;font-weight:normal}
.v976m-stt tfoot td{position:sticky;bottom:0;z-index:2;background:#ececec;font-weight:bold;border-top:1px solid #cfd6de}
.v976m-stt tfoot td:first-child{z-index:3}.v976m-stt .mis{color:#9aa5b1}.v976m-stt .tot{font-weight:bold}
.v976m-empty{margin:10px 14px;padding:12px 14px;border:1px solid #d5dbe3;border-radius:4px;background:#fff;font:12px/1.5 Tahoma,Arial,sans-serif;color:#333;max-width:820px}
.v976m-empty b{display:block;margin-bottom:4px;font-size:13px}
body.v14-dark .v976m-seg{border-color:#4a607a}body.v14-dark .v976m-seg button{background:#192431;color:#e6eef7}body.v14-dark .v976m-seg button+button{border-color:#4a607a}body.v14-dark .v976m-seg button.on{background:#4f6f94;color:#fff}
body.v14-dark .v976m-ar,body.v14-dark .v976m-in{background:#192431;border-color:#4a607a;color:#e6eef7}
body.v14-dark .v976m-sum{background:#17212d;border-color:#2b3b4d;color:#e8eef5}body.v14-dark .v976m-na{color:#f0c36a}body.v14-dark .v976m-pt{color:#9fb3c8}
body.v14-dark .v976m .v33m-t tfoot td{background:#223042;border-color:#2b3b4d}
body.v14-dark .v976m-st{background:#1b2837;border-color:#2b3b4d}
body.v14-dark .v976m-stt th,body.v14-dark .v976m-stt td{background:#1b2837;color:#e8eef5;border-bottom-color:#2b3b4d;border-right-color:#243345}
body.v14-dark .v976m-stt th,body.v14-dark .v976m-stt tfoot td{background:#223042}body.v14-dark .v976m-stt th:first-child,body.v14-dark .v976m-stt td:first-child{border-right-color:#3a4d63}
body.v14-dark .v976m-stt .mis{color:#7f90a3}
body.v14-dark .v976m-empty{background:#17212d;border-color:#2b3b4d;color:#e8eef5}
.v976m-ph{display:none}
@media print{.v976m-v,.v976m .v33h-bar{display:none!important}.v976m-v+.v33h-bar{padding-top:6px!important}.v976m-v+.v33h-bar::before{content:'History';font-weight:bold}.v976m-ph{display:block;font:bold 13px Tahoma,Arial,sans-serif;padding:4px 12px;color:#000}
 .v976m-st{max-height:none!important;overflow:visible!important;border:0}.v976m-stt th,.v976m-stt td{position:static!important;font-size:9px;padding:1px 3px}.v976m .v33m-sc{max-height:none!important;overflow:visible!important}.v976m .v33m-btns{display:none!important}.v976m .v33m-t tfoot td{position:static}}
"""

GLUE = r"""
/* ===== V976: Mileage reports - Odometer | Distance | By State. Reads the saved history; writes nothing; no timer; no network. ===== */
(function(){
 const ST=()=>v31State('maintreports'),P2=n=>String(n).padStart(2,'0');
 const isoOf=d=>d.getFullYear()+'-'+P2(d.getMonth()+1)+'-'+P2(d.getDate());
 const today=()=>isoOf(new Date());
 const ISO=/^(\d{4})-(\d\d)-(\d\d)$/;
 const D=i=>{const m=ISO.exec(i);return new Date(+m[1],+m[2]-1,+m[3],12);};
 const plus=(i,n)=>{const d=D(i);d.setDate(d.getDate()+n);return isoOf(d);};
 const gapD=(a,b)=>Math.round((D(b)-D(a))/864e5);
 const us=i=>{const m=ISO.exec(i||'');return m?m[2]+'/'+m[3]+'/'+m[1]:'';};
 const md=i=>D(i).toLocaleDateString('en-US',{month:'short',day:'numeric'});
 const N=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:1});
 const MAXDAY=1500;   /* more miles than this per day between two saved readings is treated as a wrong reading, not as driving */
 const unitSort=(a,b)=>(parseFloat(a)||0)-(parseFloat(b)||0)||String(a).localeCompare(String(b));

 /* ---------- the one calculation ---------- */
 let IX=null;
 function index(){if(IX)return IX;const h=(db&&db.mileHist&&typeof db.mileHist==='object')?db.mileHist:{},by={};
  const days=Object.keys(h).filter(d=>ISO.test(d)).sort();
  days.forEach(d=>{const day=h[d];if(!day||typeof day!=='object')return;Object.keys(day).forEach(g=>{const o=day[g];if(!o||typeof o!=='object')return;
   Object.keys(o).forEach(u=>{const mi=Number(o[u]);if(!isFinite(mi)||mi<=0)return;const a=by[u]=by[u]||[];const l=a[a.length-1];if(l&&l.d===d){if(mi>l.mi){l.mi=mi;l.g=g;}}else a.push({d,mi,g});});});});
  IX={by,days};Promise.resolve().then(()=>{IX=null;});return IX;}
 /* a = one truck's saved readings [{d:'YYYY-MM-DD',mi}], oldest first.
    Miles of a period = last reading saved on its last day - last reading saved on the day before it starts.
    A missing reading, a reading that goes backwards or a jump gives "not available" with the reason - never a guess. */
 function calc(a,start,end,maxDay){maxDay=maxDay||MAXDAY;
  if(!a||!a.length)return {mi:null,why:'no odometer readings saved for this truck'};
  const t=today();if(start>t)return {mi:null,why:'the period has not started'};
  const e2=end>t?t:end,before=plus(start,-1);
  const s=a.find(x=>x.d===before),e=a.find(x=>x.d===e2);
  if(!s)return {mi:null,why:'no odometer reading saved on '+md(before)+' (the day before the period)'};
  if(!e)return {mi:null,why:'no odometer reading saved on '+md(e2)};
  const seq=a.filter(x=>x.d>=before&&x.d<=e2);
  for(let i=1;i<seq.length;i++){const dlt=seq[i].mi-seq[i-1].mi,g=Math.max(1,gapD(seq[i-1].d,seq[i].d));
   if(dlt<0)return {mi:null,why:'odometer went backwards on '+md(seq[i].d)+' (reset or correction)',from:s.mi,to:e.mi};
   if(dlt>maxDay*(g+1))return {mi:null,why:'odometer jumped '+N(dlt)+' miles on '+md(seq[i].d)+' – check the reading',from:s.mi,to:e.mi};}
  return {mi:e.mi-s.mi,from:s.mi,to:e.mi,partial:end>=t,readings:seq.length};}

 /* ---------- periods (weeks run Monday to Sunday, like the Fuel window) ---------- */
 const MODES=[['day','Day'],['week','Week'],['month','Month'],['quarter','Quarter'],['year','Year'],['custom','Custom']];
 function period(mode,a){const d=D(a),y=d.getFullYear(),m=d.getMonth();const lastOf=(yy,mm)=>isoOf(new Date(yy,mm+1,0,12));
  if(mode==='day')return {mode,start:a,end:a};
  if(mode==='week'){const s=plus(a,-((d.getDay()+6)%7));return {mode,start:s,end:plus(s,6)};}
  if(mode==='month')return {mode,start:y+'-'+P2(m+1)+'-01',end:lastOf(y,m)};
  if(mode==='quarter'){const q=Math.floor(m/3)*3;return {mode,start:y+'-'+P2(q+1)+'-01',end:lastOf(y,q+2)};}
  if(mode==='year')return {mode,start:y+'-01-01',end:y+'-12-31'};
  return {mode:'custom',start:a,end:a};}
 function shift(p,k){if(p.mode==='custom'){const n=(gapD(p.start,p.end)+1)*k;return {mode:'custom',start:plus(p.start,n),end:plus(p.end,n)};}
  if(p.mode==='day')return period('day',plus(p.start,k));if(p.mode==='week')return period('week',plus(p.start,7*k));
  const d=D(p.start);if(p.mode==='month')d.setMonth(d.getMonth()+k);else if(p.mode==='quarter')d.setMonth(d.getMonth()+3*k);else d.setFullYear(d.getFullYear()+k);return period(p.mode,isoOf(d));}
 function label(p){const d=D(p.start);if(p.mode==='day')return d.toLocaleDateString('en-US',{weekday:'short'})+' '+us(p.start);
  if(p.mode==='month')return d.toLocaleDateString('en-US',{month:'long',year:'numeric'});
  if(p.mode==='quarter')return 'Q'+(Math.floor(d.getMonth()/3)+1)+' '+d.getFullYear();if(p.mode==='year')return String(d.getFullYear());
  return us(p.start)+' – '+us(p.end);}
 const range=p=>us(p.start)+' – '+us(p.end);
 const lab2=p=>label(p)+(/^(month|quarter|year)$/.test(p.mode)?' ('+range(p)+')':'');

 /* ---------- trucks as PCS knows them (nothing is created or merged here) ---------- */
 function fleetNow(){const out={};try{v92Init();}catch(e){}(db.fleet||[]).forEach(t=>{const g=v33mGrp(t.leasing);if(!g)return;const tr=(v5TruckList()||[]).find(x=>String(x.truck)===String(t.id));
   if((tr&&tr.status==='Inactive')||String(t.status||'')==='Inactive')return;out[String(t.id)]=g;});return out;}
 function truckInfo(u){let tr=null;try{tr=(v5TruckList()||[]).find(x=>String(x.truck)===String(u))||null;}catch(e){}let drv='';try{const d=v8FuelDrvOf(u);drv=(d&&d.name)||'';}catch(e){}
  let ls='';try{const f=(db.fleet||[]).find(t=>String(t.id)===String(u));ls=f?String(f.leasing||''):'';}catch(e){}
  return {known:!!tr,vin:tr?String(tr.vin||''):'',driver:drv,leasing:ls,inactive:!!(tr&&tr.status==='Inactive')};}

 /* ---------- Distance ---------- */
 function distance(p){const ix=index(),t=today(),before=plus(p.start,-1),endC=p.end>t?t:p.end,units={};
  if(p.start<=t){Object.keys(ix.by).forEach(u=>{let last=null;for(const x of ix.by[u]){if(x.d>endC)break;if(x.d>=before)last=x;}if(last)units[u]=last.g;});
   const live=fleetNow();Object.keys(live).forEach(u=>{if(!(u in units))units[u]=live[u];});}
  const groups={};Object.keys(units).sort(unitSort).forEach(u=>{const r=calc(ix.by[u],p.start,p.end);(groups[units[u]]=groups[units[u]]||[]).push(Object.assign({unit:u},r));});
  const gs=v33mOrd(Object.keys(groups)),sum=L=>({mi:L.reduce((a,r)=>a+(r.mi==null?0:r.mi),0),ok:L.filter(r=>r.mi!=null).length,na:L.filter(r=>r.mi==null).length,n:L.length});
  const all=[].concat(...gs.map(g=>groups[g]));
  return {p,gs,groups,tot:g=>sum(groups[g]||[]),fleet:sum(all),partial:p.end>=t&&p.start<=t,future:p.start>t,days:ix.days};}

 /* ---------- By State: the state-mileage records already kept in the Fuel store (same rule as Fuel > State Mileage) ---------- */
 const JUR=('AL AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC AB BC MB NB NL NS ON PE QC SK').split(' ');
 function stateRecs(){let o={};try{o=fa9Read()||{};}catch(e){}const out=[];
  (Array.isArray(o.mileage)?o.mileage:[]).forEach(r=>{if(!r)return;const mi=Number(String(r.miles==null?'':r.miles).replace(/[^\d.\-]/g,''));
   out.push({date:String(r.date||''),span:null,unit:String(r.truck||''),state:String(r.state||'').toUpperCase().slice(0,2),miles:isFinite(mi)?mi:0,src:'Entered in PCS'});});
  Object.keys(o).filter(k=>/^mil\d{4}(-\d\d-\d\d)?$/.test(k)).sort().forEach(k=>(Array.isArray(o[k])?o[k]:[]).forEach(x=>{if(!x||x.void)return;
   out.push({date:String(x.date||''),span:(x.span&&x.span.start&&x.span.end)?x.span:null,unit:String(x.unitRaw||''),state:String(x.state||'').toUpperCase().slice(0,2),miles:Number(x.miles)||0,src:String(x.provider||x.batchName||'Imported file')});}));
  return out;}
 const inPeriod=(x,p)=>x.span?(x.span.start>=p.start&&x.span.end<=p.end):(x.date>=p.start&&x.date<=p.end);
 function byState(p){const recs=stateRecs().filter(x=>inPeriod(x,p)),rows={},jur={},live=fleetNow();
  recs.forEach(x=>{let t=null;try{t=v969Find(x.unit);}catch(e){}const u=t?String(t.truck):x.unit,st=x.state||'??';
   const r=rows[u]=rows[u]||{unit:u,matched:!!t,st:{},total:0,src:{}};r.st[st]=(r.st[st]||0)+x.miles;r.total+=x.miles;r.src[x.src]=1;jur[st]=(jur[st]||0)+x.miles;});
  Object.keys(live).forEach(u=>{if(!rows[u])rows[u]={unit:u,matched:true,st:{},total:null,src:{},missing:true};});
  const list=Object.keys(rows).map(u=>{const r=rows[u],i=truckInfo(u);r.driver=i.driver;r.vin=i.vin;r.leasing=i.leasing;r.g=live[u]||v33mGrp(i.leasing)||'';return r;});
  return {p,list,jur,recs,any:recs.length>0};}

 window.PCSMILE={calc,index,period,shift,label,distance,byState,stateRecs,today,MAXDAY};

 /* ---------- view state ---------- */
 const prefKey=()=>{try{return 'pcsMileView:'+String(activeCompany||'')+':'+String(activeUser||'').toLowerCase();}catch(e){return 'pcsMileView';}};
 function init(s){if(s.mv)return;let v='odo';try{v=localStorage.getItem(prefKey())||'odo';}catch(e){}if(!/^(odo|dist|state)$/.test(v))v='odo';s.mv=v;if(v!=='odo')s.mhOpen=true;
  if(!s.mp)s.mp=period('week',today());if(!s.msort)s.msort={k:'unit',d:1};}
 const keep=fn=>{const b=document.querySelector('.v976m-st'),x=b?b.scrollLeft:0,y=b?b.scrollTop:0;fn();const n=document.querySelector('.v976m-st');if(n){n.scrollLeft=x;n.scrollTop=y;}};
 const rr=()=>keep(()=>v5Rerender('maintreports'));

 /* ---------- drawing ---------- */
 const seg=s=>`<span class="v976m-seg">${[['odo','Odometer'],['dist','Distance'],['state','By State']].map(([k,l])=>`<button type="button" class="${s.mv===k?'on':''}" onclick="TMSV976M.view('${k}')">${l}</button>`).join('')}</span>`;
 const viewRow=s=>`<div class="v33h-bar v976m-v"><b>History</b>${seg(s)}</div>`;
 function saved(){const ks=index().days;return ks.length?ks.length+' day'+(ks.length===1?'':'s')+' saved, since '+us(ks[0]):'Saving starts today';}
 function periodRow(s,extra){const p=s.mp,F=window.TMSV33F;
  const chip=(k,l)=>`<button type="button" class="v33-chip ${p.mode===k?'on':''}" onclick="TMSV976M.mode('${k}')">${l}</button>`;
  const dates=p.mode==='custom'?(F?F(p.start,"TMSV976M.custom('start',this.value)")+'<span>to</span>'+F(p.end,"TMSV976M.custom('end',this.value)"):''):(F?F(p.start,'TMSV976M.pick(this.value)'):'');
  return `<div class="v33h-bar v976m-p">${MODES.map(([k,l])=>chip(k,l)).join('')}<button type="button" class="v976m-ar" title="Previous period" aria-label="Previous period" onclick="TMSV976M.step(-1)">‹</button><span class="v976m-lbl">${esc(label(p))}</span><button type="button" class="v976m-ar" title="Next period" aria-label="Next period" onclick="TMSV976M.step(1)">›</button>${dates}${extra||''}<span class="v33h-n">${esc(saved())}</span></div>`;}
 const ICX=`<button type="button" class="v33e-ic" title="Excel file" aria-label="Excel file" onclick="TMSV976M.xlsx(this)"><svg class="pcs-icon" aria-hidden="true"><use href="#pcs-download"></use></svg></button>`;
 const cell=r=>r.mi==null?`<span class="v976m-na" title="${esc('Not available – '+r.why)}">N/A</span>`:N(r.mi);

 function distView(s){const d=distance(s.mp),se=!!s.mse,ph=`<div class="v976m-ph">Miles driven · ${esc(lab2(s.mp))}${d.partial?' · period not finished':''}</div>`;
  const cap=label(s.mp);
  const blk=g=>{const rows=d.groups[g],ti=v33mTitle(g),ex=!!(s.mex||{})[g],t=d.tot(g);
   return `<div class="v33m-card"><div class="v33m-head"><b title="${esc(ti)}">${esc(ti)}</b><span>${esc(cap)}</span><div class="v33m-btns"><button type="button" class="v33e-ic v33e-cb" title="Copy table" aria-label="Copy table" onclick="TMSV976M.copy('${g}','table',this)">${IC.table}</button><button type="button" class="v33e-ic v33e-cb" title="Copy list" aria-label="Copy list" onclick="TMSV976M.copy('${g}','list',this)">${IC.list}</button><button type="button" class="v33e-ic v33e-cb" title="Copy picture" aria-label="Copy picture" onclick="TMSV976M.copy('${g}','img',this)">${IC.img}</button>${rows.length>6?`<button type="button" class="v33e-ic v33m-ex ${ex?'on':''}" title="${ex?'Collapse':'Expand to show all '+rows.length+' units'}" aria-label="Expand" onclick="TMSV33H.ex('${g}')"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="${ex?'M6 15l6-6 6 6':'M6 9l6 6 6-6'}"/></svg></button>`:''}</div></div>
 <div class="v33m-sc ${ex?'ex':''}"><table class="v33m-t"><thead><tr><th>#</th><th>UNIT</th>${se?'<th>START</th><th>END</th>':''}<th>MILES DRIVEN</th></tr></thead><tbody>${rows.map((r,i)=>`<tr><td>${i+1}</td><td><b>${esc(r.unit)}</b></td>${se?`<td>${r.from==null?'—':N(r.from)}</td><td>${r.to==null?'—':N(r.to)}</td>`:''}<td>${cell(r)}</td></tr>`).join('')}</tbody><tfoot><tr><td colspan="${se?4:2}">Total${t.na?` <i class="v976m-pt">(${t.ok} of ${t.n} trucks)</i>`:''}</td><td>${t.ok?N(t.mi):'N/A'}</td></tr></tfoot></table></div></div>`;};
  const f=d.fleet;
  const sum=d.future?'This period has not started yet.':!f.n?'No trucks with saved odometer readings in this period.':`Fleet <b>${f.ok?N(f.mi):'N/A'}</b> miles · ${f.ok} of ${f.n} trucks with both readings${f.na?` · <span class="v976m-na">${f.na} not available</span>`:''}${d.partial?' · <i class="v976m-pt">period not finished – miles to date</i>':''} · ${d.gs.map(g=>esc(v33mTitle(g))+' <b>'+(d.tot(g).ok?N(d.tot(g).mi):'N/A')+'</b>').join(' · ')}`;
  return {bar:periodRow(s,`<label class="v976m-ck" title="Show the two odometer readings the miles are taken from"><input type="checkbox" ${se?'checked':''} onchange="TMSV976M.se(this.checked)">Start / end odometer</label>${ICX}`),
   body:ph+`<div class="v976m-sum">${sum}</div><div class="v33m-wrap">${d.gs.map(blk).join('')}</div>`};}

 function stateRows(s){const d=byState(s.mp),q=String(s.mq||'').trim().toLowerCase();let list=d.list;
  if(s.mg)list=list.filter(r=>r.g===s.mg);const full=list;
  if(q)list=list.filter(r=>r.unit.toLowerCase().includes(q)||String(r.driver||'').toLowerCase().includes(q));
  const jset={};full.forEach(r=>Object.keys(r.st).forEach(j=>{jset[j]=1;}));
  let cols=Object.keys(jset).sort();if(s.mall)cols=JUR.concat(cols.filter(j=>!JUR.includes(j)));
  const k=s.msort.k,dir=s.msort.d,val=r=>k==='unit'?null:k==='driver'?String(r.driver||''):k==='total'?(r.total==null?-1:r.total):(r.st[k]==null?-1:r.st[k]);
  list=list.slice().sort((a,b)=>{if(k==='unit')return dir*unitSort(a.unit,b.unit);const x=val(a),y=val(b);return dir*(typeof x==='string'?x.localeCompare(y):x-y)||unitSort(a.unit,b.unit);});
  return {d,list,full,cols};}
 function stateView(s){const R=stateRows(s),d=R.d,cols=R.cols,gsAll=v33mOrd([...new Set(d.list.map(r=>r.g).filter(Boolean))]);
  const ph=`<div class="v976m-ph">Miles by state · ${esc(lab2(s.mp))}${s.mg?' · '+esc(v33mTitle(s.mg)):''}</div>`;
  const tools=`<select class="v976m-in" title="Leasing company" onchange="TMSV976M.grp(this.value)"><option value="">All trucks</option>${gsAll.map(g=>`<option value="${esc(g)}" ${s.mg===g?'selected':''}>${esc(v33mTitle(g))}</option>`).join('')}</select><input class="v976m-in v976m-q" placeholder="Truck or driver" value="${esc(s.mq||'')}" oninput="TMSV976M.q(this)" autocomplete="off"><label class="v976m-ck" title="Show every state and province, also those without miles"><input type="checkbox" ${s.mall?'checked':''} onchange="TMSV976M.all(this.checked)">All states</label>${d.any?ICX+`<button type="button" class="v33e-ic v33e-cb" title="Copy table" aria-label="Copy table" onclick="TMSV976M.copy('','table',this)">${IC.table}</button><button type="button" class="v33e-ic v33e-cb" title="Copy picture" aria-label="Copy picture" onclick="TMSV976M.copy('','img',this)">${IC.img}</button>`:''}`;
  let body;
  if(!d.any)body=`<div class="v976m-empty"><b>No state mileage on file for ${esc(label(s.mp))}.</b>Miles by state are shown only from real state-mileage records: the ones kept under Fuel → State Mileage (entered or imported), and later the Samsara state-mileage report once the connection is allowed to read it. Nothing is estimated from fuel stops, trip ends or odometer readings, and a missing record is never shown as zero miles.</div>`;
  else{const ar=c=>s.msort.k===c?(s.msort.d>0?' ▲':' ▼'):'',th=(c,l)=>`<th onclick="TMSV976M.sort('${c}')">${l}${ar(c)}</th>`;
   const tot={};let gt=0;R.list.forEach(r=>{cols.forEach(j=>{if(r.st[j]!=null)tot[j]=(tot[j]||0)+r.st[j];});if(r.total!=null)gt+=r.total;});
   body=`<div class="v976m-sum"><b>${N(gt)}</b> miles · ${R.list.filter(r=>!r.missing).length} trucks with state miles${R.list.filter(r=>r.missing).length?` · <span class="v976m-na">${R.list.filter(r=>r.missing).length} without a record</span>`:''} · “—” means no record, 0 means a recorded zero</div><div class="v976m-st"><table class="v976m-stt"><thead><tr>${th('unit','Unit')}${th('driver','Driver')}${cols.map(j=>th(j,esc(j))).join('')}${th('total','Total')}</tr></thead><tbody>${R.list.map(r=>`<tr><td title="${r.matched?'':'Not found in the Truck Database'}">${esc(r.unit)}${r.matched?'':' ?'}</td><td>${esc(r.driver||'')}</td>${cols.map(j=>r.st[j]==null?'<td class="mis">—</td>':`<td>${N(r.st[j])}</td>`).join('')}<td class="tot">${r.total==null?'<span class="v976m-na" title="No state-mileage record for this truck in this period">N/A</span>':N(r.total)}</td></tr>`).join('')}</tbody><tfoot><tr><td>Total</td><td></td>${cols.map(j=>`<td>${tot[j]==null?'—':N(tot[j])}</td>`).join('')}<td>${N(gt)}</td></tr></tfoot></table></div>`;}
  return {bar:periodRow(s,tools),body:ph+body};}

 /* the three copy drawings are taken from the existing cards, so they are the same icons */
 const IC={table:'',list:'',img:''};
 const icons=h=>{[['table','Copy table'],['list','Copy list'],['img','Copy picture']].forEach(([k,t])=>{if(IC[k])return;const i=h.indexOf('title="'+t+'"');if(i<0)return;const a=h.indexOf('>',i),b=h.indexOf('</button>',a);if(a>0&&b>a)IC[k]=h.slice(a+1,b);});};
 const prevView=v33mView;
 v33mView=function(){const s=ST();init(s);const h=prevView.apply(this,arguments);   /* the existing screen, with its own daily record of today's readings */
  icons(h);
  if(s.mv==='odo')return (s.mhOpen||s.mh)?h.replace('<div class="v33h-bar"><b>History</b>',viewRow(s)+'<div class="v33h-bar">'):h;
  let v;try{v=s.mv==='dist'?distView(s):stateView(s);}catch(e){try{console.warn('mileage view',e);}catch(_){ }s.mv='odo';return h;}
  return `<div class="v33 v976m">${v33Tabs('mileage')}${s.mhOpen?viewRow(s)+v.bar:''}${v.body}</div>`;};
 /* the Mileage History button: in the Odometer view it does exactly what it did; in the other two it only shows / hides the controls */
 {const H=window.TMSV33H,tog=H.tog;H.tog=function(){const s=ST();init(s);if(s.mv==='odo')return tog.apply(this,arguments);s.mhOpen=!s.mhOpen;rr();};}

 /* ---------- exports ---------- */
 function tsvHtml(title,head,rows){const tsv=title+'\n\n'+head.join('\t')+'\n'+rows.map(r=>r.join('\t')).join('\n');
  const html='<table border="1" cellspacing="0" cellpadding="4"><tr><th colspan="'+head.length+'">'+esc(title)+'</th></tr><tr>'+head.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map((c,i)=>'<td>'+(i===1&&head[0]==='#'?'<b>'+esc(c)+'</b>':esc(c))+'</td>').join('')+'</tr>').join('')+'</table>';return {tsv,html};}
 function toClip(btn,tsv,html){const fb=()=>{const a=document.createElement('textarea');a.value=tsv;document.body.append(a);a.select();try{document.execCommand('copy');}catch(e){}a.remove();TMSV33M.flash(btn,'Copied!');};
  try{if(html&&window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write){navigator.clipboard.write([new ClipboardItem({'text/plain':new Blob([tsv],{type:'text/plain'}),'text/html':new Blob([html],{type:'text/html'})})]).then(()=>TMSV33M.flash(btn,'Copied!'),fb);return;}
   if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(tsv).then(()=>TMSV33M.flash(btn,'Copied!'),fb);return;}}catch(e){}fb();}
 function picture(btn,title,head,rows,foot,name){const dk=document.body.classList.contains('v14-dark'),C=dk?{bg:'#17212d',tx:'#e8eef5',box:'#1b2837',ln:'#2b3b4d',hd:'#223042'}:{bg:'#ffffff',tx:'#1f2a37',box:'#ffffff',ln:'#cfd6df',hd:'#ececec'};
  const all=foot?rows.concat([foot]):rows,m=document.createElement('canvas').getContext('2d');m.font='bold 15px Tahoma,Arial,sans-serif';
  const cw=head.map((h,i)=>Math.max(m.measureText(String(h)).width,...all.map(r=>m.measureText(String(r[i]==null?'':r[i])).width))+22);
  const pad=12,th=40,hh=34,rh=30,bw=Math.max(cw.reduce((a,b)=>a+b,0),m.measureText(title).width+20),W=bw+pad*2,H=pad*2+th+hh+rh*Math.max(all.length,1),sc=2,c=document.createElement('canvas');
  const k=bw/cw.reduce((a,b)=>a+b,0),w=cw.map(v=>v*k);c.width=W*sc;c.height=H*sc;const x=c.getContext('2d');x.scale(sc,sc);x.fillStyle=C.bg;x.fillRect(0,0,W,H);x.textBaseline='middle';x.textAlign='center';
  x.fillStyle=C.tx;x.font='bold 16px Tahoma,Arial,sans-serif';x.fillText(title,W/2,pad+th/2);const by=pad+th;x.fillStyle=C.box;x.fillRect(pad,by,bw,H-pad-by);x.fillStyle=C.hd;x.fillRect(pad,by,bw,hh);
  if(foot)x.fillRect(pad,by+hh+rh*rows.length,bw,rh);x.strokeStyle=C.ln;x.lineWidth=1;x.strokeRect(pad,by,bw,H-pad-by);
  const cx=[];let o=pad;w.forEach(v=>{cx.push(o+v/2);o+=v;});x.fillStyle=C.tx;x.font='15px Tahoma,Arial,sans-serif';head.forEach((t,i)=>x.fillText(String(t),cx[i],by+hh/2));
  all.forEach((r,i)=>{const y=by+hh+rh*i;x.beginPath();x.moveTo(pad,y);x.lineTo(pad+bw,y);x.stroke();const bold=foot&&i===all.length-1;r.forEach((t,j)=>{x.font=(bold||j===(head[0]==='#'?1:0)?'bold ':'')+'15px Tahoma,Arial,sans-serif';x.fillText(String(t==null?'':t),cx[j],y+rh/2);});});
  const dl=bl=>{const a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download=name+'.png';a.click();TMSV33M.flash(btn,'Saved');};
  c.toBlob(bl=>{try{navigator.clipboard.write([new ClipboardItem({'image/png':bl})]).then(()=>TMSV33M.flash(btn,'Copied!'),()=>dl(bl));}catch(e){dl(bl);}});}
 const naTxt=r=>r.mi==null?'N/A':N(r.mi);
 function distTable(s,g){const d=distance(s.mp),rows=d.groups[g]||[],t=d.tot(g),se=!!s.mse,head=['#','UNIT'].concat(se?['START','END']:[],['MILES DRIVEN']);
  return {title:v33mTitle(g)+' miles driven '+lab2(s.mp),head,rows:rows.map((r,i)=>[String(i+1),r.unit].concat(se?[r.from==null?'':N(r.from),r.to==null?'':N(r.to)]:[],[naTxt(r)])),
   foot:['','Total'].concat(se?['','']:[],[t.ok?N(t.mi):'N/A']),list:rows.map(r=>r.unit+' - '+naTxt(r)).join('\n'),name:(v33mTitle(g)+'_miles_'+s.mp.start+'_'+s.mp.end).replace(/[^\w-]+/g,'_')};}
 function stateTable(s){const R=stateRows(s),cols=R.cols,head=['Unit','Driver'].concat(cols,['Total']);const tot={};let gt=0;R.list.forEach(r=>{cols.forEach(j=>{if(r.st[j]!=null)tot[j]=(tot[j]||0)+r.st[j];});if(r.total!=null)gt+=r.total;});
  return {title:'Miles by state '+lab2(s.mp),head,rows:R.list.map(r=>[r.unit,r.driver||''].concat(cols.map(j=>r.st[j]==null?'—':N(r.st[j])),[r.total==null?'N/A':N(r.total)])),
   foot:['Total',''].concat(cols.map(j=>tot[j]==null?'—':N(tot[j])),[N(gt)]),name:('miles_by_state_'+s.mp.start+'_'+s.mp.end)};}
 function saveBlob(bl,fn){const a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download=fn;document.body.append(a);a.click();a.remove();setTimeout(()=>{try{URL.revokeObjectURL(a.href);}catch(e){}},4000);}
 function xlsx(btn){const s=ST(),p=s.mp,num=v=>({v:v});let sheets,fn;
  if(s.mv==='dist'){const d=distance(p),rows=[['Unit','VIN','Leasing company','Period start','Period end','Start odometer','End odometer','Miles driven','Status','Data source']];
   d.gs.forEach(g=>d.groups[g].forEach(r=>{const i=truckInfo(r.unit);rows.push([r.unit,i.vin,v33mTitle(g),us(p.start),us(p.end),r.from==null?'':num(r.from),r.to==null?'':num(r.to),r.mi==null?'N/A':num(r.mi),r.mi==null?'Not available: '+r.why:(r.partial?'Period not finished (miles to date)':'Verified from two saved readings'),'PCS odometer history (Samsara readings)']);}));
   d.gs.forEach(g=>{const t=d.tot(g);rows.push(['Total '+v33mTitle(g),'','','','','','',t.ok?num(t.mi):'N/A',t.ok+' of '+t.n+' trucks','']);});
   rows.push(['Total fleet','','','','','','',d.fleet.ok?num(d.fleet.mi):'N/A',d.fleet.ok+' of '+d.fleet.n+' trucks','']);
   sheets=[{name:'Miles driven',rows,w:[12,22,18,13,13,15,15,14,44,38]}];fn='Miles_driven_'+p.start+'_'+p.end+'.xlsx';}
  else{const d=byState(p);let list=d.list;if(s.mg)list=list.filter(r=>r.g===s.mg);list=list.slice().sort((a,b)=>unitSort(a.unit,b.unit));
   const js={};list.forEach(r=>Object.keys(r.st).forEach(j=>{js[j]=1;}));const cols=Object.keys(js).sort();
   const rows=[['Unit','VIN','Leasing company','Driver','Period start','Period end'].concat(cols,['Total','Data source','Missing'])];const tot={};let gt=0;
   list.forEach(r=>{cols.forEach(j=>{if(r.st[j]!=null)tot[j]=(tot[j]||0)+r.st[j];});if(r.total!=null)gt+=r.total;
    rows.push([r.unit+(r.matched?'':' ?'),r.vin||'',r.g?v33mTitle(r.g):(r.leasing||''),r.driver||'',us(p.start),us(p.end)].concat(cols.map(j=>r.st[j]==null?'':num(r.st[j])),[r.total==null?'N/A':num(r.total),Object.keys(r.src).join(', '),r.missing?'No state-mileage record in this period':(r.matched?'':'Unit not found in the Truck Database')]));});
   rows.push(['Total','','','','',''].concat(cols.map(j=>tot[j]==null?'':num(tot[j])),[num(gt),'','']));
   const det=[['Date','Period start','Period end','Unit','State','Miles','Data source']];d.recs.slice().sort((a,b)=>unitSort(a.unit,b.unit)||String(a.date).localeCompare(String(b.date))).forEach(x=>det.push([us(x.date)||x.date,x.span?us(x.span.start):'',x.span?us(x.span.end):'',x.unit,x.state,num(x.miles),x.src]));
   sheets=[{name:'Miles by state',rows,w:[12,22,18,22,13,13].concat(cols.map(()=>9),[11,26,36])},{name:'Records',rows:det,w:[12,13,13,12,8,10,26]}];fn='Miles_by_state_'+p.start+'_'+p.end+(s.mg?'_'+v33mTitle(s.mg).replace(/\W+/g,'_'):'')+'.xlsx';}
  try{saveBlob(v90Xlsx(sheets),fn);TMSV33M.flash(btn,'Saved');}catch(e){alert('The Excel file could not be made: '+(e&&e.message||e));}}

 window.TMSV976M={
  view(v){const s=ST();init(s);if(!/^(odo|dist|state)$/.test(v)||s.mv===v)return;s.mv=v;s.mhOpen=true;try{localStorage.setItem(prefKey(),v);}catch(e){}rr();},
  mode(k){const s=ST(),p=s.mp;if(k==='custom')s.mp={mode:'custom',start:p.start,end:p.end>today()?today():p.end};else{const t=today();s.mp=period(k,(p.start<=t&&p.end>=t)?t:p.start);}rr();},
  step(k){const s=ST();s.mp=shift(s.mp,k);rr();},
  pick(iso){if(!ISO.test(iso||''))return;const s=ST();s.mp=period(s.mp.mode,iso);rr();},
  custom(w,iso){if(!ISO.test(iso||''))return;const s=ST(),p={mode:'custom',start:s.mp.start,end:s.mp.end};p[w]=iso;if(p.start>p.end){if(w==='start')p.end=p.start;else p.start=p.end;}s.mp=p;rr();},
  se(on){ST().mse=!!on;rr();},all(on){ST().mall=!!on;rr();},grp(g){ST().mg=g||'';rr();},
  sort(k){const s=ST();s.msort=s.msort.k===k?{k,d:-s.msort.d}:{k,d:(k==='unit'||k==='driver')?1:-1};rr();},
  q(el){clearTimeout(this._t);const v=el.value,pos=el.selectionStart;this._t=setTimeout(()=>{ST().mq=v;rr();const n=document.querySelector('.v976m-q');if(n){n.focus();try{n.setSelectionRange(pos,pos);}catch(e){}}},200);},
  copy(g,mode,btn){const s=ST(),T=s.mv==='dist'?distTable(s,g):stateTable(s);
   if(mode==='list'){toClip(btn,T.list||T.rows.map(r=>r.join(' - ')).join('\n'),'');return;}
   if(mode==='img'){picture(btn,T.title,T.head,T.rows,T.foot,T.name);return;}
   const x=tsvHtml(T.title,T.head,T.rows.concat([T.foot]));toClip(btn,x.tsv,x.html);},
  xlsx
 };
})();
"""

def patch(s):
    # the existing date field (type a date or press the calendar) is reused as it is
    s = rep(s, '"></span>`;\n window.TMSV33D={', '"></span>`;\n window.TMSV33F=field;\n window.TMSV33D={')
    block = ("\n/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v976mCss';st.textContent=" + __import__('json').dumps(CSS) + ";document.head.append(st);})();\n" + GLUE + "\n")
    a = "/* ===== Shared AI assistant window: chat with memory, files in/out, whole-app data ===== */"
    assert s.count(a) == 1, 'anchor'
    i = s.index(a)
    return s[:i] + block + s[i:]
