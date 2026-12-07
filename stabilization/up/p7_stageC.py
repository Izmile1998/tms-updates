"""Stage C (1.0.961): large tables open fast (U-08), by incremental rendering.

What changes
  When an invoice or the Work Orders list is opened with many rows, the window is drawn with the first rows only,
  and the remaining rows are added in batches immediately afterwards (one batch per frame). Nothing about the data
  changes: the complete list is still built from the complete data, in the same order, with the same filters,
  sorting, totals and selection classes. Only *when* the rows are put on screen changes.
Safety rules (otherwise the old one-step drawing is used)
  - fewer than 400 rows in the table;
  - the list is scrolled (so the scroll position never jumps), a field in it has focus, or a row is being
    highlighted / scrolled into view;
  - the table contains nested tables (rows can't be split safely);
  - the table already exists and only the rows change while the user works in it (invoice repaint while scrolled).
  A newer drawing of the same window cancels the unfinished batches of the older one.
  Invoice selection bookkeeping (selUi/fit, which read the rows on screen) waits until all rows are in, so a
  selection of a row further down is never dropped. v961Flush(el) finishes any unfinished drawing at once; picture
  and print exports call it first, so they always see every row."""
from p1_sync import rep

HELPER = r"""/* ===== V961 (U-08): draw big tables in batches ===== */
const V961={min:400,first:120,batch:600,gen:new WeakMap(),pending:new Set()};
function v961Split(html){
 /* the tbody with the most rows; null when it can't be split safely */
 const re=/<tbody\b[^>]*>/gi;let m,best=null;
 while((m=re.exec(html))){const st=m.index+m[0].length,en=html.indexOf('</tbody>',st);if(en<0)break;const body=html.slice(st,en);
  const n=(body.match(/<tr[\s>]/gi)||[]).length;if(!best||n>best.n)best={st,en,n,body,idx:(html.slice(0,m.index).match(/<tbody\b/gi)||[]).length};}
 if(!best||best.n<V961.min||/<table\b/i.test(best.body))return null;
 const rows=best.body.split(/(?=<tr[\s>])/i);const lead=/^\s*<tr[\s>]/i.test(rows[0])?'':rows.shift();
 return {head:html.slice(0,best.st)+lead,rows,tail:html.slice(best.en),idx:best.idx};
}
function v961Set(el,html,o){
 o=o||{};const g=(V961.gen.get(el)||0)+1;V961.gen.set(el,g);
 const sp=o.allowed===false?null:v961Split(html);
 if(!sp){el.innerHTML=html;V961.pending.delete(el);if(o.done)try{o.done(false);}catch(e){}return false;}
 el.innerHTML=sp.head+sp.rows.slice(0,V961.first).join('')+sp.tail;
 const tb=el.querySelectorAll('tbody')[sp.idx];if(!tb){el.innerHTML=html;if(o.done)try{o.done(false);}catch(e){}return false;}
 let i=V961.first;const job={el,flush:null};
 const step=all=>{if(V961.gen.get(el)!==g||!tb.isConnected){V961.pending.delete(job);return;}
  const n=all?sp.rows.length:Math.min(sp.rows.length,i+V961.batch);tb.insertAdjacentHTML('beforeend',sp.rows.slice(i,n).join(''));i=n;
  if(i<sp.rows.length){if(!all)requestAnimationFrame(()=>setTimeout(()=>step(false),0));return;}
  V961.pending.delete(job);if(o.done)try{o.done(true);}catch(e){}};
 job.flush=()=>step(true);V961.pending.add(job);
 requestAnimationFrame(()=>setTimeout(()=>step(false),0));
 return true;
}
/* finish every unfinished drawing now (exports, printing, select-all) */
function v961Flush(el){for(const j of [...V961.pending])if(!el||j.el===el||(j.el&&el.contains&&el.contains(j.el))||(j.el&&j.el.contains&&j.el.contains(el)))try{j.flush();}catch(e){}}
window.v961Flush=v961Flush;
/* any click or key in a window that is still being drawn finishes it first, so selection, Ctrl+A, keyboard moves and the
   copy / picture / print buttons always work on every row; printing (also Ctrl+P) does the same */
document.addEventListener('mousedown',e=>{if(V961.pending.size)v961Flush((e.target&&e.target.closest&&e.target.closest('.mdi-child,.mdi-window'))||null);},true);
document.addEventListener('keydown',()=>{if(V961.pending.size)v961Flush(null);},true);
window.addEventListener('beforeprint',()=>{if(V961.pending.size)v961Flush(null);});
/* is the list in this element scrolled? */
function v961Scrolled(el){try{if(el.scrollTop>0)return true;const tb=el.querySelector('tbody');for(let n=tb&&tb.parentElement;n&&n!==el;n=n.parentElement)if(n.scrollTop>0)return true;}catch(e){}return false;}
"""


