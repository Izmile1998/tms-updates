"""1.0.976 - FLEET > Fuel: one Fuel window (Report / Purchases / State Mileage) built from the approved Fuel Audit V9 design.

- Ribbon: "Fuel Purchases" is renamed "Fuel" (same pump icon); the separate "Fuel Reports" button is removed. Anything
  that opened Fuel Purchases or Fuel Reports opens the Fuel window (Purchases / Report tab).
- The window is an ordinary PCS window (move, resize, minimise, maximise, close, task bar, saved position).
- Data: no new database and no second sync. Fuel records are kept in the company's existing fuel store, which the PCS
  save / offline queue / version check / merge already handle. New lists inside that store: wk<year>, led<year>,
  mil<year>, fbatches, fnotes, flog. The records entered before ("purchases", "mileage") are read as they are.
- No sample data, no test controls and no private browser database from the V9 file are carried over.
- The module source is generated from the V9 file: fuel976.js, fuel976.css, fuel976.html (next to this file).
"""
import json, os

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

HERE = os.path.dirname(os.path.abspath(__file__))
def rd(n):
    return open(os.path.join(HERE, n), encoding='utf8').read()

GLUE = r"""
/* ===== V976: Fuel window (Report / Purchases / State Mileage) ===== */
const FA9K='fuelpurchases';let fa9Tab='report',fa9Co='',fa9User='';
function fa9Read(){let o=null;try{o=JSON.parse(localStorage.getItem(STORE+'_fuel')||'null');}catch(e){}return o&&typeof o==='object'&&!Array.isArray(o)?o:{};}
/* the Fuel Purchases form keeps saving its two lists; every other fuel list in the store is left exactly as it is */
v8FuelSave=function(){try{const o=fa9Read();o.purchases=v8FuelData.purchases;o.mileage=v8FuelData.mileage;localStorage.setItem(STORE+'_fuel',JSON.stringify(o));return true}catch(e){alert('Fuel records could not be saved: '+e.message);return false;}};
function fa9Vid(t){let n='';try{n=v969Num(t.truck);if(n&&v969Hold().has(n))n='';}catch(e){}return 'T:'+(n||String(t.truck));}
function fa9Me(){try{const u=v9User();return String((u&&u.name)||(cloud&&cloud.profile&&cloud.profile.full_name)||activeUser||'').trim();}catch(e){return String(activeUser||'');}}
function fa9PrefKey(){return 'fa9prefs:'+String(activeCompany||'')+':'+String(activeUser||'').toLowerCase();}
/* window permissions were set per ribbon button name; the old names keep working for the one Fuel window */
function fa9Mode(){try{if(v9IsMaster())return 'edit';const u=v9User(),w=(u&&u.win)||{};const a=[w['Fuel'],w['Fuel Purchases']];
  if(a.includes('hide')||(w['Fuel']==null&&w['Fuel Purchases']==null&&w['Fuel Reports']==='hide'))return 'hide';if(a.includes('view')||w['Fuel Reports']==='view')return 'view';}catch(e){}return 'edit';}
{const o=v110Mode;v110Mode=function(key){if(key===FA9K||key==='fuelreports')return fa9Mode();return o.apply(this,arguments);};}
const fa9Host=()=>({
 startTab:fa9Tab,
 user:fa9Me,
 canWrite:()=>{try{return !!signedIn&&fa9Mode()==='edit';}catch(e){return false;}},
 active:()=>{try{const w=mdiWindows.get(FA9K);return !!w&&mdiActive===FA9K&&!w.minimized;}catch(e){return false;}},
 read:fa9Read,
 raw:()=>{try{return localStorage.getItem(STORE+'_fuel')||'';}catch(e){return '';}},
 write:o=>{localStorage.setItem(STORE+'_fuel',JSON.stringify(o));try{cloudFlushNow();}catch(e){}},
 vehicles:()=>{const out=[],seen=new Set();for(const t of (trucksData||[])){if(!t||t.truck==null||String(t.truck).trim()==='')continue;const id=fa9Vid(t);if(seen.has(id))continue;seen.add(id);
   let drv='';try{const d=v8FuelDrvOf(t.truck);drv=(d&&d.name)||'';}catch(e){}
   out.push({id,unit:String(t.truck),vin:String(t.vin||''),driver:drv,active:String(t.status||'Active')!=='Inactive',provider:'',card:''});}return out;},
 findVehicle:u=>{try{const t=v969Find(u);return t?fa9Vid(t):null;}catch(e){return null;}},
 drivers:()=>{try{return (db.drivers||[]).filter(d=>d&&d.id!=null).map(d=>({id:String(d.id),first:String(d.first||''),last:String(d.last||''),name:String(d.name||((d.first||'')+' '+(d.last||''))).trim(),phone:String(d.phone||''),email:String(d.email||''),status:String(d.status||'')}));}catch(e){return [];}},
 odoHist:()=>{try{return db.mileHist||{};}catch(e){return {};}},
 mileCalc:(a,s,e,m)=>PCSMILE.calc(a,s,e,m),   /* the one mileage calculation, shared with Maintenance Reports > Mileage */
 prefs:()=>{try{return JSON.parse(localStorage.getItem(fa9PrefKey())||'null')||{};}catch(e){return {};}},
 savePrefs:o=>{try{cloudRawSet.call(localStorage,fa9PrefKey(),JSON.stringify(o));}catch(e){}},
 notice:m=>{try{v13Notice(String(m),'Fuel');}catch(e){alert(m);}},
 ask:m=>new Promise(res=>{try{v11Ask('Fuel',String(m),()=>res(true));}catch(e){res(confirm(m));}}),
 prompt:(m,ph)=>new Promise(res=>{try{v44Prompt('Fuel',String(m),ph||'',v=>res(v),()=>res(null));}catch(e){res(prompt(m));}}),
 print:(title,html)=>{v98PrintHtml(title,'<style>@page{size:letter landscape;margin:9mm}</style>'+html);},
 editLive:id=>{try{v8FuelLoad();v8FuelMode='purchases';v8FuelEdit(true,id);}catch(e){}},
 deleteLive:id=>{try{v8FuelLoad();v8FuelMode='purchases';v8FuelDelete(id);}catch(e){}}
});
function fa9Ensure(){const w=mdiWindows.get(FA9K);if(!w||!w.pane)return;const p=w.pane;
 const cur=window.FA9&&FA9.cur,host=p.querySelector('.fa9');
 if(cur&&host&&cur.root===host&&fa9Co===activeCompany&&fa9User===String(activeUser||'')){try{cur.reload(false);}catch(e){}return;}
 try{FA9.unmount();}catch(e){}
 p.style.padding='0';p.style.overflow='hidden';p.innerHTML='<div class="fa9">'+FA9_SHELL+'</div>';fa9Co=activeCompany;fa9User=String(activeUser||'');
 try{FA9.mount(p.firstChild,fa9Host());}catch(e){p.firstChild.textContent='The Fuel window could not open: '+(e&&e.message||e);try{console.error(e);}catch(x){}}}
{const o=render;render=function(){if(module===FA9K&&mdiWindows.get(FA9K)?.pane){fa9Ensure();try{status('Fuel');}catch(e){}return;}return o.apply(this,arguments);};}
headings[FA9K]='Fuel';try{v8Names[FA9K]='Fuel';}catch(e){}
/* one window: the old Fuel Reports key opens the Report tab, Fuel Purchases links open the Purchases tab */
{const o=mdiOpen;mdiOpen=function(m,originEl){
  if(m==='fuelreports'||m===FA9K){const want=m==='fuelreports'?'report':(fa9FromRibbon?'report':'purchases');fa9FromRibbon=false;const had=mdiWindows.has(FA9K);if(!had)fa9Tab=want;
   const r=o.call(this,FA9K,originEl);
   if(!had&&mdiWindows.has(FA9K)){const w=mdiWindows.get(FA9K);try{if(!(typeof V971G!=='undefined'&&V971G.all()[FA9K])){const d=mdiDesktop(),W=Math.min(1280,d.clientWidth-16),H=Math.min(740,d.clientHeight-12);mdiSetRect(w,{left:Math.max(0,(d.clientWidth-W)/2),top:Math.max(0,(d.clientHeight-H)/2),width:W,height:H});}}catch(e){}fa9Ensure();}
   else if(had){try{FA9.cur&&FA9.cur.show(m==='fuelreports'?'report':null);}catch(e){}}
   return r;}
  return o.apply(this,arguments);};}
let fa9FromRibbon=false;
{const o=mdiTryClose;mdiTryClose=function(key){const r=o.apply(this,arguments);try{if(key===FA9K&&r&&!mdiWindows.has(FA9K))FA9.unmount();}catch(e){}return r;};}
/* other people's changes and edits made elsewhere in PCS: re-read only when the fuel store or truck list really changed */
{const o=cloudRefreshUi;cloudRefreshUi=function(){const r=o.apply(this,arguments);try{if(mdiWindows.has(FA9K)&&FA9.cur)FA9.cur.reload(false);}catch(e){}return r;};}
/* Esc inside Fuel: closes the open pop-up / details first, then clears the row selection; only then PCS handles it */
window.addEventListener('keydown',function(e){try{if(e.key!=='Escape'||e.repeat||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey)return;
  const c=window.FA9&&FA9.cur;if(!c||!mdiWindows.has(FA9K)||mdiActive!==FA9K)return;
  if(document.querySelector('#v11ConfirmShade:not([hidden]),.v44-shade,#v13Notice:not([hidden]),.v80-ddp,.v973-cm:not([hidden])'))return;
  if(c.escStep()){e.preventDefault();e.stopImmediatePropagation();}}catch(x){}},true);
/* ribbon: one Fuel button; an account that had Fuel Purchases hidden keeps it hidden */
{const o=setRibbon;setRibbon=function(tab){const r=o.apply(this,arguments);try{if(tab==='fleet'){document.querySelectorAll('#expressRibbon .ribbon-item').forEach(b=>{const l=(b.lastElementChild&&b.lastElementChild.textContent||'').trim();if(l==='Fuel'){if(signedIn&&fa9Mode()==='hide')b.hidden=true;b.addEventListener('click',()=>{fa9FromRibbon=true;},true);}});
   document.querySelectorAll('#expressRibbon .ribbon-group').forEach(g=>{if(g.querySelectorAll('.ribbon-item:not([hidden])').length===0)g.hidden=true;});}}catch(e){}return r;};}
"""

