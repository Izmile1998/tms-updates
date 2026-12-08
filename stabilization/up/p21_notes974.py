"""1.0.974 - One shared note pop-up, on top of 1.0.973 (owner's reports of 8 Dec 2026: the Disputes note pop-up looked
unfinished and opened partly outside its window, over other windows; Esc with a note open also closed the Citations
window; a note pop-up stayed on top of a window opened later).

(1) One note pop-up for every list with a notes log: Citations, Inspections and truck Chains (one pop-up, as before)
    and Invoice disputes. The same composer is used where the notes log sits inside an edit window: Work orders.
    - header: name / record and its number, a clear close button;
    - the notes, grouped by day ("Update 10/27/2026"), newest first (the 1.0.972 rules), each entry with time and
      author; no notes: a short centred "No notes yet - Add the first note below";
    - composer on one row, all 36 px high and rounded alike: a text box that grows from 1 to 5 lines ("Write a note..."),
      a date button ("Today" = now; click = date and time picker, the chosen time is saved with that entry), Add (only
      active when there is text). Under it a small grey tip: Enter = new line, Ctrl+Enter = add, Esc = close.
(2) The pop-up is part of its window: it opens under the row it belongs to (above it when there is no room below),
    always inside its own window, and is made smaller when the window is small. It moves, minimizes, maximizes and
    closes with its window, and another window brought to the front covers it; clicking the window brings both back.
    It can still be resized; it stays inside the window.
(3) Esc with a note open closes only the note (the window stays). Text typed but not added is kept for that record
    and is there again when the note is reopened (before: Citations added it as a note on close, Disputes lost it).
"""
import json

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

