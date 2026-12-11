"""1.0.981 - Fuel: Metric guide as a normal app window; every pop-up can be dragged by its title bar.

* window.FA981.openGuide() opens "Metric guide" as a standard window (title bar, minimize, maximize, red X,
  taskbar tab, resize, Esc), centred over the Fuel window. A short search box filters the terms; the print
  button is the same button the Fuel window uses. The review limits are read from the Fuel module's own
  settings (FA9.cur.RULES), so the guide cannot disagree with the report.
* One helper makes the remaining fixed pop-ups movable by their title bar: the app's confirm / notice /
  prompt / quick-add cards (.v11-confirm) and the Fuel dialogs (import, review list).
"""
def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

JS = r"""
/* V981 Fuel: Metric guide window + draggable pop-ups */
(function(){
const GK='fuelguide';
const st=document.createElement('style');st.id='v981Css';st.textContent=`
.v981-g{position:static!important;inset:auto!important;display:flex!important;flex-direction:column;height:100%!important;width:100%!important;min-height:0;overflow:hidden;background:var(--surface,#fff);color:var(--ink,#1d2733);font-size:12.5px;border:0!important;outline:0!important;box-shadow:none!important}
.v981-g .gt.tabs{display:flex;align-items:center;gap:8px;flex:none;flex-wrap:nowrap}
.v981-g .gt input{width:150px!important;min-width:150px!important;max-width:150px!important;flex:0 0 150px!important;height:26px;box-sizing:border-box;padding:2px 7px;border:1px solid var(--line,#b9c3cf);border-radius:3px;background:var(--surface,#fff);color:inherit;font:inherit;margin:0}
.v981-g .gt .sp{flex:1}
.v981-g .gb{flex:1;min-height:0;overflow:auto;padding:8px 10px 10px}
.v981-g .grp{border:1px solid var(--line,#cfd6df);border-radius:5px;margin:0 0 8px;overflow:hidden}
.v981-g .grp:last-child{margin-bottom:0}
.v981-g .gh{font-weight:700;padding:3px 9px;font-size:12px;color:#1d2733}
.v981-g .gh{text-align:left}.v981-g .gh.g1{background:#ffe27a}.v981-g .gh.g2{background:#bcd7f7}.v981-g .gh.g3{background:#bfe6c9}
.v981-g .t{display:flex;align-items:center;gap:8px;padding:3px 9px;border-top:1px solid var(--line,#e3e8ee);line-height:1.35}
.v981-g .t b{flex:0 0 118px}.v981-g .t span{flex:1;min-width:0;opacity:.85}
.v981-g .t code{flex:none;font:11px/1.3 Consolas,Menlo,monospace;background:#eceff3;color:#3d4a5a;border:1px solid #d5dbe3;border-radius:3px;padding:1px 6px;white-space:nowrap}
.v981-g .cl{display:flex;gap:8px;padding:5px 9px;border-top:1px solid var(--line,#e3e8ee)}
.v981-g .cl i{font-style:normal;font-weight:700;font-size:11.5px;border-radius:3px;padding:1px 9px}
.v981-g .cl .ok{background:#dff3e6;color:#1b7a3d}.v981-g .cl .chk{background:#fff1cf;color:#8a5200}.v981-g .cl .in{background:#fde3e1;color:#c0271f}
.v981-g ul{margin:0;padding:5px 9px 6px 26px;columns:2;column-gap:26px;border-top:1px solid var(--line,#e3e8ee)}
.v981-g li{break-inside:avoid;line-height:1.5}
.v981-g .no{padding:10px;opacity:.7}
.v981-g [hidden]{display:none!important}
.mdi-child[data-mdi-key="fuelguide"]{outline:0!important}
.mdi-child[data-mdi-key="fuelguide"] .dept-panel{zoom:1!important}
.v11-confirm-title,.v13-notice-heading,.v980-dlg header,.fa9 dialog>.modal-head{cursor:move;user-select:none}
`;document.head.appendChild(st);
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const N=(v,d)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});
const DEF={mpgMin:5,mpgMax:10,costPerMileMax:2,periodGallonsPerWeek:1500,singlePurchaseGallons:300,noFuelMinMiles:100};
function rules(){try{const r=window.FA9&&FA9.cur&&FA9.cur.RULES;if(r)return r;}catch(e){}return DEF;}
const MONEY=[['Retail price','diesel price before discount','from fuel card'],['Discount','savings from the card','from fuel card'],['Discounted price','what was billed','retail − discount'],['Price / gal','paid per gallon','paid ÷ gallons'],['Discount / gal','saved per gallon','discount ÷ gallons'],['Discount %','share of retail saved','discount ÷ retail × 100']];
const EFF=[['Total mileage','miles driven','from Samsara'],['MPG','miles per gallon bought','miles ÷ gallons'],['$/mi','fuel cost per mile','paid ÷ miles']];
function ruleList(){const r=rules();return ['MPG below '+N(r.mpgMin,1)+' or above '+N(r.mpgMax,1),'over $'+N(r.costPerMileMax,2)+' per mile',N(r.noFuelMinMiles)+'+ miles and no fuel','fuel bought and no miles','over '+N(r.periodGallonsPerWeek)+' gallons in a week','one purchase over '+N(r.singlePurchaseGallons)+' gallons','truck not in PCS','inactive truck with activity'];}
function body(){const row=a=>`<div class="t" data-q="${E(a.join(' ').toLowerCase())}"><b>${E(a[0])}</b><span>${E(a[1])}</span><code>${E(a[2])}</code></div>`;
 return `<div class="grp"><div class="gh g1">Money</div>${MONEY.map(row).join('')}</div><div class="grp"><div class="gh g2">Efficiency</div>${EFF.map(row).join('')}</div>`+
  `<div class="grp"><div class="gh g3">Condition</div><div class="cl" data-q="normal need to check inactive condition"><i class="ok">Normal</i><i class="chk">Need to check</i><i class="in">Inactive</i></div><ul>${ruleList().map(x=>`<li data-q="${E(x.toLowerCase())}">${E(x)}</li>`).join('')}</ul></div><div class="no" hidden>No term matches.</div>`;}
function filter(p,q){q=String(q||'').toLowerCase().trim();let any=false;
 p.querySelectorAll('.grp').forEach(g=>{let n=0;g.querySelectorAll('[data-q]').forEach(x=>{const ok=!q||x.dataset.q.includes(q);x.hidden=!ok;if(ok)n++;});const ul=g.querySelector('ul');if(ul)ul.hidden=![...ul.children].some(x=>!x.hidden);g.hidden=!n;if(n)any=true;});
 p.querySelector('.no').hidden=any;}
function doc(){return '<!doctype html><html><head><meta charset="utf-8"><title>Metric guide</title><style>@page{size:A4 portrait;margin:10mm}*{-webkit-print-color-adjust:exact;print-color-adjust:exact;box-sizing:border-box}html,body{margin:0;background:#fff;color:#1d2733;font:10.5pt Arial,Helvetica,sans-serif}h1{font-size:15pt;margin:0 0 4mm}'+
 st.textContent.replace(/var\(--[a-z]+,([^)]+)\)/g,'$1')+'.v981-g{height:auto!important;overflow:visible}.v981-g .gb{overflow:visible;padding:0}.v981-g .t b{flex-basis:40mm}</style></head><body><h1>Metric guide</h1><div class="v981-g"><div class="gb">'+body().replace(/ hidden>/g,' hidden>')+'</div></div></body></html>';}
function print(){const f=document.createElement('iframe');f.style.cssText='position:fixed;right:0;bottom:0;width:0;height:0;border:0';f.setAttribute('aria-hidden','true');document.body.appendChild(f);
 f.srcdoc=doc();f.onload=()=>{try{f.contentWindow.focus();f.contentWindow.print();}catch(e){}setTimeout(()=>f.remove(),60000);};}
function ensure(){const w=mdiWindows.get(GK);if(!w||!w.pane)return;const p=w.pane;if(p.querySelector('.v981-g')){const b=p.querySelector('.gb'),q=p.querySelector('.gt input').value;b.innerHTML=body();filter(p,q);return;}
 let cls='fa9',ds={};try{const r=FA9.cur.root;cls=r.className;ds=r.dataset;}catch(e){}
 p.style.cssText='padding:0;height:100%;overflow:hidden';
 p.innerHTML=`<div class="${E(cls)} v981-g"><div class="gt tabs"><input type="search" id="v981gs" placeholder="Search terms…" aria-label="Search terms" autocomplete="off"><span class="sp"></span><button class="ib v30-cbi" id="v981gp" title="Print"><svg class="pcs-icon"><use href="#pcs-print"/></svg></button></div><div class="gb">${body()}</div></div>`;
 const g=p.firstElementChild;for(const k in ds){if(k!=='mdiKey')try{g.dataset[k]=ds[k];}catch(e){}}
 p.querySelector('#v981gs').addEventListener('input',e=>filter(p,e.target.value));
 p.querySelector('#v981gp').addEventListener('click',print);}
headings[GK]='Metric guide';try{v8Names[GK]='Metric guide';}catch(e){}
{const o=render;render=function(){if(module===GK&&mdiWindows.get(GK)&&mdiWindows.get(GK).pane){ensure();try{status('Metric guide');}catch(e){}return;}return o.apply(this,arguments);};}
function openGuide(){const had=mdiWindows.has(GK);mdiOpen(GK);const w=mdiWindows.get(GK);if(!w)return;
 const place=(W,H)=>{try{const d=mdiDesktop();W=Math.min(W,d.clientWidth-12);H=Math.min(H,d.clientHeight-8);let cx=d.clientWidth/2,cy=d.clientHeight/2;const f=mdiWindows.get('fuelpurchases');
   if(f&&!f.minimized){const r=mdiRect(f);cx=r.left+r.width/2;cy=r.top+r.height/2;}
   mdiSetRect(w,{left:Math.max(0,Math.min(d.clientWidth-W,cx-W/2)),top:Math.max(0,Math.min(d.clientHeight-H,cy-H/2)),width:W,height:H});}catch(e){}};
 if(!had)place(640,520);
 ensure();
 /* the app may widen a new window to fit its content: keep it centred over Fuel afterwards */
 if(!had)setTimeout(()=>{try{const x=mdiWindows.get(GK);if(x&&!x.minimized&&!x.maximized){const r=mdiRect(x);place(r.width,r.height);}}catch(e){}},260);}
document.addEventListener('keydown',e=>{if(e.key!=='Escape'||e.defaultPrevented)return;try{if(mdiActive!==GK||!mdiWindows.has(GK)||mdiWindows.get(GK).minimized)return;
  if(document.querySelector('.v11-shade:not([hidden]),dialog[open]'))return;const s=document.getElementById('v981gs');
  e.preventDefault();e.stopPropagation();if(s&&s.value){s.value='';s.dispatchEvent(new Event('input'));return;}mdiTryClose(GK);}catch(_){}},true);

/* ---- every fixed pop-up can be moved by its title bar ---- */
const HANDLES='.v11-confirm-title,.v13-notice-heading,.v980-dlg header,.fa9 dialog>:first-child';
/* dimmed full-screen layers whose box is fixed in the middle; the top strip of the box is its title bar */
const LAYERS='.v11-shade,.v13-notice-shade,.li-ask3,.aaa-ov,.tf-ov,.v94-shade,#fmAddShade,.v80-modal,.v97-ov,.dd-ov,.wod-ov,.wn-ov,.dept-editor-overlay,#v56Dlg,#v94ConnOverlay';
const OWN='.mdi-title,.bnd-hd,.bnd-wh,.v86-wt,.v85-hd,.aiw-h,.li-dh,.dd-h,.chead';   /* these already move by their own code */
function boxOf(h){return h.closest('.v11-confirm')||h.closest('.v13-notice-box')||h.closest('.v980-dlg .box')||h.closest('dialog');}
function pick(t,e){if(t.closest(OWN))return null;const h=t.closest(HANDLES);if(h)return boxOf(h);
 const o=t.closest(LAYERS);if(!o||t===o)return null;let b=t;while(b.parentElement&&b.parentElement!==o)b=b.parentElement;if(b.parentElement!==o)return null;
 const r=b.getBoundingClientRect();if(r.width>innerWidth*.92&&r.height>innerHeight*.92)return null;return e.clientY-r.top<=38?b:null;}
let drag=null;
document.addEventListener('pointerdown',e=>{if(e.button!==0)return;const t=e.target;if(!t.closest||t.closest('button,input,select,textarea,a,label'))return;
 const b=pick(t,e);if(!b)return;
 const cur=(b.style.translate||'0px 0px').split(' ').map(parseFloat),r=b.getBoundingClientRect();
 drag={b,x:e.clientX,y:e.clientY,ox:cur[0]||0,oy:cur[1]||0,r,id:e.pointerId};e.preventDefault();},true);
document.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;let dx=e.clientX-drag.x,dy=e.clientY-drag.y;const r=drag.r,W=innerWidth,H=innerHeight;
 dx=Math.max(60-r.right,Math.min(W-60-r.left,dx));dy=Math.max(-r.top,Math.min(H-30-r.top,dy));
 drag.b.style.translate=(drag.ox+dx)+'px '+(drag.oy+dy)+'px';drag.b.dataset.v981m='1';if(Math.abs(dx)+Math.abs(dy)>3)drag.moved=true;},true);
const end=()=>{if(drag&&drag.moved){/* the click that ends a move must not count as a click outside the box */const stop=e=>{e.stopPropagation();e.preventDefault();};document.addEventListener('click',stop,true);setTimeout(()=>document.removeEventListener('click',stop,true),0);}drag=null;};document.addEventListener('pointerup',end,true);document.addEventListener('pointercancel',end,true);
/* a pop-up that was moved opens centred again next time */
document.addEventListener('click',e=>{if(!e.target.closest||!e.target.closest('button'))return;setTimeout(()=>{document.querySelectorAll('[data-v981m]').forEach(b=>{const gone=!b.isConnected||b.getClientRects().length===0||(b.tagName==='DIALOG'&&!b.open);if(gone){b.style.translate='';delete b.dataset.v981m;}});},0);},true);
window.FA981={openGuide,guideDoc:doc,rules,key:GK};
})();
"""

ANCHOR = "/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v977mCss';"

def patch(s):
    for need in ("v981-fin", "X981()", "finTog", "window.FA980="):
        assert need in s, need
    assert 'id="fa9-guideDialog"' not in s
    s = rep(s, ANCHOR, JS.strip("\n") + "\n" + ANCHOR)
    return s
