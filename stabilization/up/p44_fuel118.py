"""1.1.8 - Fuel: the Metric guide follows the Report as it is now, and each of its tables can be copied.

* The guide lists, in the order of the screen, the six header figures, Details, the coverage chips, the truck table,
  the conditions (limits still read from the Fuel settings) and every audit finding the Report can show (read from the
  Fuel window's own list, so a finding added later appears here by itself).
* A copy icon (the same one as on a work-order description) fades in at the right of a table's header while the mouse
  is over that table. It copies that table as rows and columns (plain text with tabs + an HTML table).
* Nothing is stored and no figure is calculated here.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

CSS = r"""
.v981-g .gh{display:flex;align-items:center;min-height:24px;padding-top:0;padding-bottom:0}
.v981-g .gh.g4{background:#dcd0f2}.v981-g .gh.g5{background:#f8d7ae}.v981-g .gh.g6{background:#dfe4ea}
.v981-g .t b{flex:0 0 132px}
.v981-g .t.w span{opacity:.85}
.v981-g .v118-cp{margin-left:auto;width:26px;height:22px;padding:0;display:grid;place-items:center;border:0;border-radius:6px;background:transparent;color:#5b6a7d;cursor:pointer;opacity:0;transition:opacity .35s ease,background .2s;box-shadow:none;min-height:0}
.v981-g .grp:hover .v118-cp,.v981-g .v118-cp:focus-visible{opacity:.85}
.v981-g .v118-cp:hover{opacity:1;background:rgba(74,127,193,.18);color:#2f6db5}
.v981-g .v118-cp.done{opacity:1;color:#1b7a3d;background:rgba(46,139,87,.16)}
.v981-g .v118-cp svg{pointer-events:none}
@media print{.v981-g .v118-cp{display:none!important}}
"""

JS = r"""const CPI='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></svg>',CPK='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
const G118=[['Header figures','g1',[['Miles driven','miles of the trucks that have a miles record','from the Samsara miles file'],['Total billed','everything the cards charged','diesel + DEF + fees'],['Total saved','card discount on diesel','before discount − diesel cost'],['Diesel gallons','diesel only; DEF is not counted','from fuel card'],['Diesel price / gal','paid per diesel gallon','diesel cost ÷ diesel gallons'],['Saved / gal','discount per diesel gallon','total saved ÷ diesel gallons'],['Small line under a figure','its split, or the change against the period before',''],['Amber *','the two periods do not have the same trucks reporting miles; the totals are not adjusted','']]],
 ['Details','g4',[['Diesel before discount','diesel at the pump price','from fuel card'],['Diesel cost','what was billed for diesel','before discount − discount'],['Diesel savings %','share of the pump price saved','total saved ÷ before discount × 100'],['Billed breakdown','Diesel, DEF and Fees with their share of Total billed',''],['Fees','everything billed that is not diesel or DEF','total billed − diesel − DEF'],['Compared to …','change of Total billed, Miles and price per gallon; no cause is assumed','this period − the one before'],['Trucks to check','trucks with purchases whose condition is Need to check','']]],
 ['Coverage and switches','g6',[['Miles through …','last day with uploaded miles; “66 of 87 trucks” = trucks with miles for every uploaded day',''],['Fuel through …','last day covered by an imported card file',''],['Show idle trucks','idle = nothing bought, a miles record of exactly 0 and nothing to check; hidden until switched on',''],['Not ours','counted in every total, raises no warnings','']]],
 ['Truck table','g2',[['Miles','miles of the truck in the period','from the Samsara miles file'],['Total billed','all card charges for the truck','diesel + DEF + other'],['Gallons','diesel gallons','from fuel card'],['$/mi','cost per mile','total billed ÷ miles'],['MPG','miles per diesel gallon bought','miles ÷ diesel gallons']]]];
const FDEF={MPG_LOW:'Low MPG',MPG_HIGH:'High MPG',NO_FUEL:'Drove, but no fuel purchases',NO_MILES:'Bought fuel, but no miles',PERIOD_GAL:'High fuel volume',CPM_HIGH:'High cost per mile',LARGE_TXN:'Unusual fuel purchase',DUPLICATE:'Duplicate purchase',UNMAPPED:'Unit not matched',REPORT_FLAG:'Flagged on the weekly report',INACTIVE_ACTIVITY:'Inactive truck has activity',DRIVER_UNLINKED:'Driver not linked'};
function findRows(){const r=rules();let S0=FDEF;try{const x=window.FA9&&FA9.cur&&FA9.cur.SHORT;if(x)S0=x;}catch(e){}
 const W={MPG_LOW:'MPG below '+N(r.mpgMin,1)+': more gallons bought than the miles explain – check the unit number on the purchases',MPG_HIGH:'MPG above '+N(r.mpgMax,1)+': fuel may have been bought another way, or a purchase is missing',NO_FUEL:N(r.noFuelMinMiles)+' miles or more and nothing bought on a card – cash, another card or a missing report',NO_MILES:'diesel bought but no miles record for the truck – check the miles file and the unit number',PERIOD_GAL:'more than '+N(r.periodGallonsPerWeek)+' gallons of diesel in a week',CPM_HIGH:'total billed above $'+N(r.costPerMileMax,2)+' per mile',LARGE_TXN:'one purchase over '+N(r.singlePurchaseGallons)+' gallons',DUPLICATE:'the same purchase appears twice',UNMAPPED:'purchase with a unit number PCS does not know',REPORT_FLAG:'the weekly report itself marks this truck to check',INACTIVE_ACTIVITY:'the truck is inactive in PCS but has fuel or miles',DRIVER_UNLINKED:'the card driver is not linked to a PCS driver (information only)'};
 const out=Object.keys(S0).map(k=>[S0[k],W[k]||'',null]);out.push(['Miles recorded on some days','miles are missing for part of the uploaded days, so MPG and $/mi are not checked',null]);return out;}
const TOOL=[['Import','bring in a card report or a miles file (or drop the file on the window)',null],['Financial details','before discount, discount, expected and recorded cost by card, reconciliation',null],['Period and filters','show or hide the period row',null],['Compare','compare with another period; the small lines then show the change in %',null],['Ask AI','ask a question about the figures on screen',null],['Refresh','read the data again',null],['Choose columns','show or hide table columns',null],['Print','print the Report, this view or the spreadsheet layout',null]];
function ruleList(){const r=rules();return ['MPG below '+N(r.mpgMin,1)+' or above '+N(r.mpgMax,1),'over $'+N(r.costPerMileMax,2)+' per mile',N(r.noFuelMinMiles)+'+ miles and no fuel','fuel bought and no miles','over '+N(r.periodGallonsPerWeek)+' gallons in a week','one purchase over '+N(r.singlePurchaseGallons)+' gallons','truck not in PCS','inactive truck with activity'];}
function body(){const row=a=>`<div class="t${a[2]==null?' w':''}" data-q="${E(a.filter(Boolean).join(' ').toLowerCase())}"><b>${E(a[0])}</b><span>${E(a[1])}</span>${a[2]?`<code>${E(a[2])}</code>`:''}</div>`,
  gh=(h,c)=>`<div class="gh ${c}">${E(h)}<button type="button" class="v118-cp" title="Copy this table" aria-label="Copy the table ${E(h)}">${CPI}</button></div>`,grp=(h,c,rows)=>`<div class="grp" data-g="${E(h)}">${gh(h,c)}${rows.map(row).join('')}</div>`;
 return G118.slice(0,4).map(g=>grp(g[0],g[1],g[2])).join('')+
  `<div class="grp" data-g="Condition">${gh('Condition','g3')}<div class="cl" data-q="normal need to check inactive condition"><i class="ok">Normal</i><i class="chk">Need to check</i><i class="in">Inactive</i></div><ul>${ruleList().map(x=>`<li data-q="${E(x.toLowerCase())}">${E(x)}</li>`).join('')}</ul></div>`+
  grp('Audit findings','g5',findRows())+grp('Toolbar','g6',TOOL)+`<div class="no" hidden>No term matches.</div>`;}
function copyRows(g){const rows=[];g.querySelectorAll('.t').forEach(t=>{if(t.hidden)return;const c=t.querySelector('code');rows.push([t.querySelector('b').textContent,t.querySelector('span').textContent,c?c.textContent:'']);});
 const cl=g.querySelector('.cl');if(cl&&!cl.hidden)rows.push(['Conditions',[...cl.children].map(x=>x.textContent).join(' · '),'']);g.querySelectorAll('li').forEach(li=>{if(!li.hidden)rows.push(['Need to check when',li.textContent,'']);});
 const third=rows.some(r=>r[2]);return {head:[g.dataset.g,'Meaning'].concat(third?['How it is worked out']:[]),rows:rows.map(r=>third?r:r.slice(0,2))};}
async function copyGrp(btn){const g=btn.closest('.grp');if(!g)return;const T=copyRows(g),all=[T.head].concat(T.rows),text=all.map(r=>r.join('\t')).join('\n'),
  html='<table border="1" cellspacing="0" cellpadding="4" style="border-collapse:collapse;font:11pt Calibri,Arial,sans-serif"><tr>'+T.head.map(h=>'<th align="left" style="background:#eef1f5">'+E(h)+'</th>').join('')+'</tr>'+T.rows.map(r=>'<tr>'+r.map((c,i)=>'<td'+(i?'':' style="font-weight:bold"')+'>'+E(c)+'</td>').join('')+'</tr>').join('')+'</table>';
 let ok=false;try{if(navigator.clipboard&&window.ClipboardItem){await navigator.clipboard.write([new ClipboardItem({'text/plain':new Blob([text],{type:'text/plain'}),'text/html':new Blob([html],{type:'text/html'})})]);ok=true;}}catch(e){}
 if(!ok){try{await navigator.clipboard.writeText(text);ok=true;}catch(e){}}
 if(!ok){try{const ta=document.createElement('textarea');ta.value=text;ta.style.cssText='position:fixed;left:-9999px;top:0';document.body.appendChild(ta);ta.select();ok=document.execCommand('copy');ta.remove();}catch(e){}}
 window.FA981&&(window.FA981.lastCopy={text,html,ok});
 if(ok){btn.classList.add('done');btn.innerHTML=CPK;btn.title='Copied';setTimeout(()=>{if(btn.isConnected){btn.classList.remove('done');btn.innerHTML=CPI;btn.title='Copy this table';}},1300);}
 else{btn.title='Copy did not work in this browser';}}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.v981-g .v118-cp');if(!b)return;e.preventDefault();e.stopPropagation();copyGrp(b);},true);
"""

def patch(s):
    assert 'G118=' not in s
    i = s.index("const MONEY=[['Retail price'"); j = s.index("function filter(p,q){q=String(q||'').toLowerCase().trim();let any=false;", i)
    assert s.count("const MONEY=[['Retail price'") == 1 and "function body(){" in s[i:j] and "function ruleList(){" in s[i:j]
    s = s[:i] + JS + s[j:]
    s = rep(s, ".v981-g .no{padding:10px;opacity:.7}\n", ".v981-g .no{padding:10px;opacity:.7}\n" + CSS.lstrip('\n'))
    s = rep(s, " if(!had)place(640,520);", " if(!had)place(720,600);")
    return s