CSS = r"""
.v974-np{position:absolute!important;z-index:9000!important;display:flex;flex-direction:column;box-sizing:border-box;background:#fff;color:#1f2a37;border:1px solid #b6c4d6;border-radius:10px;box-shadow:0 10px 30px rgba(16,32,56,.28);font:12.5px/1.4 Tahoma,Arial,sans-serif;resize:both;overflow:hidden;min-width:280px;min-height:230px;max-width:none!important;max-height:none!important;margin:0}
.v974-np[hidden]{display:none!important}
html.v967-mc .v974-np{font-family:inherit;border-radius:8px}
.v974-hd{flex:0 0 auto;display:flex;align-items:center;gap:10px;padding:9px 8px 9px 14px;border-bottom:1px solid #e1e7ef}
.v974-ti{flex:1 1 auto;min-width:0;display:flex;align-items:baseline;gap:8px;overflow:hidden}
.v974-ti b{font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#16202c}
.v974-ti span{flex:0 1 auto;color:#566373;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.v974-x{flex:0 0 30px;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:6px;background:transparent;color:#3f4b5a;cursor:pointer;padding:0}
.v974-x:hover{background:#e7edf5;color:#0d1520}.v974-x:focus-visible{outline:2px solid #2f6db5;outline-offset:1px}
.v974-x svg{width:14px;height:14px}
.v974-bd{flex:1 1 auto;min-height:0;display:flex;flex-direction:column}
.v974-np .v974-bd>.v80-nb{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;background:transparent!important;border:0!important;padding:0!important;margin:0!important;box-shadow:none!important}
.v974-np .v30-log{flex:1 1 0!important;min-height:60px!important;max-height:none!important;overflow:auto!important;border:0!important;background:transparent!important;padding:6px 16px 10px!important}
.v974-empty{display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:100%;padding:18px 8px!important;box-sizing:border-box;text-align:center;color:#566373;font-size:12px}
.v974-empty b{font-size:13px;color:#2a3440}
.v974-cmp{position:relative;display:flex;align-items:flex-end;gap:8px;padding:10px 12px 0;border-top:1px solid #e1e7ef;margin:0}
.v29-notes .v974-cmp{border-top:0;padding:8px 0 0}
.v974-cmp textarea.v30-notein{display:block;flex:1 1 auto;min-width:0;width:auto!important;height:36px;min-height:36px!important;max-height:108px!important;box-sizing:border-box!important;resize:none!important;overflow-y:hidden;margin:0!important;padding:8px 12px!important;border:1px solid #bfcbda!important;border-radius:8px!important;background:#fff!important;color:#1f2a37!important;font:12.5px/18px Tahoma,Arial,sans-serif!important;outline:none;box-shadow:none}
html.v967-mc .v974-cmp textarea.v30-notein,html.v967-mc .v974-date,html.v967-mc .v974-cmp .v30-addnote{font-family:inherit!important}
.v974-cmp textarea.v30-notein:focus{border-color:#2f6db5!important;box-shadow:0 0 0 3px rgba(47,109,181,.18)}
.v974-cmp textarea.v30-notein::placeholder{color:#6f7b8a;opacity:1}
.v974-dw{flex:0 0 auto;display:inline-flex}
.v974-date{height:36px;box-sizing:border-box;display:inline-flex;align-items:center;gap:6px;margin:0;padding:0 11px;border:1px solid #bfcbda;border-radius:8px;background:#f4f7fb;color:#1f2a37;font:12px Tahoma,Arial,sans-serif;white-space:nowrap;cursor:pointer}
.v974-date:hover{background:#eaf0f7}.v974-date:focus-visible{outline:2px solid #2f6db5;outline-offset:1px}
.v974-date svg{width:14px;height:14px;flex:0 0 14px;color:#4a5869}
.v974-date.set{border-color:#2f6db5;background:#e8f1fc;color:#17457c}.v974-date.set svg{color:#2f6db5}
.v974-cmp .v30-addnote{flex:0 0 auto;height:36px!important;min-width:66px;box-sizing:border-box;display:inline-flex!important;align-items:center;justify-content:center;gap:0!important;margin:0!important;padding:0 16px!important;border:0!important;border-radius:8px!important;background:#2f6db5!important;color:#fff!important;font:bold 12.5px Tahoma,Arial,sans-serif!important;cursor:pointer;align-self:flex-end!important;transform:none!important;box-shadow:none}
.v974-cmp .v30-addnote:hover:not(:disabled){background:#255c9b!important}
.v974-cmp .v30-addnote:focus-visible{outline:2px solid #17457c;outline-offset:2px}
.v974-cmp .v30-addnote:disabled{background:#c9d3df!important;color:#fff!important;cursor:default}
.v974-tip{flex:0 0 auto;padding:4px 12px 10px;color:#5f6b7a;font-size:11px;line-height:1.3}
.v29-notes .v974-tip{padding:4px 0 2px}
.v974-np .v29-notes .v974-cmp{border-top:1px solid #e1e7ef;padding:10px 12px 0}.v974-np .v29-notes .v974-tip{padding:4px 12px 10px}
body.v14-dark .v974-np .v29-notes .v974-cmp{border-color:#2b3f5e}
.v974-wnh{margin:10px 0 6px;padding:4px 0;border-top:2px solid #6b7785;border-bottom:2px solid #6b7785;font:bold 12px Tahoma,Arial,sans-serif;color:#2a3440;text-align:center}.v974-wnh:first-child{margin-top:2px}
body.v14-dark .v974-wnh{border-color:#8091a6;color:#d6e0ee}html.v967-mc .v974-wnh{font-family:inherit}
.v974-tip .v974-te{display:none}.v974-np .v974-tip .v974-te{display:inline}
.v974-dp{position:absolute;right:12px;bottom:calc(100% + 6px);z-index:5;box-sizing:border-box;display:flex;flex-direction:column;gap:8px;min-width:236px;padding:10px;background:#fff;color:#1f2a37;border:1px solid #b6c4d6;border-radius:8px;box-shadow:0 6px 18px rgba(16,32,56,.24)}
.v974-dp label{font-size:11.5px;color:#3a4654;font-weight:bold}
.v974-dp input{height:30px;box-sizing:border-box;border:1px solid #bfcbda;border-radius:6px;padding:0 8px;font:12px Tahoma,Arial,sans-serif;color:#1f2a37;background:#fff}
.v974-dpb{display:flex;gap:6px;justify-content:flex-end}
.v974-dpb button{height:28px;padding:0 12px;border:1px solid #bfcbda;border-radius:6px;background:#f4f7fb;color:#1f2a37;font:12px Tahoma,Arial,sans-serif;cursor:pointer}
.v974-dpb .v974-ok{background:#2f6db5;border-color:#2f6db5;color:#fff;font-weight:bold}
body.v14-dark .v974-np{background:#15253b;color:#dbe4ef;border-color:#33496b;box-shadow:0 10px 30px rgba(0,0,0,.55)}
body.v14-dark .v974-hd,body.v14-dark .v974-cmp{border-color:#2b3f5e}
body.v14-dark .v974-ti b{color:#eef3f9}body.v14-dark .v974-ti span{color:#a9b8ca}
body.v14-dark .v974-x{color:#c3cfdd}body.v14-dark .v974-x:hover{background:#22385a;color:#fff}
body.v14-dark .v974-empty{color:#a9b8ca}body.v14-dark .v974-empty b{color:#e3eaf3}
body.v14-dark .v974-cmp textarea.v30-notein{background:#0f1b2d!important;border-color:#3d5679!important;color:#e6edf6!important}
body.v14-dark .v974-cmp textarea.v30-notein:focus{border-color:#6aa3e3!important;box-shadow:0 0 0 3px rgba(106,163,227,.22)}
body.v14-dark .v974-cmp textarea.v30-notein::placeholder{color:#8fa0b6}
body.v14-dark .v974-date{background:#1b2f4b;border-color:#3d5679;color:#dbe4ef}body.v14-dark .v974-date svg{color:#a9b8ca}
body.v14-dark .v974-date:hover{background:#22385a}body.v14-dark .v974-date.set{background:#1d3a60;border-color:#6aa3e3;color:#cfe3fb}
body.v14-dark .v974-cmp .v30-addnote{background:#2f6db5!important}body.v14-dark .v974-cmp .v30-addnote:hover:not(:disabled){background:#3a7cc9!important}
body.v14-dark .v974-cmp .v30-addnote:disabled{background:#33465f!important;color:#9fb0c4!important}
body.v14-dark .v974-tip{color:#a0b0c3}
body.v14-dark .v974-dp{background:#15253b;color:#dbe4ef;border-color:#33496b}body.v14-dark .v974-dp label{color:#c3cfdd}
body.v14-dark .v974-dp input{background:#0f1b2d;border-color:#3d5679;color:#e6edf6;color-scheme:dark}
body.v14-dark .v974-dpb button{background:#1b2f4b;border-color:#3d5679;color:#dbe4ef}body.v14-dark .v974-dpb .v974-ok{background:#2f6db5;border-color:#2f6db5;color:#fff}
"""

