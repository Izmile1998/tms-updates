/* V1116 - Fuel: miles from Samsara automatically. The server fetches and (later) saves; this window never calls Samsara
   when it opens or redraws. Marks: 'Z|autoMiles' {on} the Master's switch, 'Z|autoSrv' {on} saving is switched on at the
   server, 'Z|autoRun' {at,ok,trucks,days,changed,unmatched,why} the last run. Day records of the run have provider 'Samsara auto'. */
const AUTO1116='Samsara auto';
const auto1116T=x=>{try{return new Date(x).toLocaleString('en-US',{timeZone:REPORT_TZ,weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});}catch(e){return String(x||'');}};
function auto1116Info(p){const on=!!(MARKS['Z|autoMiles']&&MARKS['Z|autoMiles'].on),run=MARKS['Z|autoRun']||null;
  const inP=MILEAGE.some(x=>x.day&&!x.void&&x.provider===AUTO1116&&within(x,p));
  const stale=!run||!run.at||(Date.now()-Date.parse(run.at))>30*3600000,warn=on&&(stale||run.ok===false);
  const tip=inP?'Miles from Samsara, automatic.'+(run&&run.at?'\nLast update: '+auto1116T(run.at)+' Eastern'+(run.trucks!=null?'\n'+run.trucks+' trucks updated':''):'')+'\n\n':'';
  return {on,run,inP,warn,tip,why:!run?'The automatic run has not run yet.':run.ok===false?'The last automatic run failed'+(run.why?': '+run.why:'.'):'The last automatic run is more than 30 hours old ('+auto1116T(run.at)+' Eastern).'};}
function auto1116Btn(){try{let b=$('setBtn');if(!b){const e=$('eyeBtn');if(!e)return;b=document.createElement('button');b.className='ib v30-cbi';b.id='fa9-setBtn';b.title='Fuel settings';b.setAttribute('aria-label','Fuel settings');
    b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3h0a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8v0a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
    e.parentNode.insertBefore(b,e);}b.hidden=!(HOST.isMaster&&HOST.isMaster());}catch(e){}}
/* which PCS truck a unit of the run belongs to: Samsara vehicle ID first, then the unit */
function auto1116Veh(u){let v=null;try{const id=u.sid&&HOST.findBySamsara?HOST.findBySamsara(u.sid):null;if(id)v=VEHICLES.find(q=>q.id===id)||null;}catch(e){}return v||vehicleByUnit(u.unitRaw);}
function auto1116Res(r){const n1=x=>Number(x).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1});
  if(!r||!r.ok)return `<p class="v1116-err">${esc(r&&r.reason==='saving-off'?'Saving is not switched on at the server yet. Use Preview.':r&&r.reason==='forbidden'?(r.why||'Only the Master account can do this.'):r&&r.reason==='off'?'Cloud sync is off on this computer, so the server cannot be asked.':'Samsara was not reached. '+((r&&r.why)||'Try again in a minute.'))}</p>`;
  const U=r.units.map(u=>{const v=auto1116Veh(u),c={add:0,change:0,same:0,file:0};let mi=0;u.days.forEach(d=>{c[d[1]]++;mi+=d[1]==='file'?d[2]:d[0];});return {u,v,c,mi:r1(mi)};});
  const no=U.filter(x=>!x.v),C=r.count,pd=r.dates.map((_,i)=>r1(sum(U.filter(x=>x.v),x=>x.u.days[i][1]==='file'?x.u.days[i][2]:x.u.days[i][0]))),st=c=>[c.add?c.add+' new':'',c.change?c.change+' changed':'',c.same?c.same+' same':'',c.file?c.file+' kept from your file':''].filter(Boolean).join(' · ');
  return `<div class="v1116-sum"><b>Preview · nothing was saved</b><br>${esc(md(r.from))} – ${esc(md(r.to))} · ${U.length-no.length} trucks · ${r.dates.length} days · ${n1(r1(sum(U.filter(x=>x.v),x=>x.mi)))} miles${no.length?' · <b>'+no.length+' not matched</b> ('+n1(r1(sum(no,x=>x.mi)))+' mi, not counted)':''}</div>
  <p>Would save: <b>${C.add}</b> new truck-days · <b>${C.change}</b> changed · ${C.same} already the same · ${C.file} kept from a file you uploaded (never overwritten).</p>
  ${no.length?`<h5>Not matched – would go to Needs review</h5><table class="mini"><thead><tr><th>Samsara vehicle</th><th class="num">Miles</th></tr></thead><tbody>${no.map(x=>`<tr><td>${esc(x.u.name)}</td><td class="num">${n1(x.mi)}</td></tr>`).join('')}</tbody></table>`:''}
  <h5>Per day${no.length?' (matched trucks)':''}</h5><table class="mini"><thead><tr>${r.dates.map(d=>`<th class="num">${esc(md(d))}</th>`).join('')}<th class="num">Total</th></tr></thead><tbody><tr>${pd.map(x=>`<td class="num">${n1(x)}</td>`).join('')}<td class="num"><b>${n1(r1(sum(pd,x=>x)))}</b></td></tr></tbody></table>
  <h5>Per truck</h5><div class="v1116-scroll"><table class="mini"><thead><tr><th>Truck</th><th>Samsara vehicle</th><th class="num">Miles</th><th>What would happen</th></tr></thead><tbody>${U.filter(x=>x.v).sort((a,b)=>String(a.v.unit).localeCompare(String(b.v.unit),undefined,{numeric:true})).map(x=>`<tr><td>${esc(x.v.unit)}</td><td>${esc(x.u.name)}</td><td class="num">${n1(x.mi)}</td><td>${esc(st(x.c))}</td></tr>`).join('')}</tbody></table></div>
  ${r.tripsOpen?`<p class="mut">${r.tripsOpen} trip(s) still in progress are counted on the day they end.</p>`:''}`;}
