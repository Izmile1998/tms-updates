"""1.0.980 - Fuel: automatic import, live weekly report on Eastern weeks, yellow band, A4 print preview, "not in PCS".

Fuel module (fuel976.js / .css / .html, put into the page by p26):
* every purchase is kept with its own date and time in US Eastern; a week is Monday to Sunday Eastern and every figure
  on the Report is summed from the purchases and miles inside the selected dates;
* recognised fuel card files are imported as soon as they are dropped or chosen (several at once), with one result line;
* the Report shows one yellow band with eight figures and a coloured Condition picker in every row;
* a truck number or driver name that is not in PCS is shown with a red dashed underline; double-click opens a quick add;
* the Report prints through an A4 print preview (portrait / landscape, page arrows).

This step gives the Fuel window the app-side helpers it needs (window.FA980):
* add a driver with the app's own "Quick add to HR" card (v72QuickHr);
* add a truck to Lists > Trucks with a card of the same look, or say "Not my truck";
* the company name for the printed report.
"""
import json


def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)


CSS = """
/* V980: quick-add cards opened from the Fuel window */
.v980-card .v980-cx{position:absolute;top:8px;right:8px;width:24px;height:22px;border:1px solid #9d2a23;border-radius:3px;background:#d0342c;color:#fff;font-weight:700;font-size:12px;line-height:1;cursor:pointer;padding:0}
.v980-card .v980-cx:hover{background:#b3261e}
.v980-card{position:relative}
.v980-card .v72-row input[readonly]{background:#f1f4f8;color:#44505f}
body.v14-dark .v980-card .v72-row input[readonly]{background:#2a3442;color:#c7d2df}
.v980-card .v980-alt{margin-right:auto}
.v980-card .v980-nm{display:none;margin-top:10px;border-top:1px solid #d5dde7;padding-top:8px}
.v980-card.nm .v980-nm{display:block}.v980-card.nm .v980-main{display:none}
.v980-card .v980-nm p{font:12px Tahoma,Arial,sans-serif;margin:0 0 6px}
"""

