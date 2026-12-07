"""1.0.966 - Stage D (performance and leaks), on top of 1.0.965.

(1) Work Orders list: true virtual rendering. Only the rows in view (plus 40 above and below) are in the page; two
    empty spacer rows keep the scrollbar the size of the whole list. While you scroll, the rows in view are swapped in.
    The list is still built from the complete data in the same order with the same filter and search; the selected
    row, Home / End / PageUp / PageDown / arrows, double-click and Enter work as before. Column widths are fixed from
    the widest values in the whole list (rows that take no space), so they do not jump while scrolling. Printing
    (window.print, Ctrl+P, the Print button) puts every row in the page first and goes back afterwards.
    Lists under 200 rows are drawn whole, exactly as before.
    The rows are also kept out of the five wrapper layers that rebuild the list's toolbar (each of them parsed the
    whole table into a DOM and wrote it back): they see one placeholder row; the rows are added at the end.
(2) I4: the invoice's Refresh button kept nothing selected. It now keeps the selected lines that are still in the
    invoice after the reload (the existing selUi() drops the ones that are gone).
(3) The 'unload' listener that released work-order locks is removed: browsers report "Permissions policy violation:
    unload is not allowed in this document" for it, and the same locks are already released on 'pagehide' and
    'beforeunload' (registered on the same line).
(4) Signing out also closes the work-orders live channel (cloud.wochan), not only the main one; before, it stayed
    subscribed after sign-out when live work orders were enabled.
(5) Keyboard moves in lists (found by the stage D tests; the same on 1.0.965 without virtual rendering):
    a) every move re-checked "the current row" 0 and 200 ms later and set it back to the row of THAT move, so a key
       pressed within 200 ms started from an older row: every second Down was lost, and fast repeats went backwards.
       Now a newer move cancels the re-check of older ones.
    b) the moves changed the selection but not the keyboard focus, so Enter opened the row last clicked, not the
       selected one. When the focus is on a row of the list, it now moves with the selection.
(6) A closed Work Orders window's virtual list is released when the window closes (not at the next opening).
(7) I4 (second cause, found while testing): in an invoice, a plain click on a row that was part of a selection of
    several rows (after Ctrl+A or a drag) cleared the whole selection, so nothing was selected. It now selects just
    that row. Clicking the only selected row still unselects it, as before.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

JS = r"""
/* ===== V966 (Stage D): virtual rendering of the Work Orders list ===== */
const V966={min:200,buf:40,edge:12,h0:24,woDefer:0,woArr:null,st:new Set()};
const V966PH='<tr data-v966ph="1"></tr>';
function v966Rows(arr){if(V966.woDefer){V966.woArr=arr;return V966PH;}return arr.join('');}
/* the list's HTML with the rows kept aside (one placeholder row instead) */
function v966WoHtml(){V966.woDefer=1;V966.woArr=null;let h;try{h=workorders();}finally{V966.woDefer=0;}
 /* a wrapper dropped the placeholder: build it again the old way, so no row can go missing */
 if(h.indexOf(V966PH)<0){V966.woArr=null;h=workorders();}return h;}
