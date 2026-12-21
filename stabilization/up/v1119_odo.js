/* V1119 - Fuel: automatic Samsara miles are counted from the odometer at midnight US Eastern (engine odometer, then GPS
   odometer, then trips). A day record of the run carries src ('engine' | 'gps' | 'trips') and tm (the trip miles of that day).
   A truck whose odometer miles and trip miles differ by more than 10% and more than 50 miles (a day or a Monday-Sunday week)
   is listed in Needs review with both numbers; the odometer miles stay in use. */
const SRC1119={engine:'engine odometer',gps:'GPS odometer',trips:'trips'};
const auto1119Dis=(o,t)=>Math.abs(o-t)>50&&Math.abs(o-t)>0.1*Math.max(o,0.1);
function auto1119Flags(){const W=new Map(),out=[];
  for(const x of MILEAGE){if(!x.day||x.void||x.provider!==AUTO1116||!x.src||x.src==='trips'||typeof x.tm!=='number')continue;
    const w=weekOf(x.date).start,v=x.vehicleId&&VEHICLES.find(q=>q.id===x.vehicleId),unit=v?v.unit:x.unitRaw,k=normUnit(unit)+'|'+w;let o=W.get(k);
    if(!o){o={unit,w,odo:0,trips:0,bad:[]};W.set(k,o);}o.odo+=Number(x.miles)||0;o.trips+=x.tm;if(auto1119Dis(Number(x.miles)||0,x.tm))o.bad.push(x.date);}
  for(const o of W.values()){if(!(auto1119Dis(o.odo,o.trips)||o.bad.length))continue;const id='O|'+normUnit(o.unit)+'|'+o.w;if(MARKS[id])continue;
    out.push({t:'odo',id,unit:o.unit,w:o.w,odo:r1(o.odo),trips:r1(o.trips),bad:o.bad.sort()});}
  return out.sort((a,b)=>a.w<b.w?1:a.w>b.w?-1:String(a.unit).localeCompare(String(b.unit),undefined,{numeric:true}));}
function auto1116Res(r){const n1=x=>Number(x).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1});
  if(!r||!r.ok){const nd=r&&(r.reason==='no-day'||/^No finished day/.test(r.why||''));
    return `<p class="v1116-err">${esc(nd?r.why:r&&r.reason==='saving-off'?'Saving is not switched on at the server yet. Use Preview.':r&&r.reason==='forbidden'?(r.why||'Only the Master account can do this.'):r&&r.reason==='off'?'Cloud sync is off on this computer, so the server cannot be asked.':'Samsara was not reached. '+((r&&r.why)||'Try again in a minute.'))}</p>`;}
  const odo=r.method==='odometer';
  const U=r.units.map(u=>{const v=auto1116Veh(u),c={add:0,change:0,same:0,file:0},s={};let mi=0,kept=0;u.days.forEach(d=>{c[d[1]]++;mi+=d[0];kept+=d[1]==='file'?d[2]:d[0];if(d[3]&&(d[0]>0||d[4]>0))s[d[3]]=(s[d[3]]||0)+1;});
    if(odo&&!Object.keys(s).length&&u.days[0]&&u.days[0][3])s[u.days[0][3]]=u.days.length;return {u,v,c,s,mi:r1(mi),kept:r1(kept)};});
  const ok=U.filter(x=>x.v),no=U.filter(x=>!x.v),C=r.count,pd=r.dates.map((_,i)=>r1(sum(ok,x=>x.u.days[i][0]))),tot=r1(sum(ok,x=>x.mi)),kept=r1(sum(ok,x=>x.kept));
  const st=c=>[c.add?c.add+' new':'',c.change?c.change+' changed':'',c.same?c.same+' same':'',c.file?c.file+' kept from your file':''].filter(Boolean).join(' · ');
  const src=s=>{const K=['engine','gps','trips'].filter(k=>s[k]);return K.length===1?SRC1119[K[0]]:K.map(k=>SRC1119[k]+' '+s[k]+' d').join(' · ');};
  const B=r.bySrc||null,FL=(r.flags||[]);
  return `<div class="v1116-sum"><b>Preview · nothing was saved</b><br>${esc(md(r.from))} – ${esc(md(r.to))} · ${ok.length} trucks · ${r.dates.length} days · <b>${n1(tot)} miles from Samsara</b>${no.length?' · <b>'+no.length+' not matched</b> ('+n1(r1(sum(no,x=>x.mi)))+' mi, not counted)':''}${C.file&&Math.abs(kept-tot)>=0.05?`<br>${C.file} truck-days are kept from a file you uploaded, so the stored total for these days stays ${n1(kept)} miles.`:''}</div>
  ${odo?`<p>Method: odometer at midnight US Eastern minus the midnight before.${B?` Truck-days by source: engine odometer <b>${B.engine||0}</b> · GPS odometer <b>${B.gps||0}</b> · trips <b>${B.trips||0}</b>.`:''}</p>`:''}
  <p>Would save: <b>${C.add}</b> new truck-days · <b>${C.change}</b> changed · ${C.same} already the same · ${C.file} kept from a file you uploaded (never overwritten).</p>
  ${no.length?`<h5>Not matched – would go to Needs review</h5><table class="mini"><thead><tr><th>Samsara vehicle</th><th class="num">Miles</th></tr></thead><tbody>${no.map(x=>`<tr><td>${esc(x.u.name)}</td><td class="num">${n1(x.mi)}</td></tr>`).join('')}</tbody></table>`:''}
  ${FL.length?`<h5>Odometer and trips do not agree – the odometer miles are used, the truck goes to Needs review</h5><table class="mini" id="fa9-autoFlags"><thead><tr><th>Samsara vehicle</th><th>Week of</th><th class="num">Odometer</th><th class="num">Trips</th><th class="num">Difference</th></tr></thead><tbody>${FL.map(x=>`<tr><td>${esc(x.name)}</td><td>${esc(md(x.week))}</td><td class="num">${n1(x.odo)}</td><td class="num">${n1(x.trips)}</td><td class="num">${n1(r1(Math.abs(x.odo-x.trips)))}</td></tr>`).join('')}</tbody></table>`:''}
  <h5>Per day${no.length?' (matched trucks)':''}</h5><table class="mini"><thead><tr>${r.dates.map(d=>`<th class="num">${esc(md(d))}</th>`).join('')}<th class="num">Total</th></tr></thead><tbody><tr>${pd.map(x=>`<td class="num">${n1(x)}</td>`).join('')}<td class="num"><b>${n1(r1(sum(pd,x=>x)))}</b></td></tr></tbody></table>
  <h5>Per truck</h5><div class="v1116-scroll"><table class="mini" id="fa9-autoTrucks"><thead><tr><th>Truck</th><th>Samsara vehicle</th><th class="num">Miles</th>${odo?'<th>Source</th>':''}<th>What would happen</th></tr></thead><tbody>${ok.sort((a,b)=>String(a.v.unit).localeCompare(String(b.v.unit),undefined,{numeric:true})).map(x=>`<tr><td>${esc(x.v.unit)}</td><td>${esc(x.u.name)}</td><td class="num">${n1(x.mi)}</td>${odo?`<td>${esc(src(x.s))}</td>`:''}<td>${esc(st(x.c))}</td></tr>`).join('')}</tbody></table></div>`;}