JS = r"""
/* V974N: one shared note pop-up, part of its window */
const V974I={x:'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9m0-9l-9 9" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" fill="none"/></svg>',
 cal:'<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="3" width="12" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M2 6.5h12M5 1.6v3M11 1.6v3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'};
function v974DateHtml(){return '<span class="v974-dw"><button type="button" class="v974-date" title="Date and time of this entry (Today = now)" aria-label="Date of the new entry: Today">'+V974I.cal+'<span>Today</span></button><input type="hidden" class="v972-nd" value=""></span>';}
function v974Tip(){return '<div class="v974-tip">Enter = new line · Ctrl+Enter = add<span class="v974-te"> · Esc = close</span></div>';}
function v974Cmp(onclick){return '<div class="v974-cmp"><textarea class="v30-notein" rows="1" placeholder="Write a note…" aria-label="New note"></textarea>'+v974DateHtml()+'<button type="button" class="v30-addnote v974-add" disabled title="Add note (Ctrl+Enter)" onclick="'+onclick+'">Add</button></div>'+v974Tip();}
function v974Shell(title,sub,inner,closeJs){return '<div class="v974-hd"><div class="v974-ti"><b>'+esc(title||'')+'</b>'+(sub?'<span>'+esc(sub)+'</span>':'')+'</div><button type="button" class="v974-x v80-px" title="Close (Esc)" aria-label="Close" onclick="'+closeJs+'">'+V974I.x+'</button></div><div class="v974-bd">'+inner+'</div>';}
const V974E='<div class="v30-empty v974-empty"><b>No notes yet</b><span>Add the first note below</span></div>';
/* the date button: hidden .v972-nd carries the chosen time (data-ts); empty = now */
function v974DateReset(root){if(!root)return;root.querySelectorAll('.v974-dw').forEach(w=>{const i=w.querySelector('.v972-nd'),b=w.querySelector('.v974-date');if(i){i.value='';delete i.dataset.ts;}if(b){b.classList.remove('set');b.querySelector('span').textContent='Today';b.setAttribute('aria-label','Date of the new entry: Today');}});}
function v974Label(iso){const t=new Date(iso);if(isNaN(t))return 'Today';const p=x=>String(x).padStart(2,'0');let h=t.getHours();const ap=h>=12?'PM':'AM';h=h%12||12;return p(t.getMonth()+1)+'/'+p(t.getDate())+'/'+t.getFullYear()+' '+h+':'+p(t.getMinutes())+' '+ap;}
function v974Grow(ta){if(!ta)return;const S=(k,v)=>ta.style.setProperty(k,v,'important');S('max-height','108px');S('min-height','36px');S('height','36px');const h=Math.min(ta.scrollHeight+2,108);S('height',Math.max(36,h)+'px');S('overflow-y',ta.scrollHeight+2>108?'auto':'hidden');}
function v974Sync(cmp){if(!cmp)return;const ta=cmp.querySelector('textarea.v30-notein'),b=cmp.querySelector('.v30-addnote');if(b&&ta)b.disabled=!ta.value.trim();v974Grow(ta);}
/* drafts: text typed but not added, per record, kept while the app is open (and over a reload in this tab) */
const V974D=(()=>{let m={};try{m=JSON.parse(sessionStorage.getItem('v974_drafts')||'{}')||{};}catch(e){}return m;})();
function v974DKey(root){const nb=root&&root.querySelector('.v80-nb');if(!nb||!nb.dataset.id)return '';return (nb.classList.contains('li-nb')?'disp:':'cit:')+nb.dataset.id;}
function v974DSave(){try{sessionStorage.setItem('v974_drafts',JSON.stringify(V974D));}catch(e){}}
function v974KeepDraft(root){const k=v974DKey(root);if(!k)return;const ta=root.querySelector('.v974-cmp textarea.v30-notein');const v=ta?ta.value:'';if(v.trim())V974D[k]=v;else delete V974D[k];v974DSave();}
function v974LoadDraft(root){const k=v974DKey(root);const ta=root.querySelector('.v974-cmp textarea.v30-notein');if(!ta)return;if(k&&V974D[k]&&!ta.value)ta.value=V974D[k];v974Sync(ta.closest('.v974-cmp'));}
/* placement: inside the window's work area, under the row (above when there is no room), smaller when needed */
function v974Bounds(win){const r=win.getBoundingClientRect();const t=win.querySelector(':scope>.mdi-title');const top=t?t.getBoundingClientRect().bottom:r.top;
 return {l:r.left+win.clientLeft+6,r:r.left+win.clientLeft+win.clientWidth-6,t:top+6,b:r.top+win.clientTop+win.clientHeight-6,ox:r.left+win.clientLeft,oy:r.top+win.clientTop};}
function v974Place(p){const s=p._v974;if(!s||!p.isConnected||p.hidden)return;const win=s.win;if(!win.isConnected||!win.offsetParent)return;const B=v974Bounds(win);
 const bw=B.r-B.l,bh=B.b-B.t;if(bw<40||bh<40)return;p.style.minWidth=Math.min(280,bw)+'px';p.style.minHeight=Math.min(160,bh)+'px';
 let W=p.offsetWidth,H=p.offsetHeight;if(W>bw){W=Math.max(Math.min(280,bw),bw);p.style.width=W+'px';}if(H>bh){H=Math.max(Math.min(230,bh),bh);p.style.height=H+'px';}
 const a=s.anchor&&s.anchor();let ar=null;if(a&&a.isConnected&&a.getClientRects().length){const row=a.closest('tr')||a;const rr=row.getBoundingClientRect(),cr=a.getBoundingClientRect();const sc=a.closest('.v80-scroll,.li-sc,.mdi-content')||win;const sr=sc.getBoundingClientRect();
  const top=Math.max(rr.top,sr.top),bot=Math.min(rr.bottom,sr.bottom);if(bot>top)ar={t:rr.top,b:rr.bottom,l:cr.left};else ar={t:Math.min(Math.max(rr.top,sr.top),sr.bottom),b:Math.min(Math.max(rr.bottom,sr.top),sr.bottom),l:cr.left};}
 if(!ar)ar=s.last||{t:B.t,b:B.t,l:B.l};s.last=ar;
 let y;const below=B.b-(ar.b+2),above=(ar.t-2)-B.t;
 if(H<=below)y=ar.b+2;else if(H<=above)y=ar.t-2-H;else{if(below>=above){y=ar.b+2;if(below>=160){H=below;p.style.height=H+'px';}else y=B.b-H;}else{if(above>=160){H=above;p.style.height=H+'px';y=ar.t-2-H;}else y=B.t;}}
 y=Math.max(B.t,Math.min(y,B.b-H));const x=Math.max(B.l,Math.min(ar.l,B.r-W));
 const L=Math.round(x-B.ox)+'px',T=Math.round(y-B.oy)+'px';if(p.style.left!==L)p.style.left=L;if(p.style.top!==T)p.style.top=T;}
function v974Track(p){if(p._v974t)return;p._v974t=1;const tick=()=>{if(!p.isConnected||p.hidden||!p._v974){p._v974t=0;return;}try{v974Place(p);}catch(e){}requestAnimationFrame(tick);};requestAnimationFrame(tick);}
function v974Mount(p,anchorEl,win,sizeKey,def,anchorFn){if(!win)win=anchorEl&&anchorEl.closest('.mdi-child');if(!win)return false;
 if(p.parentNode!==win)win.appendChild(p);p.classList.add('v974-np');p.style.position='absolute';p.style.right='';p.style.bottom='';
 let sz={};try{sz=JSON.parse(localStorage.getItem(sizeKey)||'{}')||{};}catch(e){}p.style.width=(sz.w||def.w)+'px';p.style.height=(sz.h||def.h)+'px';
 p._v974={win,anchor:anchorFn||(()=>anchorEl),last:null};v974Place(p);v974Track(p);return true;}
/* Citations, Inspections, Chains */
function v974CitShow(id,cell){const c=v80Get(id);if(!c)return;const p=v80PopEl();
 if(v80PopId===id&&!p.hidden&&p.parentNode===cell.closest('.mdi-child'))return;if(!p.hidden)V80G.popClose();
 const win=cell.closest('.mdi-child');if(!win)return;
 v80PopId=id;v80Pin=true;p.className='v974-np';p.setAttribute('role','dialog');p.setAttribute('aria-label','Notes');
 p.innerHTML=v974Shell(c.driver||'Citation',c.cit||c.dver||'',v80Notes(c),'V80.popClose()');p.hidden=false;
 const sel='.v80-date[data-id="'+CSS.escape(id)+'"],.v92-nt[data-nid="'+CSS.escape(id)+'"]';
 v974Mount(p,cell,win,'v80_pop',{w:470,h:440},()=>win.querySelector(sel)||cell);v80Anchor={id,dx:0,dy:0};v974LoadDraft(p);
 setTimeout(()=>{const ta=p.querySelector('.v30-notein');if(ta){ta.focus();ta.setSelectionRange(ta.value.length,ta.value.length);}},30);}
function v974Glue(){}
/* Work order notes log: entries grouped under "Update mm/dd/yyyy", newest day first (the entries are already in time order) */
function v974WoGroup(log){let last='';[...log.querySelectorAll(':scope>.v30-n')].forEach(r=>{const b=r.querySelector('.v30-h b');if(!b)return;const m=/^(\d{2}\/\d{2}\/\d{4}) (.+)$/.exec(b.textContent.trim());if(!m)return;
 if(m[1]!==last){last=m[1];const h=document.createElement('div');h.className='v80-nh v974-wnh';h.innerHTML='<span>Update '+m[1]+'</span>';r.before(h);}b.textContent=m[2];});}
/* composer behaviour, wherever it appears */
document.addEventListener('input',e=>{const t=e.target;if(t&&t.matches&&t.matches('.v974-cmp textarea.v30-notein'))v974Sync(t.closest('.v974-cmp'));},true);
document.addEventListener('keydown',e=>{const t=e.target;if(!(t&&t.matches&&t.matches('.v974-cmp textarea.v30-notein')))return;
 if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();e.stopPropagation();const b=t.closest('.v974-cmp').querySelector('.v30-addnote');v974Sync(t.closest('.v974-cmp'));if(b&&!b.disabled)b.click();}},true);
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.v974-cmp .v30-addnote');if(!b)return;const cmp=b.closest('.v974-cmp');setTimeout(()=>{v974Sync(cmp);const r=cmp.closest('.v974-np');if(r)v974KeepDraft(r);},0);},true);
/* date and time picker */
function v974DpClose(){document.querySelectorAll('.v974-dp').forEach(d=>d.remove());}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.v974-date');
 if(!b){if(!(e.target.closest&&e.target.closest('.v974-dp')))v974DpClose();return;}
 e.preventDefault();e.stopPropagation();const cmp=b.closest('.v974-cmp');if(!cmp)return;const had=cmp.querySelector('.v974-dp');v974DpClose();if(had)return;
 const hid=cmp.querySelector('.v972-nd');const p2=x=>String(x).padStart(2,'0');const t=hid&&hid.dataset.ts?new Date(hid.dataset.ts):new Date();
 const v=t.getFullYear()+'-'+p2(t.getMonth()+1)+'-'+p2(t.getDate())+'T'+p2(t.getHours())+':'+p2(t.getMinutes());
 const d=document.createElement('div');d.className='v974-dp';d.setAttribute('role','dialog');d.setAttribute('aria-label','Date and time of this entry');
 d.innerHTML='<label for="v974dti">Date and time of this entry</label><input id="v974dti" type="datetime-local" class="v974-dti" value="'+v+'"><div class="v974-dpb"><button type="button" class="v974-now">Today (now)</button><button type="button" class="v974-ok">Use</button></div>';
 cmp.appendChild(d);const inp=d.querySelector('input');setTimeout(()=>inp.focus(),0);
 const use=()=>{const x=new Date(inp.value);if(!inp.value||isNaN(x)){inp.style.outline='2px solid #d9382d';setTimeout(()=>inp.style.outline='',1400);return;}
  hid.dataset.ts=x.toISOString();hid.value=v974Label(hid.dataset.ts);b.classList.add('set');b.querySelector('span').textContent=v974Label(hid.dataset.ts);b.setAttribute('aria-label','Date of the new entry: '+v974Label(hid.dataset.ts));d.remove();cmp.querySelector('textarea')?.focus();};
 d.querySelector('.v974-ok').onclick=ev=>{ev.stopPropagation();use();};
 d.querySelector('.v974-now').onclick=ev=>{ev.stopPropagation();v974DateReset(cmp);d.remove();cmp.querySelector('textarea')?.focus();};
 inp.addEventListener('keydown',ev=>{if(ev.key==='Enter'){ev.preventDefault();ev.stopPropagation();use();}else if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();d.remove();b.focus();}});
 d.addEventListener('keydown',ev=>{if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();d.remove();b.focus();}});},true);
/* Esc: with a note open in the window in front (or focus in a note), Esc closes only the note */
function v974Close(p){if(!p)return;v974DpClose();if(p.id==='v80Pop'){try{V80.popClose();}catch(e){p.hidden=true;}}else if(p.classList.contains('li-notep')){try{LI.noteClose();}catch(e){p.remove();}}else p.hidden=true;}
window.__v974Close=v974Close;
window.addEventListener('keydown',e=>{if(e.key!=='Escape'||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey)return;
 const t=e.target;if(t&&t.closest&&t.closest('.v94-ded,.v30-editta,.v30-editbar,.v974-dp'))return;   /* an entry being edited / the date picker close first, on their own */
 if(document.querySelector('.v973-cm:not([hidden])'))return;
 let p=t&&t.closest&&t.closest('.v974-np');
 if(!p){let fw=null;try{const w=mdiActive&&mdiWindows.get(mdiActive);fw=w&&!w.minimized?w.el:null;}catch(_){}if(fw)p=[...fw.querySelectorAll(':scope>.v974-np')].find(x=>!x.hidden&&x.getClientRects().length);}
 if(!p)return;e.preventDefault();e.stopImmediatePropagation();v974Close(p);},true);
"""

