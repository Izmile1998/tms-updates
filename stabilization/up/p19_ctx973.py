"""1.0.973 - Right-click quick actions on list rows, on top of p18.

Right-clicking a row of a list window opens a small menu: "Open", then the buttons of that record's own edit window,
with the same icons and in the same order (Delete last, after a separator, in red).
How the actions run the exact same code: the record's edit window is opened out of sight (exactly as a double-click
opens it, so all its own checks apply), and choosing an item clicks that window's real button. Confirmations,
saving and syncing are therefore the toolbar's own. The out-of-sight window is closed again afterwards; it never
shows in the taskbar. Buttons the edit window does not show (role / master-only) or shows disabled are left out;
Save / Cancel / Close are left out (they need edits in the window). If the edit window shows that someone else has
the record open, the change actions are shown disabled with that note; Open, Files & Media and Print still work.
"Scan" (AI upload) needs the filled-in form to be checked, so it opens the edit window and starts the scan there.
Several rows selected (drag-select) and "Mark as completed" / "Reopen": "Mark 3 as completed" asks once, then runs
the toolbar's own action for each record.
Windows: Citations, DOT inspections, Drivers, Trucks / Trailers (Fleet and Lists), the Lists windows (customers,
vendors, carriers, locations, parts), Invoice disputes and Lease invoice lines.
Not: Work orders (changed only by opening them; right-click does nothing new there), view-only windows (the
records cannot be opened there), windows whose records have no edit window with actions.
Keyboard: the context-menu key or Shift+F10 opens it for the selected row; arrows + Enter; Esc closes.
Right-click in text boxes and anywhere outside list rows keeps the normal browser menu.
"""
CSS = r"""
.v973-cm{position:fixed;z-index:2147483000;min-width:190px;max-width:300px;padding:4px;background:#fff;border:1px solid #c3ccd8;border-radius:7px;box-shadow:0 8px 24px rgba(20,35,60,.22);font:12.5px Tahoma,Arial,sans-serif;color:#1f2933;user-select:none;outline:none}
.v973-cm[hidden]{display:none}
.v973-cm .v973-it{display:flex;align-items:center;gap:9px;width:100%;box-sizing:border-box;padding:6px 10px 6px 8px;border:0;border-radius:5px;background:transparent;color:inherit;font:inherit;text-align:left;cursor:pointer;white-space:nowrap}
.v973-cm .v973-it .v973-ic{flex:0 0 18px;width:18px;height:18px;display:inline-flex;align-items:center;justify-content:center;color:#2f6db5}
.v973-cm .v973-it .v973-ic svg,.v973-cm .v973-it .v973-ic .pcs-icon{width:18px!important;height:18px!important}
.v973-cm .v973-it .v973-lb{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
.v973-cm .v973-it:hover:not([aria-disabled=true]),.v973-cm .v973-it.on:not([aria-disabled=true]){background:#e6eef8}
.v973-cm .v973-it[aria-disabled=true]{color:#6b7480;cursor:not-allowed}
.v973-cm .v973-it[aria-disabled=true] .v973-ic{opacity:.55}
.v973-cm .v973-it.v973-del{color:#b3141b}
.v973-cm .v973-it.v973-del .v973-ic{color:#b3141b}
.v973-cm .v973-sep{height:1px;margin:4px 6px;background:#dde3ea}
.v973-cm .v973-lock{margin:2px 4px 4px;padding:5px 8px;border-radius:5px;background:#fff4e0;color:#7a4a00;font-size:11.5px;white-space:normal;line-height:1.35}
.v973-cm .v973-wait{padding:6px 10px;color:#4b5563}
tr.v973-cmrow>td,.v973-cmrow{box-shadow:inset 0 0 0 9999px rgba(47,109,181,.14)}
.mdi-child.v973-ghost{position:fixed!important;left:-30000px!important;top:0!important;opacity:0!important;pointer-events:none!important;visibility:visible!important}
body.v14-dark .v973-cm{background:#1b2638;border-color:#3b4d68;color:#e6edf6;box-shadow:0 8px 24px rgba(0,0,0,.5)}
body.v14-dark .v973-cm .v973-it .v973-ic{color:#9cc4f5}
body.v14-dark .v973-cm .v973-it:hover:not([aria-disabled=true]),body.v14-dark .v973-cm .v973-it.on:not([aria-disabled=true]){background:#26364f}
body.v14-dark .v973-cm .v973-it[aria-disabled=true]{color:#97a3b4}
body.v14-dark .v973-cm .v973-it.v973-del,body.v14-dark .v973-cm .v973-it.v973-del .v973-ic{color:#ff8a80}
body.v14-dark .v973-cm .v973-sep{background:#33445e}
body.v14-dark .v973-cm .v973-lock{background:#3a2c12;color:#ffd48a}
body.v14-dark .v973-cm .v973-wait{color:#c3cede}
body.v14-dark tr.v973-cmrow>td,body.v14-dark .v973-cmrow{box-shadow:inset 0 0 0 9999px rgba(156,196,245,.16)}
html.v967mc .v973-cm{font-size:12px;border-radius:6px}
html.v967mc .v973-cm .v973-it{padding:5px 9px 5px 7px}
"""