def patch(s):
    s = rep(s, "function render(){if(module==='trucks')", HELPER + "function render(){if(module==='trucks')")
    # Work Orders list: batches only for a fresh, unscrolled list
    s = rep(s, "const pane=mdiWindows.get(module)?.pane;if(pane)pane.innerHTML=html;status(headings[module]+' | Local HTML demo');}",
               "const pane=mdiWindows.get(module)?.pane;if(pane){if(module==='workorders')v961Set(pane,html,{allowed:!v961Scrolled(pane)&&!(document.activeElement&&pane.contains(document.activeElement)&&/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName))});else pane.innerHTML=html;}status(headings[module]+' | Local HTML demo');}")
    # Invoice: batches only at the top, with nothing focused or highlighted; selection bookkeeping after the last batch
    s = rep(s, " p.innerHTML=view2();const s2=p.querySelector('.li-sc');",
               " LI._v961p=v961Set(p,view2(),{allowed:!top&&!lf&&!fid&&!LI.hl,done:full=>{if(!full)return;LI._v961p=false;try{LI.selUi();LI.fit();}catch(e){}}});const s2=p.querySelector('.li-sc');")
    s = rep(s, "LI.selUi();LI.fit();if(LI.dlg&&LI.dlg.t==='d'&&!LI.dlg.snap)",
               "if(!LI._v961p){LI.selUi();LI.fit();}if(LI.dlg&&LI.dlg.t==='d'&&!LI.dlg.snap)")
    s = rep(s, "\n selUi(){const w=LIW(),p=w&&w.pane;if(!p)return;const tab=LI.tab,",
               "\n selUi(){const w=LIW(),p=w&&w.pane;if(!p)return;if(LI._v961p)return;const tab=LI.tab,")
    s = rep(s, "\n syncSel(){const w=LIW(),p=w&&w.pane;if(!p)return;",
               "\n syncSel(){const w=LIW(),p=w&&w.pane;if(!p)return;if(LI._v961p){v961Flush(p);}")
    # selFit: widths of the per-row status pickers were measured one by one, each forcing a style recalculation
    # (about 150 ms for 1,000 rows). Same widths, computed with one style read per kind of picker, then written.
    s = rep(s, " selFit(p){const c=document.createElement('canvas').getContext('2d');p.querySelectorAll('select.li-fs').forEach(s=>{const cs=getComputedStyle(s);c.font=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;const o=s.options[s.selectedIndex];if(!o)return;s.style.width=Math.ceil(c.measureText(o.text).width)+30+'px';});},",
               " selFit(p){const c=document.createElement('canvas').getContext('2d');const ss=[...p.querySelectorAll('select.li-fs')],fonts={},mem={};\n"
               "  /* V961: read every style first (one per kind of picker), then write the widths */\n"
               "  const ws=ss.map(s=>{const o=s.options[s.selectedIndex];if(!o)return null;const ck=s.className;let f=fonts[ck];if(f==null){const cs=getComputedStyle(s);f=fonts[ck]=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;}const mk=f+'|'+o.text;if(mem[mk]==null){c.font=f;mem[mk]=Math.ceil(c.measureText(o.text).width)+30+'px';}return mem[mk];});\n"
               "  ss.forEach((s,i)=>{if(ws[i]!=null&&s.style.width!==ws[i])s.style.width=ws[i];});},")
    return s