def patch(s):
    # composer and empty state, everywhere the notes log is drawn
    s = rep(s, "<div class=\"v30-noteadd\"><textarea class=\"v30-notein\" rows=\"1\" ></textarea>${v972ND}<button type=\"button\" class=\"v30-addnote\" title=\"Add note (Ctrl+Enter)\" onclick=\"V80.addNote('${q}',this)\"><span>Add</span></button></div>",
               "${v974Cmp(\"V80.addNote('\"+q+\"',this)\")}")
    s = rep(s, "'<div class=\"v30-empty\">No notes yet.</div>'", "V974E", 3)
    # Citations family pop-up: the shared one, inside its window
    s = rep(s, "function v80Glue(){if(v80GlueOn)return;", "function v80Glue(){return;}function v80GlueOld(){if(v80GlueOn)return;")
    s = rep(s, "p.id='v80Pop';p.className='v80-pop';p.hidden=true;", "p.id='v80Pop';p.className='v974-np';p.hidden=true;")
    s = rep(s, "function v80PopShow(id,cell){const c=v80Get(id);", "function v80PopShow(id,cell){return v974CitShow(id,cell);}function v80PopShowOld(id,cell){const c=v80Get(id);")
    # closing keeps typed text as a draft (was: added as a note)
    s = rep(s, "popClose(){const p=document.getElementById('v80Pop');if(p&&!p.hidden&&v80PopId){const ta=p.querySelector('.v30-notein'),c=v80Get(v80PopId);if(ta&&c&&ta.value.trim()){const ts=v972NewTs(p)||new Date().toISOString();const nn={ts,text:ta.value.trim(),user:v80UName(typeof activeUser!=='undefined'?activeUser:'')||'User',nid:v972Id()};(c.notes=c.notes||[]).push(nn);v972Uniq(c.notes,nn);ta.value='';v972NdClear(p);v80Save();}}",
               "popClose(){const p=document.getElementById('v80Pop');if(p&&!p.hidden&&v80PopId){v974KeepDraft(p);v974DpClose();}")
    # the date of a new entry: the date button's chosen time
    s = rep(s, "function v972NewTs(nb){const i=nb&&nb.querySelector('.v972-nd');const now=new Date();",
               "function v972NewTs(nb){const i=nb&&nb.querySelector('.v972-nd');const now=new Date();if(i&&i.dataset.ts)return i.dataset.ts;")
    s = rep(s, "function v972NdClear(nb){const i=nb&&nb.querySelector('.v972-nd');if(i)i.value='';}",
               "function v972NdClear(nb){const i=nb&&nb.querySelector('.v972-nd');if(i){i.value='';delete i.dataset.ts;}try{v974DateReset(nb);}catch(e){}}")
    # Invoice disputes note: the shared pop-up, inside the Disputes window, under its row
    s = rep(s, "const r=el.getBoundingClientRect();const n=document.createElement('div');n.className='li-notep';n.dataset.winKey=w.key;\n  n.innerHTML=`<div class=\"v80-ph\"><b>Note</b><span>#${esc(d.no)} ${esc(nick(d.member))}</span><button type=\"button\" class=\"v80-px\" title=\"Close\">✕</button></div><div class=\"v80-pb\"><div class=\"v29-notes v80-nb li-nb\" data-id=\"${esc(d.id)}\"><div class=\"v30-log\">${dispNoteBody(d)}</div><div class=\"v30-noteadd\"><textarea class=\"v30-notein\" rows=\"1\" placeholder=\"Type a note. Enter = new line, Ctrl+Enter = add\"></textarea>${v972ND}<button type=\"button\" class=\"v30-addnote\" title=\"Add note (Ctrl+Enter)\" onclick=\"LI.addNote('${esc(d.id)}',this)\"><svg class=\"pcs-icon\" aria-hidden=\"true\"><use href=\"#pcs-new-wo\"></use></svg><span>Add</span></button></div></div></div>`;\n  document.body.append(n);\n  let sz={};try{sz=JSON.parse(localStorage.getItem('li_notep')||'{}')||{};}catch(e){}\n  const W=Math.min(sz.w||420,innerWidth-20);n.style.width=W+'px';n.style.height=Math.min(sz.h||420,innerHeight-20)+'px';\n  const left=Math.max(8,Math.min(r.left,innerWidth-W-10));n.style.left=left+'px';n.style.top=(r.bottom+4)+'px';\n  const hh=n.offsetHeight;if(r.bottom+4+hh>innerHeight-8)n.style.top=Math.max(8,innerHeight-hh-8)+'px';\n  n.querySelector('.v80-px').onclick=()=>LI.noteClose();",
               "const n=document.createElement('div');n.className='li-notep v974-np';n.dataset.winKey=w.key;n.setAttribute('role','dialog');n.setAttribute('aria-label','Notes');\n  const sub=['#'+d.no,nick(d.member),d.invNo||''].filter(Boolean).join(' · ');\n  n.innerHTML=v974Shell('Dispute',sub,'<div class=\"v29-notes v80-nb li-nb\" data-id=\"'+esc(d.id)+'\"><div class=\"v30-log\">'+dispNoteBody(d)+'</div>'+v974Cmp(\"LI.addNote('\"+esc(d.id)+\"',this)\")+'</div>','LI.noteClose()');\n  const did=d.id;v974Mount(n,el,w.el,'li_notep',{w:440,h:420},()=>{const c=w.el.querySelector('tr[data-k] .li-memc[data-id=\"'+CSS.escape(did)+'\"]')||w.el.querySelector('.li-memc[data-id=\"'+CSS.escape(did)+'\"]');return c&&c.isConnected?c:(el.isConnected?el:null);});v974LoadDraft(n);")
    s = rep(s, "noteClose(){const n=document.querySelector('.li-notep');if(!n)return;n.remove();", "noteClose(){const n=document.querySelector('.li-notep');if(!n)return;v974KeepDraft(n);v974DpClose();n.remove();")
    # Work orders: notes log inside the edit window, same composer
    s = rep(s, "inp.placeholder='Type a note. Enter = new line, Ctrl+Enter = add';", "inp.placeholder='Write a note…';inp.setAttribute('aria-label','New note');")
    s = rep(s, "btn.innerHTML='<svg class=\"pcs-icon\" aria-hidden=\"true\"><use href=\"#pcs-new-wo\"></use></svg><span>Add</span>';", "btn.textContent='Add';btn.disabled=true;btn.classList.add('v974-add');")
    s = rep(s, "const ndw=document.createElement('span');ndw.innerHTML=v972ND;const nd=ndw.firstChild;add.append(inp,nd,btn);fs.append(log,add);",
               "add.className='v974-cmp';const ndw=document.createElement('span');ndw.innerHTML=v974DateHtml();const nd=ndw.firstChild;add.append(inp,nd,btn);const tipw=document.createElement('div');tipw.innerHTML=v974Tip();fs.append(log,add,tipw.firstChild);")
    s = rep(s, "  log.scrollTop=keep?top:0;\n };", "  log.scrollTop=keep?top:0;try{v974WoGroup(log);}catch(e){}\n };")
    # the 1.0.973 Esc order knows the new pop-up
    s = rep(s, ".dd-ov,.fm-menu,.v80-pop,.v80pp,", ".dd-ov,.fm-menu,.v80-pop,.v974-np,.v80pp,")
    i = s.index('/* ---------- V927 / V937: Estimates window')
    js = "\n(function(){const st=document.createElement('style');st.id='v974nCss';st.textContent=" + json.dumps(CSS) + ";document.head.appendChild(st);})();\n" + JS + "\n"
    assert s.count('V974N:') == 0
    return s[:i] + js + s[i:]
