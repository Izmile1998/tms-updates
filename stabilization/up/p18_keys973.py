"""1.0.973 - Keyboard, on top of 1.0.972.

(1) Esc, one step per press, in the window in front:
    1. a menu, drop-down list, date picker, pop-up or the right-click quick menu is open -> it closes (pop-ups with
       their own Esc as before; the column-chooser / options drop-downs, which had none, now close too);
    2. else rows are selected in that window -> they are deselected ("N selected" goes away);
    3. else -> what Esc did before (closes the window, after the usual question about unsaved changes).
    Typing in the Search box does not change this: the first Esc deselects rows; the typed text stays.
(2) F5 in a window that has a Refresh button does exactly what that button does (the button is clicked, so it runs
    the same code), only for the window in front; the page is not reloaded. Windows without a Refresh button, no
    window in front, Ctrl+F5, Shift+F5 and Ctrl+R: as before (full reload, with the usual protection for unsent
    changes).
"""
JS = r"""
/* V973K: Esc deselects rows, F5 = the front window's Refresh button */
(function(){
 if(window.__v973k)return;window.__v973k=1;
 const SELC=['v114-ms','selected','ref-sel','sel','v80-sel','selected-row','v92-rsel','v33e-on','li-sel'];
 const SELQ=SELC.map(c=>'tbody tr.'+c+',.v94-ln.'+c).join(',');
 function front(){try{if(typeof mdiActive==='undefined'||!mdiActive)return null;const w=mdiWindows.get(mdiActive);return (w&&!w.minimized&&w.el&&w.el.isConnected&&w.el.offsetParent!==null)?w:null;}catch(e){return null;}}
 const vis=e=>!!(e&&!e.hidden&&e.offsetParent!==null&&getComputedStyle(e).visibility!=='hidden');
 /* anything open that Esc should close first (it is closed by its own handler, as before) */
 function popupOpen(){
  try{if(window.v125OverlayOpen&&window.v125OverlayOpen())return true;}catch(e){}
  const Q='.mdi-confirm-shade,#v11ConfirmShade,#v13Notice,#v65Pop,#v122Menu,#loginOverlay,#v94ConnOverlay,#v53Prev,.dd-ov,.fm-menu,.v80-pop,.v80pp,[role=menu],[role=listbox],.v45-pop,.v973-cm';
  for(const e of document.querySelectorAll(Q))if(vis(e))return true;
  return false;
 }
 /* small drop-down menus that had no Esc of their own (column choosers, export / options menus): Esc closes them */
 const MENUS='.li-eyem,.aaa-eyem,.fm-menu,.irp-menu,.tl-em';
 function openMenus(){return [...document.querySelectorAll(MENUS)].filter(vis);}
 function selectedRows(w){return [...w.el.querySelectorAll(SELQ)].filter(r=>r.offsetParent!==null);}
 /* deselect everything in one list window: the row marks and the window's own selection state */
 function deselect(w){
  const key=w.key;
  try{v16ClearSelection(key);}catch(e){}
  try{if(key==='citations'&&window.V80)V80.sel='';if(key==='inspections'&&window.V82)V82.sel='';if(key==='hr'&&window.V87)V87.sel='';}catch(e){}
  try{if(key==='fuelpurchases'&&typeof v8FuelSel!=='undefined')v8FuelSel[v8FuelMode]='';}catch(e){}
  try{if(key==='maintreports'){const s=v31State('maintreports');s.xsel=[];s.xlast=null;try{v33eUi(0);}catch(_){}}}catch(e){}
  try{if((key==='leaseinv'||key==='leasedisp')&&window.LI&&LI.sel){LI.use&&LI.use(key);for(const k in LI.sel)LI.sel[k]=[];LI.syncSel&&LI.syncSel();LI.selUi&&LI.selUi();}}catch(e){}
  try{if(typeof S92!=='undefined'&&S92&&('sel' in S92))S92.sel='';}catch(e){}
  try{window.v85Unsel&&window.v85Unsel();}catch(e){}
  try{window.__v114ClearWin&&window.__v114ClearWin(w.el);}catch(e){}
  w.el.querySelectorAll(SELQ).forEach(r=>{r.classList.remove(...SELC);r.removeAttribute('aria-selected');});
  w.el.querySelectorAll('.v114-sc,.v114-tt').forEach(x=>x.remove());
  try{if(key==='maintreports')[['v33eTb','Copy table'],['v33ePs','Copy picture']].forEach(([i,t])=>{const b=document.getElementById(i);if(!b)return;b.title=t;const bd=b.querySelector('.bd');if(bd)bd.hidden=true;});}catch(e){}
 }
 window.__v973Deselect=w=>{w=w||front();if(!w)return false;if(!selectedRows(w).length)return false;deselect(w);return true;};
 window.addEventListener('keydown',function(e){
  if(e.key!=='Escape'||e.repeat||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey)return;
  if(typeof signedIn!=='undefined'&&!signedIn)return;
  if(document.querySelector('.v973-cm:not([hidden])'))return;     /* the quick menu closes itself */
  const om=openMenus();if(om.length){e.preventDefault();e.stopImmediatePropagation();om.forEach(m=>{m.hidden=true;});return;}  /* step 1 */
  if(popupOpen())return;                                          /* step 1: the open pop-up closes with its own Esc, as before */
  const w=front();if(!w)return;
  const a=document.activeElement;if(a&&a!==document.body&&!w.el.contains(a))return;
  if(!selectedRows(w).length)return;                              /* step 3: as before */
  e.preventDefault();e.stopImmediatePropagation();deselect(w);    /* step 2 */
 },true);
 /* F5 */
 function refreshBtn(w){
  const ok=b=>b&&vis(b)&&!b.disabled&&!b.closest('.v80-tb,.v9-detail-bar,form');
  const bs=[...w.el.querySelectorAll('button')];
  return bs.find(b=>ok(b)&&(b.getAttribute('title')||'').trim().toLowerCase()==='refresh')||
         bs.find(b=>ok(b)&&(b.textContent||'').trim().toLowerCase()==='refresh')||
         bs.find(b=>ok(b)&&/^refresh\b/i.test((b.getAttribute('title')||b.textContent||'').trim()))||
         bs.find(b=>ok(b)&&[...b.querySelectorAll('use')].some(u=>(u.getAttribute('href')||u.getAttribute('xlink:href'))==='#pcs-refresh'))||null;
 }
 window.__v973RefreshBtn=w=>refreshBtn(w||front());
 window.addEventListener('keydown',function(e){
  if(e.key!=='F5'||e.ctrlKey||e.shiftKey||e.altKey||e.metaKey)return;
  if(typeof signedIn!=='undefined'&&!signedIn)return;
  const w=front();if(!w)return;
  const b=refreshBtn(w);if(!b)return;                             /* no Refresh button: F5 as before */
  e.preventDefault();e.stopPropagation();
  if(e.repeat)return;
  b.click();
 },true);
})();
"""

def patch(s):
    """inside the app's main script (its names are not visible to a separate script block)"""
    import json
    i = s.index('/* ---------- V927 / V937: Estimates window')   # inside the main script; the test hook stays after the last block
    assert s.count('V973K:') == 0
    return s[:i] + JS + '\n' + s[i:]
