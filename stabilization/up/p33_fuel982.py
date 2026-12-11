"""1.0.982 - Fuel: "Needs review" and the truck detail are normal app windows; small helpers for the Fuel module.

window.FA982:
* win(key,title,opts) / setTitle / close / isOpen - a standard window (title bar, minimize, maximize, red X, taskbar
  tab, resize, Esc) whose content the Fuel module draws. It never dims the Fuel window. Closing Fuel closes them.
* addTrucks(list) - add several trucks to the Truck list in one step (only numbers that are not there yet).
* hasTruck(unit) - true when the number is already in the Truck list.
* setTruckDriver(unit,name) - write the driver on a truck that has none.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

JS = r"""
/* V982 Fuel: sub-windows drawn by the Fuel module */
(function(){
const REG={};const FK='fuelpurchases';
const st=document.createElement('style');st.id='v982Css';st.textContent=`
.v982-w{position:relative!important;inset:auto!important;display:flex!important;flex-direction:column;height:100%!important;width:100%!important;min-height:0;overflow:hidden;background:var(--surface,#fff);color:var(--ink,#1d2733);font-size:12.5px;border:0!important;outline:0!important;box-shadow:none!important}
.mdi-child[data-fa982] .dept-panel{zoom:1!important;padding:0!important;height:100%;overflow:hidden}
.mdi-child[data-fa982]{outline:0!important}
.mdi-child[data-fa982] .mdi-title-text .v982-badge{display:inline-block;margin-left:8px;min-width:18px;padding:0 6px;border-radius:9px;background:#fff;color:#2c5d9b;font-size:11px;font-weight:700;line-height:17px;text-align:center}
`;document.head.appendChild(st);
function titleEl(w){return w&&w.el&&w.el.querySelector('.mdi-title-text span:not(.mdi-title-symbol):not(.v982-badge)');}
function paint(key){const r=REG[key],w=mdiWindows.get(key);if(!r||!w||!w.pane)return;const p=w.pane;w.el.dataset.fa982='1';
 let g=p.querySelector(':scope>.v982-w');
 if(!g){let cls='fa9',ds={},sty='';try{const R=FA9.cur.root;cls=R.className;ds=R.dataset;sty=R.getAttribute('style')||'';}catch(e){}
  p.innerHTML='<div class="'+cls+' v982-w"></div>';g=p.firstElementChild;if(sty)g.setAttribute('style',sty);for(const k in ds){if(k!=='mdiKey')try{g.dataset[k]=ds[k];}catch(e){}}}
 try{r.draw(g);}catch(e){console.error(e);}
 const t=titleEl(w);if(t){t.textContent=r.title;const old=w.el.querySelector('.v982-badge');if(old)old.remove();if(r.badge!=null&&r.badge!=='')t.insertAdjacentHTML('afterend','<span class="v982-badge">'+esc(String(r.badge))+'</span>');}}
{const o=render;render=function(){if(REG[module]&&mdiWindows.get(module)&&mdiWindows.get(module).pane){paint(module);try{status(REG[module].title);}catch(e){}return;}return o.apply(this,arguments);};}
function place(key,W,H){try{const w=mdiWindows.get(key),d=mdiDesktop();W=Math.min(W,d.clientWidth-12);H=Math.min(H,d.clientHeight-8);let cx=d.clientWidth/2,cy=d.clientHeight/2;const f=mdiWindows.get(FK);
 if(f&&!f.minimized){const r=mdiRect(f);cx=r.left+r.width/2;cy=r.top+r.height/2;}
 mdiSetRect(w,{left:Math.max(0,Math.min(d.clientWidth-W,cx-W/2)),top:Math.max(0,Math.min(d.clientHeight-H,cy-H/2)),width:W,height:H});}catch(e){}}
function win(key,title,opts){opts=opts||{};const had=mdiWindows.has(key);REG[key]=Object.assign(REG[key]||{},opts,{title});headings[key]=title;try{v8Names[key]=title;}catch(e){}
 mdiOpen(key);const w=mdiWindows.get(key);if(!w)return null;
 if(!had){place(key,opts.w||620,opts.h||480);setTimeout(()=>{try{const x=mdiWindows.get(key);if(x&&!x.minimized&&!x.el.classList.contains('maximized')){const r=mdiRect(x);place(key,Math.max(r.width,opts.w||0),Math.max(r.height,opts.h||0));}}catch(e){}},260);}
 paint(key);try{mdiUpdateTabs();}catch(e){}return w.pane.querySelector('.v982-w');}
function redraw(key){if(mdiWindows.has(key))paint(key);}
function setTitle(key,title,badge){const r=REG[key];if(!r)return;r.title=title;r.badge=badge;headings[key]=title;try{v8Names[key]=title;}catch(e){}if(mdiWindows.has(key)){paint(key);try{mdiUpdateTabs();}catch(e){}}}
function close(key,force){if(mdiWindows.has(key)){if(force&&REG[key])REG[key].force=true;mdiTryClose(key,true);}}
{const o=mdiTryClose;mdiTryClose=function(key){const r=REG[key];
  if(r&&mdiWindows.has(key)&&!r.force&&typeof r.canClose==='function'){let ok=true;try{ok=r.canClose()!==false;}catch(e){}if(!ok)return false;}
  if(r)r.force=false;
  const had=mdiWindows.has(key),res=o.apply(this,arguments);
  try{if(r&&had&&!mdiWindows.has(key)&&typeof r.onClose==='function')r.onClose();}catch(e){}
  try{if(key===FK&&!mdiWindows.has(FK))Object.keys(REG).forEach(k=>{if(mdiWindows.has(k)){REG[k].force=true;o.call(this,k,true);try{REG[k].onClose&&REG[k].onClose();}catch(e){}}});}catch(e){}
  return res;};}
document.addEventListener('keydown',e=>{if(e.key!=='Escape'||e.defaultPrevented)return;try{const key=mdiActive,r=REG[key];if(!r||!mdiWindows.has(key)||mdiWindows.get(key).minimized)return;
  if(document.querySelector('.v11-shade:not([hidden]),.v13-notice-shade:not([hidden]),dialog[open]'))return;
  e.preventDefault();e.stopPropagation();if(typeof r.esc==='function'&&r.esc()===true)return;mdiTryClose(key);}catch(_){}},true);
function hasTruck(u){try{return !!v969Find(String(u));}catch(e){return false;}}
function addTrucks(list){const L=v5Collection('trucks'),added=[];
 (list||[]).forEach(o=>{const id=String(o.unit||'').trim();if(!id||hasTruck(id))return;
  L.push({truck:v965Canon(id),type:'',year:'',make:'',model:'',license:'',state:'',vin:'',inSvc:'',off:o.off||'Company',status:'Active',odom:'0',down:'',notes:'',scheduled:[],completed:[],lastSvc:'',nextSvc:''});added.push(id);});
 if(!added.length)return [];
 if(!save()){added.forEach(()=>L.pop());return null;}
 try{cloudFlushNow();}catch(e){}['trucks','listtrucks'].forEach(k=>{try{v5Rerender(k);}catch(e){}});
 try{v80CopyToast('✓ '+added.length+' truck'+(added.length===1?'':'s')+' added to the Truck list');}catch(e){}
 return added;}
function setTruckDriver(unit,name){try{const t=v969Find(String(unit));if(!t)return false;const old=t.driver;t.driver=String(name||'').toUpperCase();
  if(!save()){t.driver=old;return false;}try{cloudFlushNow();}catch(e){}['trucks','listtrucks'].forEach(k=>{try{v5Rerender(k);}catch(e){}});return true;}catch(e){return false;}}
/* 1.0.988: delete a truck from the Truck list out of Fuel - same rule as the Trucks window (never when it is on a load or a work order); mileage history is not touched */
function truckLinks(u){try{const t=v969Find(String(u));if(!t)return null;const id=t.truck;return {loads:(db.loads||[]).filter(l=>l.truck===id).length,wos:(db.workorders||[]).filter(w=>w.unit===id).length};}catch(e){return null;}}
function trkRedraw(){['trucks','listtrucks'].forEach(k=>{try{v5Rerender(k);}catch(e){}});}
function deleteTruck(u){try{const t=v969Find(String(u)),L=v5Collection('trucks'),i=t?L.indexOf(t):-1;if(i<0)return {err:'gone'};
  const k=truckLinks(u);if(!k)return {err:'gone'};if(k.loads||k.wos)return {err:'linked',loads:k.loads,wos:k.wos};
  L.splice(i,1);if(!save()){L.splice(i,0,t);return {err:'save'};}
  try{if(typeof v5Choice==='object'&&v5Choice&&v5Choice.trucks===t.truck)v5Choice.trucks='';}catch(e){}
  try{cloudFlushNow();}catch(e){}trkRedraw();return {ok:true,rec:JSON.parse(JSON.stringify(t)),at:i};}catch(e){return {err:'save'};}}
function restoreTruck(rec,at){try{if(!rec||!rec.truck||hasTruck(rec.truck))return false;const L=v5Collection('trucks'),c=JSON.parse(JSON.stringify(rec));
  L.splice(Math.max(0,Math.min(at==null?L.length:at,L.length)),0,c);if(!save()){L.splice(L.indexOf(c),1);return false;}
  try{cloudFlushNow();}catch(e){}trkRedraw();return true;}catch(e){return false;}}
window.FA982={win,redraw,setTitle,close,isOpen:k=>mdiWindows.has(k),focus:k=>{try{mdiFocus(k);}catch(e){}},hasTruck,addTrucks,setTruckDriver,truckLinks,deleteTruck,restoreTruck};
})();
"""

ANCHOR = "/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v977mCss';"

def patch(s):
    for need in ("v982-cd", "reviewItems", "window.FA981="):
        assert need in s, need
    s = rep(s, ANCHOR, JS.strip("\n") + "\n" + ANCHOR)
    return s