JS = r"""
/* V973C: right-click quick actions on list rows */
(function(){
 if(window.__v973c)return;window.__v973c=1;
 const st=document.createElement('style');st.id='v973cCss';st.textContent=__CSS973C__;document.head.appendChild(st);
 const LISTS={
  citations:'#v80Body tr[data-id],#v80Body .v94-ln[data-id]',
  inspections:'#v82Body tr[data-id]',
  hr:'#v87Body tr[data-id]',
  trucks:'tbody tr[onclick^="TMSV5.select("]',trailers:'tbody tr[onclick^="TMSV5.select("]',
  listtrucks:'tbody tr[onclick^="TMSV5.select("]',listtrailers:'tbody tr[onclick^="TMSV5.select("]',
  customerslist:'tbody tr[onclick^="TMSV5.pickAux("]',vendorslist:'tbody tr[onclick^="TMSV5.pickAux("]',
  carrierslist:'tbody tr[onclick^="TMSV5.pickAux("]',locationslist:'tbody tr[onclick^="TMSV5.pickAux("]',
  partinventory:'tbody tr[onclick^="TMSV5.pickAux("]',
  leasedisp:'.li-sc tbody tr[data-k][ondblclick^="LI.dlgD("]',
  leaseinv:'.li-sc tbody tr[data-k][ondblclick]'
 };
 const BARS='.v80-tb,.v80-tbr,.v16-unit-actions,.v5-eqbuttons,.ldw-bar';
 const SKIP=/^(save|cancel|close)\b/i;
 const SELC=['v114-ms','selected','ref-sel','sel','v80-sel','selected-row','v92-rsel','li-sel'];
 const isSel=r=>SELC.some(c=>r.classList.contains(c));
 const vis=e=>!!(e&&!e.hidden&&e.offsetParent!==null);
 let M=null,ctx=null,ghosts=new Set();
 const listWin=el=>{const w=el&&el.closest&&el.closest('.mdi-child');if(!w)return null;const k=w.dataset.mdiKey;return LISTS[k]?{key:k,el:w}:null;};
 function rowOf(t){const lw=listWin(t);if(!lw)return null;const r=t.closest(LISTS[lw.key]);if(!r||!lw.el.contains(r))return null;return {lw,row:r};}
 /* hide the out-of-sight windows from the taskbar */
 function hideTabs(){try{const ks=[...mdiWindows.keys()],tabs=[...document.querySelectorAll('#mdiTabs .mdi-task')];if(ks.length!==tabs.length)return;ks.forEach((k,i)=>{const h=ghosts.has(k);if((tabs[i].style.display==='none')!==h)tabs[i].style.display=h?'none':'';});}catch(e){}}
 function watchTabs(){const bar=document.getElementById('mdiTabs');if(!bar)return setTimeout(watchTabs,500);new MutationObserver(hideTabs).observe(bar,{childList:true});}
 watchTabs();
 function keyOf(r){return r.dataset.id||r.dataset.k||r.getAttribute('onclick')||'';}
 /* open the record's edit window out of sight, the same way a double-click opens it */
 async function ghostOpen(lw,row){
  const before=new Set(mdiWindows.keys()),act=mdiActive;
  if(lw.key.endsWith('list')||lw.key==='partinventory'){if(mdiWindows.has('editor'))return {busy:true};}
  const oc=row.getAttribute('onclick')||'';
  if(/^TMSV5\.(select|pickAux)\(/.test(oc)&&!isSel(row))row.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,detail:1}));
  const cell=[...(row.cells||[row])].find(c=>!c.querySelector('button,input,select,a'))||row;
  document.body.classList.add('v973-ghosting');
  try{cell.dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true,detail:2}));}catch(e){}
  await new Promise(r=>setTimeout(r,0));
  const nk=[...mdiWindows.keys()].filter(k=>!before.has(k));
  let w=null,ghost=false;
  if(nk.length){w=mdiWindows.get(nk[nk.length-1]);ghost=true;ghosts.add(w.key);w.el.classList.add('v973-ghost');hideTabs();}
  else if(mdiActive&&mdiActive!==lw.key&&mdiActive!==act){w=mdiWindows.get(mdiActive);}   /* it was open already */
  document.body.classList.remove('v973-ghosting');
  if(w&&ghost&&act&&mdiWindows.has(act)){try{mdiFocus(act);}catch(e){}}
  if(!w)return null;
  await new Promise(r=>setTimeout(r,160));  /* injected buttons (scan, MVR) are added right after the window is drawn */
  return {w,ghost};
 }
 function ghostClose(g){if(!g||!g.ghost||!g.w)return;const k=g.w.key,el=g.w.el;if(mdiWindows.has(k)&&mdiWindows.get(k)===g.w){try{mdiTryClose(k,true);}catch(e){}}ghosts.delete(k);hideTabs();
  /* a closing animation never ends on an invisible window: take the element away once the window is closed */
  setTimeout(()=>{if(el&&el.isConnected&&!(mdiWindows.get(k)&&mdiWindows.get(k).el===el))el.remove();},450);}
 function unghost(g){if(!g||!g.w)return;g.w.el.classList.remove('v973-ghost');ghosts.delete(g.w.key);g.ghost=false;try{mdiUpdateTabs();}catch(e){}hideTabs();try{mdiFocus(g.w.key);}catch(e){}}
 const short=(b)=>{const oc=b.getAttribute('onclick')||'',t=(b.getAttribute('title')||b.getAttribute('aria-label')||b.textContent||'').trim();
  if(b.classList.contains('v95-scan')||/photo \/ PDF/i.test(t))return 'Scan with AI';
  if(/\.folder\(|unitFiles\(/.test(oc))return 'Files & Media';
  if(/copyForm\(/.test(oc))return 'Copy message';
  if(/printForm\(/.test(oc))return 'Print';
  if(/TMSUNIT\.toggle\(/.test(oc))return /^activate/i.test(t)?'Activate':'Inactivate';
  return t.replace(/\s*\(.*$/,'').replace(/\s+this (citation|inspection|record)$/i,'').trim()||t;};
 const isDel=b=>/\b(del|dwDel|delete)\b|\.del\(|Del\(/.test(b.getAttribute('onclick')||'')||/^(delete|remove)\b/i.test((b.getAttribute('title')||b.textContent||'').trim());
 const isView=b=>/\.folder\(|unitFiles\(|printForm\(|copyForm\(|TMSBinder\.open\(|dwMail\(/.test(b.getAttribute('onclick')||'')||/print|MVR/i.test(b.getAttribute('title')||b.textContent||'');
 const isMulti=b=>/^V80\.toggle\(/.test(b.getAttribute('onclick')||'');
 function lockNote(w){const n=w.el.querySelector('.v968-lock-note,.v973-locknote,[data-lock-note]');return n&&vis(n)?n.textContent.trim():'';}
 function itemsOf(g){
  const out=[],seen=new Set();if(!g||!g.w)return out;
  g.w.el.querySelectorAll(BARS).forEach(bar=>bar.querySelectorAll('button').forEach(b=>{if(seen.has(b))return;seen.add(b);
   const t=(b.getAttribute('title')||b.textContent||'').trim();if(!t||SKIP.test(t))return;
   if(b.hidden||b.disabled||getComputedStyle(b).display==='none'||b.closest('[hidden]'))return;
   out.push({b,label:short(b),del:isDel(b),view:isView(b),multi:isMulti(b),icon:(b.querySelector('svg,.pcs-icon')||{}).outerHTML||''});}));
  const dels=out.filter(i=>i.del);return out.filter(i=>!i.del).concat(dels);
 }
 function close(){if(!M||M.hidden)return;M.hidden=true;M.innerHTML='';document.querySelectorAll('.v973-cmrow').forEach(r=>r.classList.remove('v973-cmrow'));const c=ctx;ctx=null;if(c&&c.g&&!c.keep)ghostClose(c.g);}
 window.__v973CmClose=close;
 function place(x,y){const r=M.getBoundingClientRect(),vw=innerWidth,vh=innerHeight;M.style.left=Math.max(4,Math.min(x,vw-r.width-4))+'px';M.style.top=Math.max(4,Math.min(y,vh-r.height-4))+'px';}
 function waitIdle(){return new Promise(res=>{let n=0;const tick=()=>{const busy=[...document.querySelectorAll('#v11ConfirmShade,.mdi-confirm-shade,#v13Notice,.dd-ov,#v65Pop')].some(vis);if(!busy||n++>3000)return res();setTimeout(tick,200);};setTimeout(tick,250);});}
 async function run(c,it,multiIds){
  const g=c.g;c.keep=true;close();
  if(it.open){ if(g&&g.ghost)unghost(g); else if(g&&g.w)try{mdiFocus(g.w.key);}catch(e){} return; }
  if(it.scan){ unghost(g); it.b.click(); return; }
  if(multiIds&&multiIds.length>1){
   const n=multiIds.length,lbl=it.mlabel,op=/^Mark as/i.test(lbl);
   v11Ask(it.label,op?'Do you want to mark these '+n+' citations as completed? They will move to Closed.':'Do you want to reopen these '+n+' citations?',async()=>{
    ghostClose(g);const ask=window.v11Ask;
    for(const id of multiIds){const r=c.lw.el.querySelector(LISTS[c.lw.key].split(',').map(s=>s.trim()+'[data-id="'+CSS.escape(id)+'"]').join(','));if(!r)continue;
     const g2=await ghostOpen(c.lw,r);if(!g2||!g2.w)continue;const b2=itemsOf(g2).find(i=>i.multi&&i.label===lbl);
     if(b2){window.v11Ask=function(t,m,yes){try{yes&&yes();}catch(e){}};try{v11Ask=window.v11Ask;}catch(e){}try{b2.b.click();}finally{window.v11Ask=ask;try{v11Ask=ask;}catch(e){}}}
     ghostClose(g2);}
   });return;}
  it.b.click();
  await new Promise(r=>setTimeout(r,120));
  /* a pop-up drawn inside the edit window itself would be out of sight: show the window */
  if(g&&g.ghost&&mdiWindows.has(g.w.key)&&[...g.w.el.querySelectorAll('[role=dialog],.dd-ov,.v41-dlg,.mdi-confirm-shade')].some(e=>e.offsetParent!==null||e.getClientRects().length)){unghost(g);return;}
  await waitIdle();ghostClose(g);
 }
 function build(c,items,x,y){
  M.innerHTML='';const lock=c.g&&c.g.w?lockNote(c.g.w):'';
  const add=(it)=>{const b=document.createElement('div');b.className='v973-it'+(it.del?' v973-del':'');b.setAttribute('role','menuitem');b.tabIndex=-1;
   b.innerHTML='<span class="v973-ic">'+(it.icon||'')+'</span><span class="v973-lb"></span>';b.querySelector('.v973-lb').textContent=it.label;
   const dis=it.dis;if(dis){b.setAttribute('aria-disabled','true');b.title=lock;}
   b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();if(dis)return;run(c,it,it.ids);});M.appendChild(b);};
  if(lock){const d=document.createElement('div');d.className='v973-lock';d.textContent=lock;M.appendChild(d);}
  add({open:true,label:'Open',icon:'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-8 8"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'});
  let sep=false;
  items.forEach(it=>{if(it.del&&!sep){const s=document.createElement('div');s.className='v973-sep';s.setAttribute('role','separator');M.appendChild(s);sep=true;}
   if(it.b&&(it.b.classList.contains('v95-scan')||it.label==='Scan with AI'))it.scan=true;
   it.dis=!!lock&&!it.view&&!it.scan;add(it);});
  M.hidden=false;M.style.left='0px';M.style.top='0px';place(x,y);
  const f=M.querySelector('.v973-it:not([aria-disabled=true])');if(f){f.classList.add('on');f.focus({preventScroll:true});}
 }
 async function openFor(row,lw,x,y){
  close();if(lw.el.classList.contains('v110-ro'))return false;
  if(!M){M=document.createElement('div');M.className='v973-cm';M.setAttribute('role','menu');M.tabIndex=-1;M.hidden=true;document.body.appendChild(M);
   M.addEventListener('keydown',menuKey);M.addEventListener('contextmenu',e=>e.preventDefault());}
  row.classList.add('v973-cmrow');
  M.innerHTML='<div class="v973-wait">…</div>';M.hidden=false;place(x,y);
  const c={lw,row};ctx=c;
  const g=await ghostOpen(lw,row);if(ctx!==c){if(g)ghostClose(g);return true;}
  c.g=g;
  if(!g||g.busy||!g.w){M.innerHTML='';if(g&&g.busy){add0(c,x,y);return true;}close();return true;}
  let items=itemsOf(g);
  /* several rows selected: offer the action for all of them where the toolbar action allows it */
  const sel=[...lw.el.querySelectorAll(LISTS[lw.key])].filter(r=>r.classList.contains('v114-ms'));
  if(sel.length>1&&sel.includes(row)){const ids=sel.map(r=>r.dataset.id).filter(Boolean);
   items=items.map(it=>{if(!it.multi)return it;const op=/^Mark as completed/i.test(it.label);
    const same=ids.every(id=>{const x=typeof v80Get==='function'?v80Get(id):null;return x&&(typeof v80Open==='function'?(!!v80Open(x))===op:true);});
    return same?Object.assign({},it,{label:it.label.replace(/^Mark as/,'Mark '+ids.length+' as').replace(/^Reopen$/,'Reopen '+ids.length),ids,mlabel:it.label}):it;});}
  build(c,items,x,y);
  return true;
 }
 function add0(c,x,y){build(c,[],x,y);}
 function menuKey(e){
  const its=[...M.querySelectorAll('.v973-it')].filter(b=>b.getAttribute('aria-disabled')!=='true');if(!its.length)return;
  let i=its.findIndex(b=>b.classList.contains('on'));
  if(e.key==='ArrowDown'||e.key==='ArrowUp'||e.key==='Home'||e.key==='End'){e.preventDefault();e.stopPropagation();
   i=e.key==='Home'?0:e.key==='End'?its.length-1:(i+(e.key==='ArrowDown'?1:-1)+its.length)%its.length;its.forEach(b=>b.classList.remove('on'));its[i].classList.add('on');its[i].focus({preventScroll:true});}
  else if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();if(i>=0)its[i].click();}
  else if(e.key==='Escape'){e.preventDefault();e.stopPropagation();const r=ctx&&ctx.row;close();try{r&&r.focus&&r.focus({preventScroll:true});}catch(_){}}
  else if(e.key==='Tab'){e.preventDefault();}
 }
 document.addEventListener('contextmenu',function(e){
  if(e.target.closest&&e.target.closest('.v973-cm')){e.preventDefault();return;}
  if(e.shiftKey&&e.ctrlKey)return;
  const t=e.target;if(!t.closest||t.closest('input,textarea,select,[contenteditable=""],[contenteditable=true],a[href],button'))return;
  const hit=rowOf(t);if(!hit)return;
  if(typeof signedIn!=='undefined'&&!signedIn)return;
  if(hit.lw.el.classList.contains('v110-ro'))return;
  e.preventDefault();e.stopPropagation();
  openFor(hit.row,hit.lw,e.clientX,e.clientY);
 },true);
 /* keyboard: context-menu key / Shift+F10 on the selected row of the window in front */
 window.addEventListener('keydown',function(e){
  if(!(e.key==='ContextMenu'||(e.key==='F10'&&e.shiftKey)))return;
  if(M&&!M.hidden){e.preventDefault();return;}
  const a=document.activeElement;if(a&&a.matches&&a.matches('input,textarea,select,[contenteditable]'))return;
  if(typeof mdiActive==='undefined'||!mdiActive)return;const w=mdiWindows.get(mdiActive);if(!w||!LISTS[w.key])return;
  const rows=[...w.el.querySelectorAll(LISTS[w.key])].filter(r=>r.offsetParent!==null);
  const r=rows.find(isSel)||rows.find(r=>r.contains(a));if(!r)return;
  e.preventDefault();e.stopPropagation();const b=r.getBoundingClientRect();
  openFor(r,{key:w.key,el:w.el},Math.round(b.left+Math.min(160,b.width/3)),Math.round(b.top+b.height/2));
 },true);
 /* close on click outside, scroll, window move / resize, focus leaving the page */
 ['pointerdown','mousedown'].forEach(t=>window.addEventListener(t,e=>{if(M&&!M.hidden&&!M.contains(e.target))close();},true));
 document.addEventListener('scroll',e=>{if(M&&!M.hidden&&!M.contains(e.target))close();},true);
 document.addEventListener('wheel',e=>{if(M&&!M.hidden&&!M.contains(e.target))close();},{capture:true,passive:true});
 window.addEventListener('resize',()=>close());window.addEventListener('blur',()=>close());
 window.addEventListener('keydown',e=>{if(M&&!M.hidden&&!M.contains(document.activeElement)&&e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();}},true);
})();
"""

def patch(s):
    """inside the app's main script (its names are not visible to a separate script block)"""
    import json
    i = s.index('/* ---------- V927 / V937: Estimates window')   # inside the main script; the test hook stays after the last block
    assert s.count('V973C:') == 0
    return s[:i] + JS.replace('__CSS973C__', json.dumps(CSS)) + '\n' + s[i:]