JS = r"""
/* ===== V980: quick add from the Fuel window (same cards and code path as the HR quick add) ===== */
window.FA980=(function(){
 const adm=()=>{try{return !!v9IsAdm();}catch(e){return false;}};
 const canW=()=>{try{return !!signedIn&&fa9Mode()==='edit';}catch(e){return false;}};
 function xBtn(sh,close){try{const c=sh.querySelector('.v11-confirm');if(!c||c.querySelector('.v980-cx'))return;c.classList.add('v980-card');const b=document.createElement('button');b.type='button';b.className='v980-cx';b.title='Close (Esc)';b.textContent='✕';b.onclick=close;c.appendChild(b);}catch(e){}}
 function addDriver(name,truck,done){
  v72QuickHr(String(name||''),nm=>{try{done&&done(nm);}catch(e){}});
  const sh=document.getElementById('v72Qa');if(!sh)return;
  xBtn(sh,()=>{const b=sh.querySelector('.v44-no');if(b)b.click();});
  if(truck){const er=sh.querySelector('#v72QE');if(er)er.insertAdjacentHTML('beforebegin','<div class="v72-row"><label>Truck (from the fuel file)<input class="v44-input" id="v980QDT" readonly value="'+esc(String(truck))+'"></label></div>');}
 }
 function addTruck(o,cb){
  const old=document.getElementById('v980Qt');if(old)old.remove();
  const offs=[...new Set(['Company'].concat((typeof trucksData!=='undefined'&&trucksData||[]).map(t=>String(t&&t.off||'').trim()).filter(Boolean)))];
  const sh=document.createElement('div');sh.className='v11-shade v44-shade';sh.id='v980Qt';sh.style.zIndex=3800000;
  sh.innerHTML=`<div class="v11-confirm v44-card v72-card v980-card" role="dialog" aria-modal="true"><div class="v11-confirm-title">Quick add to Truck list</div><div class="v44-body">
   <div class="v980-main">
   <div class="v72-row"><label>Unit number<input class="v44-input" id="v980QU" value="${esc(o.unit)}"></label><label>Ownership<select class="v72-sel" id="v980QO">${offs.map(x=>`<option>${esc(x)}</option>`).join('')}</select></label></div>
   <div class="v72-row"><label>Status<select class="v72-sel" id="v980QS"><option>Active</option><option>Inactive</option></select></label><label>Driver (from the fuel file)<input class="v44-input" id="v980QD" readonly value="${esc(o.driver||'')}"></label></div>
   <div class="v72-note">Seen in the fuel files: <b>${esc(o.seen||'')}</b> · ${o.sam?'Samsara knows this unit, so its miles will show.':'Samsara has no readings for this unit.'}</div>
   </div>
   <div class="v980-nm"><p><b>Not my truck.</b> If the number was typed wrong at the pump, pick the right truck: the purchases move to it and the same number is matched by itself next time.</p>
   <div class="v72-row"><label>Correct truck<select class="v72-sel" id="v980QM"><option value="">Choose…</option>${(o.trucks||[]).map(x=>`<option>${esc(x)}</option>`).join('')}</select></label><button type="button" class="v44-yes" id="v980QMove">Move purchases</button></div>
   <p style="margin-top:10px">Or, if these purchases do not belong to the company at all:</p>
   <div class="v72-row"><button type="button" class="v44-no" id="v980QNot">Mark as not ours</button><span style="font:11px Tahoma,Arial,sans-serif;flex:2">They stay visible in Purchases and are left out of every total.</span></div></div>
   <div class="v72-err" id="v980QE"></div></div>
   <div class="v11-confirm-buttons"><button type="button" class="v44-no v980-alt" id="v980QAlt">Not my truck</button><button type="button" class="v44-no" id="v980QC">Cancel</button><button type="button" class="v44-yes" id="v980QA">Add truck</button></div></div>`;
  const q=i=>sh.querySelector('#'+i),card=sh.querySelector('.v980-card');
  const close=()=>{sh.remove();document.removeEventListener('keydown',kk,true);};
  const kk=e=>{if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();}};
  const fin=r=>{close();try{cb&&cb(r);}catch(e){}};
  q('v980QC').onclick=close;xBtn(sh,close);
  q('v980QAlt').onclick=()=>{const on=card.classList.toggle('nm');q('v980QAlt').textContent=on?'Back':'Not my truck';q('v980QA').style.display=on?'none':'';q('v980QE').textContent='';};
  q('v980QMove').onclick=()=>{const v=q('v980QM').value;if(!v){q('v980QE').textContent='Choose the correct truck.';return;}fin({map:v});};
  q('v980QNot').onclick=()=>fin({notOurs:true});
  q('v980QA').onclick=()=>{const id=String(q('v980QU').value||'').trim();if(!id){q('v980QE').textContent='Enter the unit number.';return;}
   try{if(v969Find(id)){if(id.toUpperCase()===String(o.unit).toUpperCase()){q('v980QE').textContent='Truck '+id+' is already in the Truck list.';return;}/* 1.0.982: the number typed is a truck that exists: use it, never add it twice */try{v80CopyToast('Truck '+id+' is already in the Truck list: the purchases were moved to it');}catch(e){}fin({map:id});return;}}catch(e){}
   const L=v5Collection('trucks');
   L.push({truck:v965Canon(id),type:'',year:'',make:'',model:'',license:'',state:'',vin:'',inSvc:'',off:q('v980QO').value||'Company',status:q('v980QS').value||'Active',odom:'0',down:'',notes:'',scheduled:[],completed:[],lastSvc:'',nextSvc:''});
   if(!save()){L.pop();q('v980QE').textContent='The truck could not be saved.';return;}
   try{cloudFlushNow();}catch(e){}['trucks','listtrucks'].forEach(k=>{try{v5Rerender(k);}catch(e){}});
   try{v80CopyToast('✓ Truck '+id+' added to the Truck list');}catch(e){}
   fin(id.toUpperCase()===String(o.unit).toUpperCase()?{add:id}:{add:id,map:id});};
  document.addEventListener('keydown',kk,true);document.body.appendChild(sh);setTimeout(()=>{try{q('v980QO').focus();}catch(e){}},30);
 }
 return {canTruck:()=>canW()&&adm(),canDriver:()=>canW(),addDriver,addTruck,company:()=>{try{return String(companies[activeCompany]||'');}catch(e){return '';}}};
})();
"""


def patch(s):
    assert 'v980-band' in s and 'autoImport' in s and 'openPreview' in s, 'Fuel module 980 not in the page'
    a = "/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v977mCss';"
    s = rep(s, a, JS + "(function(){const st=document.createElement('style');st.id='v980Css';st.textContent=" + json.dumps(CSS) + ";document.head.append(st);})();\n" + a)
    return s