def patch(s):
    # ribbon: Fuel Purchases -> Fuel, Fuel Reports removed
    s = rep(s, "{label:'Fuel',items:[['Fuel<br>Purchases','⛽','rb-red',()=>mdiOpen('fuelpurchases')],['Fuel<br>Reports','📄','rb-blue',()=>mdiOpen('fuelreports')]]}",
               "{label:'Fuel',items:[['Fuel','⛽','rb-red',()=>mdiOpen('fuelpurchases')]]}")
    # a full backup contains every fuel list
    s = rep(s, "trucks:trucksData,lists:v5Aux,fuel:v8FuelData};", "trucks:trucksData,lists:v5Aux,fuel:Object.assign(fa9Read(),v8FuelData)};")
    # view-only accounts: the Fuel window refuses every save itself, so looking around (tabs, periods, truck details, help) stays available, like Estimates
    s = rep(s, "t.closest('.mdi-title,.v110-ask,.est-host.est-ro,.v974-x,.li-imx')", "t.closest('.mdi-title,.v110-ask,.est-host.est-ro,.v974-x,.li-imx,.fa9')")
    # fuel import lists: a line's id is the provider's own transaction number (or the weekly report's fingerprint), so the same id on two
    # computers is the same record - never a second one. Without this, two people importing the same file at the same moment got every
    # line twice (the general rule renumbers "two new records with one number", which is right for work orders, not for card transactions).
    s = rep(s, "if(!v102DeepEqual(rv,v)){renumberOurs(k,v);continue;}",
               "if(!v102DeepEqual(rv,v)){if(/^fuel:(led|mil|wk)\\d|^fuel:frdrv$/.test(String(key||'')))continue; /* V976: keep the copy already in the cloud */ renumberOurs(k,v);continue;}")
    js, css, shell = rd('fuel976.js'), rd('fuel976.css'), rd('fuel976.html')
    assert '</script' not in js.lower() and '</script' not in shell.lower() and '</style' not in css.lower()
    block = ("\n/* V976 Fuel: styles and window layout */\n(function(){const st=document.createElement('style');st.id='fa9Css';st.textContent=" + json.dumps(css, ensure_ascii=False) + ";document.head.appendChild(st);})();\n"
             "const FA9_SHELL=" + json.dumps(shell, ensure_ascii=False) + ";\n" + js + GLUE)
    a = "// Reread fuel data on manual local refresh."
    assert s.count(a) == 1, 'anchor'
    i = s.index(a)
    return s[:i] + block + s[i:]