function auto1116Open(){if(!(HOST.isMaster&&HOST.isMaster())){HOST.notice('Fuel settings are available to the Master account only.');return;}
  const I=auto1116Info(S.p),srv=!!(MARKS['Z|autoSrv']&&MARKS['Z|autoSrv'].on),w=weekOf(plus(todayRT(),-7)),run=I.run;
  const el=dlg119('Fuel settings',`<div class="v1116-row"><div><b>Get miles from Samsara automatically</b><div class="mut">Every day at 5:00 AM Eastern, the last 7 days. A day that came from a file you uploaded is never overwritten.${srv?'':'<br>Not switched on at the server yet – the switch stays off. Preview works.'}</div></div>
    <label class="v1116-sw" title="${srv?'':'Saving is not switched on at the server yet'}"><input type="checkbox" id="fa9-autoOn" ${I.on?'checked':''} ${srv?'':'disabled'}><i></i></label></div>
    <h5>Fetch now for a date range</h5><div class="v1116-row l"><input type="date" id="fa9-autoFrom" value="${w.start}" max="${plus(todayRT(),-1)}"> to <input type="date" id="fa9-autoTo" value="${w.end}" max="${plus(todayRT(),-1)}">
      <button class="primary" data-a="prev" type="button">Preview</button><button data-a="fetch" type="button" ${srv?'':'disabled title="Saving is not switched on at the server yet"'}>Fetch now</button></div>
    <p class="mut" id="fa9-autoLast">${run&&run.at?'Last run: '+esc(auto1116T(run.at))+' · '+(run.ok===false?'failed'+(run.why?' ('+esc(run.why)+')':''):(run.trucks||0)+' trucks · '+(run.changed||0)+' days changed · '+(run.unmatched||0)+' not matched'):'No automatic run yet.'}</p>
    <div id="fa9-autoOut"></div>`,async(b,box)=>{const a=b.dataset.a;if(a!=='prev'&&a!=='fetch')return;
      const f=box.querySelector('#fa9-autoFrom').value,t=box.querySelector('#fa9-autoTo').value,out=box.querySelector('#fa9-autoOut');
      if(!f||!t||f>t){out.innerHTML='<p class="v1116-err">The start date has to be on or before the end date.</p>';return;}
      if(days({start:f,end:t})>31){out.innerHTML='<p class="v1116-err">Pick 31 days or fewer.</p>';return;}
      box.querySelectorAll('button[data-a]').forEach(x=>{if(x.dataset.a!=='close')x.disabled=true;});out.innerHTML='<p class="mut">Asking the server… this can take up to a minute.</p>';
      let r;try{r=await HOST.autoMiles({op:'miles',from:f,to:t,preview:a==='prev'});}catch(e){r={ok:false,reason:'net',why:String(e&&e.message||e)};}
      if(!box.isConnected)return;box.querySelector('[data-a="prev"]').disabled=false;box.querySelector('[data-a="fetch"]').disabled=!srv;
      if(r&&r.ok&&!r.preview){out.innerHTML=`<p><b>Saved.</b> ${r.trucks} trucks · ${r.changed||0} days changed.</p>`;try{await HOST.refresh&&HOST.refresh();}catch(e){}loadAll();render();return;}
      out.innerHTML=auto1116Res(r);});
  const bx=el&&el.querySelector('.box');if(bx)bx.classList.add('v1116-box');
  const sw=el&&el.querySelector('#fa9-autoOn');if(sw)sw.addEventListener('change',async()=>{const on=sw.checked;try{await setMark('Z|autoMiles',{on,by:S.demoBy,at:nowIso()},{action:'automatic Samsara miles switched '+(on?'on':'off')});render();toast('Automatic Samsara miles: '+(on?'on':'off'));}catch(e){sw.checked=!on;HOST.notice(e.message||String(e));}});}
async function auto1116Retry(){const b=$('autoRetry');if(b){b.disabled=true;}toast('Asking the server to fetch miles from Samsara…',null,60000);
  let r;try{r=await HOST.autoMiles({op:'run'});}catch(e){r={ok:false,why:String(e&&e.message||e)};}
  if(r&&r.ok){loadAll();render();toast('Miles updated from Samsara · '+(r.trucks||0)+' trucks');}
  else{if(b)b.disabled=false;toast(r&&r.reason==='saving-off'?'Saving is not switched on at the server yet.':'Samsara was not reached. '+((r&&r.why)||'Try again in a minute.'),null,8000);}}
/* a file day always wins over an automatic day of the same truck and day; one automatic day per truck and day (view only - nothing is deleted from the store) */
function auto1116Dedupe(){const F=new Set(),A=new Set();MILEAGE.forEach(x=>{if(x.day&&!x.void&&x.vehicleId&&x.provider!==AUTO1116)F.add(x.vehicleId+'|'+x.date);});
  for(let i=MILEAGE.length-1;i>=0;i--){const x=MILEAGE[i];if(!x.day||x.void||!x.vehicleId||x.provider!==AUTO1116)continue;const k=x.vehicleId+'|'+x.date;if(F.has(k)||A.has(k))MILEAGE.splice(i,1);else A.add(k);}}