function v966Sweep(){for(const S of [...V966.st])if(!S.tb||!S.tb.isConnected){try{S.ro&&S.ro.disconnect();}catch(e){}V966.st.delete(S);}}
function v966Scroller(el){for(let p=el.parentElement;p&&p!==document.body;p=p.parentElement){const o=getComputedStyle(p).overflowY;if(o==='auto'||o==='scroll')return p;}return null;}
/* widest values per column (by text length), drawn as rows that take no space, so column widths do not jump */
function v966Sizers(rows){
 const best=[],len=[];const strip=x=>x.replace(/<[^>]*>/g,'').replace(/&[a-z#0-9]+;/gi,'x').length;
 for(let i=0;i<rows.length;i++){const cells=rows[i].split(/<td\b/i);for(let c=1;c<cells.length;c++){const n=strip(cells[c].slice(cells[c].indexOf('>')+1));if(len[c]==null||n>len[c]){len[c]=n;best[c]=i;}}}
 const pick=[...new Set(best.filter(x=>x!=null))];
 return pick.map(i=>rows[i].replace(/^<tr\b[^>]*>/i,'<tr class="v966-sz" aria-hidden="true" style="visibility:collapse">')).join('');
}
function v966SelFix(S,html,i){const on=S.sel&&S.keys[i]===S.sel();return html.replace(/^(<tr\b[^>]*?\bclass=")([^"]*)(")/i,(m,a,c,b)=>{const k=c.replace(/(^|\s)sel(?=\s|$)/g,' ').trim();return a+(on?(k?k+' sel':'sel'):k)+b;});}
function v966Paint(S,force){
 if(!S.tb||!S.tb.isConnected||S.full)return;
 const sc=S.sc,n=S.rows.length,h=S.h;
 const top=Math.max(0,sc.scrollTop-S.tbTop),vis=Math.ceil(sc.clientHeight/h)+1;
 const vf=Math.max(0,Math.floor(top/h)),vl=Math.min(n-1,vf+vis);
 if(!force&&S.first!=null&&vf>=S.first+(S.first>0?V966.edge:0)&&vl<=S.last-(S.last<n-1?V966.edge:0))return;
 const f=Math.max(0,vf-V966.buf),l=Math.min(n-1,vl+V966.buf);
 const ae=document.activeElement,fk=ae&&S.tb.contains(ae)&&ae.dataset?ae.dataset.wo:null;
 /* striping (nth-child) stays the same as in the whole list */
 let out='<tr class="v966-sp" aria-hidden="true"><td colspan="'+S.cols+'" style="padding:0;border:0;height:auto"><div style="height:'+(f*h)+'px"></div></td></tr>'+S.sz+((1+S.nsz+f)%2?'<tr class="v966-sp" style="display:none"></tr>':'');
 for(let i=f;i<=l;i++)out+=v966SelFix(S,S.rows[i],i);
 out+='<tr class="v966-sp" aria-hidden="true"><td colspan="'+S.cols+'" style="padding:0;border:0;height:auto"><div style="height:'+((n-1-l)*h)+'px"></div></td></tr>';
 S.tb.innerHTML=out;S.first=f;S.last=l;
 if(fk){const r=S.tb.querySelector('tr[data-wo="'+CSS.escape(fk)+'"]');if(r)try{r.focus({preventScroll:true});}catch(e){}}
}
/* every row in the page (printing, exports); stays whole until the next drawing of the list */
function v966Full(S){if(!S||!S.tb||!S.tb.isConnected||S.full)return;S.full=true;S.tb.innerHTML=S.rows.map((r,i)=>v966SelFix(S,r,i)).join('');}
function v966Unfull(S){if(!S||!S.full)return;S.full=false;S.first=null;v966Paint(S,true);}
/* put html (with the placeholder) into pane; false = list too short or no scroll area: caller draws it whole */
function v966Set(pane,html,rows,o){
 o=o||{};v966Sweep();
 const old=pane.__v966;let prevTop=null;if(old){try{prevTop=old.sc.scrollTop;old.ro&&old.ro.disconnect();if(old.onScroll)old.sc.removeEventListener('scroll',old.onScroll);}catch(e){}V966.st.delete(old);pane.__v966=null;}
 if(!rows||rows.length<V966.min||html.indexOf(V966PH)<0)return false;
 const keys=rows.map(r=>{const m=/\bdata-wo="([^"]*)"/.exec(r);return m?m[1].replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&'):'';});
 pane.innerHTML=html.replace(V966PH,'<tr class="v966-sp"><td></td></tr>');
 const tr=pane.querySelector('tr.v966-sp'),tb=tr&&tr.parentElement,sc=tb&&v966Scroller(tb);
 if(!tb||!sc||!pane.contains(sc)){pane.innerHTML=html.replace(V966PH,rows.join(''));return false;}
 const cols=Math.max(1,(rows[0].match(/<td\b/gi)||[]).length);
 const sz=v966Sizers(rows);
 const S={pane,tb,sc,rows,keys,cols,sel:o.sel||null,h:(old&&old.h)||V966.h0,tbTop:0,first:null,last:null,full:false,sz,nsz:(sz.match(/<tr\b/gi)||[]).length,ro:null,onScroll:null};
 S.tbTop=tb.getBoundingClientRect().top-sc.getBoundingClientRect().top+sc.scrollTop;
 pane.__v966=S;V966.st.add(S);
 /* scroll position kept (same list redrawn, as after a sync) */
 v966Paint(S,true);
 const r=tb.querySelector('tr[data-wo]');if(r){const hh=r.getBoundingClientRect().height;if(hh>4&&Math.abs(hh-S.h)>0.5){S.h=hh;v966Paint(S,true);}}
 if(prevTop!=null&&sc.scrollTop!==prevTop){sc.scrollTop=prevTop;v966Paint(S,true);}
 let raf=0;S.onScroll=()=>{if(raf)return;raf=requestAnimationFrame(()=>{raf=0;if(pane.__v966===S)v966Paint(S,false);});};sc.addEventListener('scroll',S.onScroll,{passive:true});
 try{S.ro=new ResizeObserver(()=>{if(!tb.isConnected||pane.__v966!==S){try{S.ro.disconnect();}catch(e){}V966.st.delete(S);return;}v966Paint(S,false);});S.ro.observe(sc);}catch(e){}
 return true;
}
window.v966Set=v966Set;window.V966=V966;
window.addEventListener('beforeprint',()=>{v966Sweep();V966.st.forEach(v966Full);});
window.addEventListener('afterprint',()=>{V966.st.forEach(v966Unfull);});
{const f=window.v961Flush;if(typeof f==='function'){window.v961Flush=v961Flush=function(el){try{if(el)V966.st.forEach(S=>{if(S.pane===el||(el.contains&&el.contains(S.pane))||(S.pane.contains&&S.pane.contains(el)))v966Full(S);});}catch(e){}return f.apply(this,arguments);};}}
/* Home / End reach the real first / last row of a virtual list (the keyboard handler only sees rows in the page) */
document.addEventListener('keydown',e=>{
 if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey||(e.key!=='Home'&&e.key!=='End'))return;
 const t=e.target;if(t&&(/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)||t.isContentEditable))return;
 try{if(typeof signedIn!=='undefined'&&!signedIn)return;if(window.v125OverlayOpen&&window.v125OverlayOpen())return;}catch(x){}
 const w=typeof mdiActive!=='undefined'&&mdiActive&&mdiWindows.get(mdiActive);const S=w&&!w.minimized&&w.pane&&w.pane.__v966;if(!S||S.full||!S.tb.isConnected)return;
 e.preventDefault();const i=e.key==='Home'?0:S.rows.length-1;
 S.sc.scrollTop=e.key==='Home'?0:S.sc.scrollHeight;v966Paint(S,true);
 const r=S.tb.querySelector('tr[data-wo="'+CSS.escape(S.keys[i])+'"]');if(!r)return;
 (r.querySelector('td')||r).dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,button:0,view:window}));
 try{r.focus({preventScroll:true});}catch(x){}
},true);
"""


def patch(s):
    # (1) rows of the Work Orders list kept aside while the wrappers rebuild the toolbar
    s = rep(s, "const rows=entries.map(w=>`<tr tabindex=\"0\" class=\"${w.id===chosen?.id?'sel':''}\" data-wo=",
               "const rows=v966Rows(entries.map(w=>`<tr tabindex=\"0\" class=\"${w.id===chosen?.id?'sel':''}\" data-wo=")
    s = rep(s, "</td></tr>`).join('');\n const buttons=toolbar('<button class=\"dept-button\" title=\"Refresh\" type=\"button\">'+icon('rotate-right')+' Refresh</button>'+btn('New Work Order'",
               "</td></tr>`));\n const buttons=toolbar('<button class=\"dept-button\" title=\"Refresh\" type=\"button\">'+icon('rotate-right')+' Refresh</button>'+btn('New Work Order'")
    s = rep(s, "function render(){if(module==='trucks')", JS + "function render(){if(module==='trucks')")
    s = rep(s, "else if(module==='workorders')html=workorders();", "else if(module==='workorders')html=v966WoHtml();")
    s = rep(s, "if(pane){if(module==='workorders')v961Set(pane,html,{",
               "if(pane){if(module==='workorders'&&html.indexOf(V966PH)>=0){const arr=V966.woArr||[];V966.woArr=null;if(!v966Set(pane,html,arr,{sel:()=>selected.workorders})){html=html.replace(V966PH,arr.join(''));v961Set(pane,html,{allowed:!v961Scrolled(pane)});}}else if(module==='workorders')v961Set(pane,html,{")
    # (2) I4: Refresh keeps the selected lines that are still there
    s = rep(s, "refresh(){LI.fresh=1;Object.keys(LI.sel).forEach(k=>{LI.sel[k]=[];});",
               "refresh(){LI.fresh=1;const v966k=LI.tab,v966s=(LI.sel[v966k]||[]).slice(),v966t={},v966r=(pp,k)=>pp.querySelector('.li-sc tbody tr[data-k=\"'+CSS.escape(k)+'\"]');try{const pp=LIW()&&LIW().pane;if(pp){if(LI._v961p)v961Flush(pp);v966s.forEach(k=>{const r=v966r(pp,k);if(r)v966t[k]=r.textContent;});}}catch(e){}Object.keys(LI.sel).forEach(k=>{LI.sel[k]=[];});")
    s = rep(s, "try{window.v85Unsel&&window.v85Unsel();}catch(e){}LI.msg='';paint();},\n eye(e)",
               "try{window.v85Unsel&&window.v85Unsel();}catch(e){}if(v966k in LI.sel)LI.sel[v966k]=v966s.filter(k=>k in v966t);LI.msg='';paint();\n  /* V966: keep a selected line only if it is still the same line (keys follow the line's position) */\n  try{const pp=LIW()&&LIW().pane;if(pp&&LI.sel[v966k]&&LI.sel[v966k].length){if(LI._v961p)v961Flush(pp);const keep=LI.sel[v966k].filter(k=>{const r=v966r(pp,k);return r&&r.textContent===v966t[k];});LI.sel[v966k].forEach(k=>{if(keep.indexOf(k)<0){const r=v966r(pp,k);if(r){r.classList.remove('li-sel','selected','v114-ms');r.removeAttribute('aria-selected');}}});LI.sel[v966k]=keep;LI.selUi();}}catch(e){}},\n eye(e)")
    # (3) no 'unload' listener
    s = rep(s, "window.addEventListener('unload',()=>{v70ReleaseAllLocks();});", "")
    # (4) sign-out closes the work-orders live channel too
    s = rep(s, "try{if(sb){if(cloud.chan)sb.removeChannel(cloud.chan);cloud.chan=null;sb.auth.signOut();}}catch{}",
               "try{if(sb){if(cloud.chan)sb.removeChannel(cloud.chan);cloud.chan=null;if(cloud.wochan)sb.removeChannel(cloud.wochan);cloud.wochan=null;sb.auth.signOut();}}catch{}")
    # (5) keyboard: newer move wins; focus follows the selection
    s = rep(s, "  cell.dispatchEvent(new MouseEvent('click',o));\n  last=r;const sc=scope();const again=()=>{let n=r.isConnected?r:null;",
               "  const v966f=document.activeElement;cell.dispatchEvent(new MouseEvent('click',o));\n  try{if(v966f&&v966f!==r&&v966f.matches&&v966f.matches(ROW)&&r.tabIndex>=0&&r.isConnected)r.focus({preventScroll:true});}catch(e){}\n  last=r;const sc=scope();const v966t=(pick.t=(pick.t||0)+1);const again=()=>{if(pick.t!==v966t)return;let n=r.isConnected?r:null;")
    # (6) release on close
    s = rep(s, "window.v966Set=v966Set;window.V966=V966;",
               "window.v966Set=v966Set;window.V966=V966;\n{const o=mdiTryClose;mdiTryClose=function(){const r=o.apply(this,arguments);try{setTimeout(v966Sweep,0);setTimeout(v966Sweep,1200);}catch(e){}return r;};}")
    # (7) click on one of several selected invoice rows keeps that row selected
    s = rep(s, "if(tr&&p.contains(tr)){const was=tr.classList.contains('li-sel');rows.forEach(clr);if(!was)tr.classList.add('li-sel','selected');}",
               "if(tr&&p.contains(tr)){const was=tr.classList.contains('li-sel')&&rows.filter(r=>r.classList.contains('li-sel')||r.classList.contains('v114-ms')||r.classList.contains('selected')).length===1;rows.forEach(clr);if(!was)tr.classList.add('li-sel','selected');}")
    return s
