"""1.0.971 - Readability, on top of 1.0.969 (owner's report of 8 Dec 2026 about the Sync details panel, then the
whole app checked window by window in Classic and Modern Compact, light and dark).

(1) Sync details panel: one background with readable text in light and dark (before, in dark mode the lower part was
    dark text on a dark background, the close X and "Copy diagnostics" were light grey on almost white).
(2) "Last background check" shows the time of the last check. Before, for 15 minutes after sign-in only quick checks
    ran, and a quick check that found nothing new ended before recording its time, so it said "not yet".
(3) Sizes in GB / MB ("71 GB available"), whole numbers with thousands separators, and no "(s)" plurals in the app's
    own texts: "1 item", "3 items" (a count before the word decides; without a count the plural is used). Quoted
    regulation texts (e.g. "lamp(s)", "placard(s)") are left as written.
(4) Contrast: every text, icon and button measured below 4.5:1 (3:1 for large text, icons and buttons) gets a
    slightly darker (light mode) or lighter (dark mode) colour of the same hue; light text on a coloured button or
    title bar keeps its colour and the background is made slightly darker instead. Rules are generated from the
    1.0.969 scan (audit971) and apply only to the app window: printouts are unchanged.
(5) Buttons look like what they are: "Delete all" looks unavailable until something is chosen; "Edit profile" on an
    inactive company is no longer faded; title-bar Minimize / Maximize are white on the blue bar like Close.
(6) Tolls: amounts with thousands separators ($1,595.09); searching works with or without the comma.
Not changed (by design): the Dashboard Simulator draws warning lamps that are off as dim symbols, like a real
dashboard; clicking one turns it on.
"""
import json, os

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

HERE = os.path.dirname(os.path.abspath(__file__))

CSS_HAND = r"""
/* (1) Sync details: light */
html.v971 .v963-x{color:#4b5563}
html.v971 .v963-chip.g{color:#146b43}
html.v971 .v963-ft{color:#5b6675}
html.v971 .v963-sd .v955-ch span{color:#5f6b7a}
/* (1) Sync details: dark - one background, readable text, visible X, normal buttons */
html.v971 body.v14-dark .v963-sd{background:#1b2433!important;color:#e2e9f2;border-color:#3a4a61!important}
html.v971 body.v14-dark .v963-hd,html.v971 body.v14-dark .v963-ft{background:#222d3f;border-color:#3a4a61}
html.v971 body.v14-dark .v963-hd b{color:#f1f5fa}
html.v971 body.v14-dark .v963-sd .v963-x{color:#d5deea!important;background:transparent!important;border:0!important;box-shadow:none!important}
html.v971 body.v14-dark .v963-sd .v963-x:hover{background:#3a4a61!important;color:#fff!important}
html.v971 body.v14-dark .v963-grp,html.v971 body.v14-dark .v963-sd .v955-c{background:#222d3f;border-color:#3a4a61}
html.v971 body.v14-dark .v963-row{border-bottom-color:#2e3b4f}
html.v971 body.v14-dark .v963-lbl b,html.v971 body.v14-dark .v963-sec{color:#e8eef6}
html.v971 body.v14-dark .v963-lbl span,html.v971 body.v14-dark .v963-sec em,html.v971 body.v14-dark .v963-none,html.v971 body.v14-dark .v963-ft,html.v971 body.v14-dark .v963-sd .v955-ch span{color:#b4c0cf}
html.v971 body.v14-dark .v963-sd .v955-cv,html.v971 body.v14-dark .v963-tt{color:#d3dbe6}
html.v971 body.v14-dark .v963-ref>summary,html.v971 body.v14-dark .v963-tech>summary{color:#cfd9e6}
html.v971 body.v14-dark .v963-chip{background:#2e3b4f;color:#d3dbe6}
html.v971 body.v14-dark .v963-chip.g{background:#163a2b;color:#86dbb0}
html.v971 body.v14-dark .v963-chip.w{background:#3d2e12;color:#f3c472}
html.v971 body.v14-dark .v963-chip.r{background:#42201d;color:#ffa79c}
html.v971 body.v14-dark .v963-chip.b{background:#1c3152;color:#9cc2f7}
html.v971 body.v14-dark .v963-sd .v963-btn,html.v971 body.v14-dark .v963-sd .v955-cb button,html.v971 body.v14-dark .v963-sd .v963-lbl button{background:#2d3c53!important;color:#eef3f9!important;border:1px solid #6a80a0!important;opacity:1!important}
html.v971 body.v14-dark .v963-sd .v963-btn:hover,html.v971 body.v14-dark .v963-sd .v955-cb button:hover,html.v971 body.v14-dark .v963-sd .v963-lbl button:hover{background:#3a4e6d!important}
html.v971 body.v14-dark .v963-sd .v955-cb button[data-how=mine],html.v971 body.v14-dark .v963-sd [data-v962retry]{background:#2f6fd0!important;border-color:#2f6fd0!important;color:#fff!important}
html.v971 body.v14-dark .v963-sd .v955-t th,html.v971 body.v14-dark .v963-sd .v955-t td{color:#e2e9f2;border-color:#3a4a61}
/* (5) buttons that look like what they are */
html.v971 .docdel-go:disabled{opacity:.45!important;cursor:not-allowed!important;filter:grayscale(.5)}
html.v971 .v89-cc.off{opacity:1;border-style:dashed!important}
html.v971 #v65Pop .v811-px,html.v971 #v60Panel .v811-px{background:#d63a33!important}
html.v971 .mdi-title .mdi-title-actions button[data-action=min],html.v971 .mdi-title .mdi-title-actions button[data-action=max]{color:#fff!important}
html.v971 .mdi-child:not(.active) .mdi-title .mdi-title-actions button[data-action=min],html.v971 .mdi-child:not(.active) .mdi-title .mdi-title-actions button[data-action=max]{color:#fff!important}
/* (4) hand-set: Save buttons (gradient), glossary chips with orange / grey, ribbon orange icons */
html.v971 .g2-chip[style*="#d9822b"] b{background:#a85d14!important}
html.v971 .g2-chip[style*="#8a96a6"] b{background:#677385!important}
html.v971 body:not(.v14-dark) .g2-time div[style*="#d9822b"] span{color:#a85d14!important}
html.v971 body:not(.v14-dark) .g2-time div[style*="#8a96a6"] span{color:#647081!important}
html.v971 body:not(.v14-dark) .rb-ico.rb-orange svg{stroke:#b3600f}
html.v971 body:not(.v14-dark) .trn-tile[style*="#f57c00"]{color:#b85c00}
html.v971 body.v14-dark .trn-tile[style*="#546e7a"]{color:#9fb4be}
html.v971 body.v14-dark .trn-tile[style*="#d81b60"]{color:#f0699a}
html.v971 body.v14-dark .trn-tile[style*="#2e7d32"]{color:#6cc070}
html.v971 body.v14-dark .trn-tile[style*="#5e35b1"]{color:#ab8ff0}
/* (4) second round, from the 1.0.971 scan */
html.v971 .v9-editor-actions button[type=submit]{background:linear-gradient(#336fb8,#2c62a6)!important}
html.v971 .v91-hd{background:linear-gradient(135deg,#11492d,#2f8159)!important}
html.v971 .v91-hd .v91-seg{background:rgba(0,0,0,.16)!important}
html.v971 body.v14-dark #docdelBox .dd-cn{color:#24324a!important}
html.v971:not(.v811-in) body.v14-dark #v5CompanyHome button.v46-add{color:#a9cbf5!important}
html.v971 body.v14-dark .v91-tools .v85-cal{color:#cfd9e6!important}
html.v971 .v91-ht small{opacity:1!important}
html.v971 body:not(.v14-dark) .v91-roles label.v91on small{color:#526075!important}
html.v971 body:not(.v14-dark) #ppOv .pp-box .dd-h{background:#4277b3!important}
html.v971 #ppOv .pp-box .pp-fx{background:linear-gradient(#2f69ac,#275995)!important;color:#fff!important}
html.v971 body.v14-dark #ppOv .dd-b>div[style*="#556"]{color:#b4c0cf!important}
html.v971 body:not(.v14-dark) .v82-clean small{opacity:1!important;color:#2b6640!important}
html.v971 .trn-wd .trn-pills button.on{background:#2c6aad!important}
html.v971 .trn-wd .trn-pills button.on small{opacity:1!important;color:#fff!important;background:#1f4f86!important}
html.v971 body:not(.v14-dark) .v92-st.dis>b{color:#4c5a6b!important}
html.v971 body:not(.v14-dark) .v92-st.dis>button{color:#566477!important;opacity:1!important}
html.v971 body.v14-dark .v92-st.dis>b,html.v971 body.v14-dark .v92-st.dis>button{color:#b3c0d0!important;opacity:1!important}
html.v971 body:not(.v14-dark) .v80-out.v80-o-pending{color:#58636f!important}
html.v971 body:not(.v14-dark) .v89-cc.off .v89-cc-t b,html.v971 body:not(.v14-dark) .v89-cc.off .v89-cc-g small{color:#55657a!important}
html.v971 body:not(.v14-dark) .v89-cc.off .v89-cc-g b{color:#4f5660!important}
html.v971 body.v14-dark .v89-cc.off .v89-cc-t b,html.v971 body.v14-dark .v89-cc.off .v89-cc-g small,html.v971 body.v14-dark .v89-cc.off .v89-cc-g b{color:#aebbcb!important}
html.v971 .v89-role.r-Off{color:#8f3a32!important}
html.v971 body.v14-dark .pp-box button.dd-cn{color:#2c5f99!important}
html.v971 body.v14-dark .g2-time div[style*="#c0392b"] span{color:#f08a7f!important}
html.v971 body.v14-dark .g2-time div[style*="#2f7d4f"] span{color:#66c793!important}
html.v971 body.v14-dark .g2-time div[style*="#d9822b"] span{color:#f0a35a!important}
html.v971 body.v14-dark .g2-time div[style*="#8a96a6"] span{color:#b3bdca!important}
html.v971 body.v14-dark .v91-tools .v85-cal svg,html.v971:not(.v811-in) body.v14-dark .v46-add svg,html.v971 body.v14-dark .li-ib svg{filter:brightness(1.75)}
html.v971 body.v14-dark svg[stroke="#9b2c5c"]{stroke:#e07aa8}
html.v971 body.v14-dark .v27-ibtn svg{color:#cfd9e6;fill:#cfd9e6}
html.v971 body.v14-dark .v27-ibtn svg [stroke]:not([stroke=none]),html.v971 body.v14-dark .v27-ibtn svg[stroke]:not([stroke=none]){stroke:#cfd9e6}
html.v971 body.v14-dark #v80Bar .v82-q::before,html.v971 body.v14-dark #v82Bar .v82-q::before,html.v971 body.v14-dark .v98-top button[data-a="gloss"]::before,html.v971 body.v14-dark .v98-top .v98-gq::before{background:#7fb0ee}
"""

JS = r"""
/* ===== V971: readability (contrast, plurals, sizes); see the 1.0.971 notes ===== */
document.documentElement.classList.add('v971');
(function(){const st=document.createElement('style');st.id='v971css';st.textContent=%s;(document.head||document.documentElement).appendChild(st);})();
function v971Size(b){b=+b||0;const mb=b/1048576;if(mb<1024)return Math.round(mb).toLocaleString('en-US')+' MB';const gb=mb/1024;return (gb<10?gb.toFixed(1).replace(/\.0$/,''):Math.round(gb).toLocaleString('en-US'))+' GB';}
/* "(s)" plurals in what the app shows: a count before the word decides; without a count, everyday words take the plural */
const V971_RE=/((?:^|[^\w.,])(\d[\d,]*)(?:\.\d+)?((?:\s+[A-Za-z][\w'\-]*){0,3}?\s+))?([A-Za-z]+)\((s|es)\)/g;
const V971_UI=/^(record|file|item|day|row|invoice|order|work order|truck|unit|trailer|driver|document|month|point|violation|change|conflict|problem|duplicate|line|name|value|setting|window|number|table|label|flag|inspection|match|account|user|company|copy|week|hour|minute|entry|key|page|photo|attachment|time|car)$/i;
function v971Fix(t,prevNum){if(t.indexOf('(s)')<0&&t.indexOf('(es)')<0)return t;
 return t.replace(V971_RE,(all,pre,num,mid,word,suf,off)=>{let n=num!=null?Number(String(num).replace(/,/g,'')):null;
  if(n==null&&prevNum!=null&&/^\s*(?:[A-Za-z][\w'\-]*\s+){0,3}$/.test(t.slice(0,off)))n=prevNum;
  if(n==null&&!V971_UI.test(word))return all;
  return (pre||'')+(n===1?word:word+suf);});}
const V971_SKIP=/^(SCRIPT|STYLE|TEXTAREA|INPUT|SELECT|OPTION|CODE|PRE)$/;
function v971PrevNum(node){let p=node.previousSibling;while(p&&p.nodeType===3&&!p.nodeValue.trim())p=p.previousSibling;if(!p)return null;const s=(p.textContent||'').trim();return /^\d[\d,]*$/.test(s)?Number(s.replace(/,/g,'')):null;}
function v971Walk(root){try{if(!root)return;
 if(root.nodeType===3){const v=root.nodeValue;if(v&&(v.indexOf('(s)')>=0||v.indexOf('(es)')>=0)){const p=root.parentNode;if(p&&p.nodeType===1&&(V971_SKIP.test(p.tagName)||p.isContentEditable||p.closest('.g2,.v82-gl,[data-v971keep]')))return;const nv=v971Fix(v,v971PrevNum(root));if(nv!==v)root.nodeValue=nv;}return;}
 if(root.nodeType!==1||V971_SKIP.test(root.tagName))return;
 if(root.title&&root.title.indexOf('(s)')>=0)root.title=v971Fix(root.title,null);
 const tc=root.textContent;if((!tc||(tc.indexOf('(s)')<0&&tc.indexOf('(es)')<0))&&!root.querySelector('[title*="(s)"]'))return;
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT);let n;const L=[];
 while((n=w.nextNode()))L.push(n);
 for(const x of L){if(x.nodeType===1){if(x.title&&x.title.indexOf('(s)')>=0)x.title=v971Fix(x.title,null);continue;}v971Walk(x);}
}catch(e){}}
/* (7) a CLOSED window opens fresh: its search text, chosen / highlighted rows and filters go back to how the window
   first opened in this session. Kept: column widths, order and visibility, sort order, window size and position, look
   and theme. Minimize is not close. Edit windows opened from a list are separate windows and are not touched. */
const V971F={snap:{},KEEP:/^(hid|bar|sk|sd|sort|sortKey|sortDir|cols?|colW|w|width|eye|mex|minW|busy|drag|anim|fresh|msg|err|dlg|key|_st)$/};
const V971LI=['sf','tab','lessor','cur','dq','hq','df','st','hl','it','iq','sel'];
const V971LG={get f(){return v59Filter;},set f(v){v59Filter=v;},get w(){return v59When;},set w(v){v59When=v;},get s(){return v59Scope;},set s(v){v59Scope=v;},get k(){return v59SelKey;},set k(v){v59SelKey=v;},get c(){return v59ConfSelKey;},set c(v){v59ConfSelKey=v;}};
const V971WO={get t(){return v10WOType;},set t(v){v10WOType=v;},get f(){return v8WOFilter;},set f(v){v8WOFilter=v;}};
function v971Stores(k){try{
 if(k==='workorders')return [[V971WO,['t','f']]];
 if(k==='claims')return [[v8CasePick,['claims']]];
 if(k==='mgmt_logs')return [[V971LG,['f','w','s','k','c']]];
 if(/^(locationslist|vendorslist)$/.test(k))return [[v5AuxChoice,[k]]];
 if(k==='citations')return [[V80,['filter','search','sel']]];
 if(k==='inspections')return [[V82,['filter','search','sel']]];
 if(k==='hr')return [[V87,['filter','search','sel','type']]];
 if(/^(listtrucks|listtrailers|trucks|trailers)$/.test(k))return [[v5Filters,[k]],[v5Search,[k]],[v5Choice,[k]]];
 if(k==='fleetdb')return [[S92,['q','st','sel']]];
 if(k==='pti')return [[S92,['pq','pf','pk','pw','sel']]];
 if(k==='chains')return [[S92,['cq','cf','cs','sel']]];
 if(k==='readyunits')return [[S92,['rq','sel']]];
 if((k==='leaseinv'||k==='leasedisp')&&window.LI)return [[LI.key===k?LI:(LI._st&&LI._st[k]),V971LI]];
 if(k==='invreports'&&window.LI&&LI.ir)return [[LI.ir,null]];
 if(k==='tollreports'&&window.LI&&LI.tr)return [[LI.tr,null]];
 if(typeof v31S!=='undefined'&&v31S[k])return [[v31S[k],null]];
}catch(e){}return [];}
const v971Copy=v=>v===undefined?{u:1}:{v:JSON.parse(JSON.stringify(v))};
function v971Snap(k){if(V971F.snap[k])return;const out=[];v971Stores(k).forEach(([o,f],i)=>{if(!o)return;const m={};(f||Object.keys(o)).forEach(n=>{if(!f&&V971F.KEEP.test(n))return;if(typeof o[n]==='function')return;try{m[n]=v971Copy(o[n]);}catch(e){}});out[i]={f:!!f,m};});V971F.snap[k]=out;}
function v971Reset(k,colls){try{const sn=V971F.snap[k];
 if(sn)v971Stores(k).forEach(([o,f],i)=>{const x=sn[i];if(!o||!x)return;
  if(!f)Object.keys(o).forEach(n=>{if(!(n in x.m)&&!V971F.KEEP.test(n)&&typeof o[n]!=='function')delete o[n];});   /* added after the window first opened (e.g. its search text) */
  Object.keys(x.m).forEach(n=>{const c=x.m[n];if(c.u)delete o[n];else o[n]=JSON.parse(JSON.stringify(c.v));});});
 if(k==='tolls'&&window.TOLL&&TOLL.q)try{TOLL.q('');}catch(e){}
 if(k==='claims'&&typeof selected!=='undefined')selected.cases='';
 if(k==='workorders'&&sn)try{const e=woVisible().find(w=>v9WoUnitType(w)===v10WOType&&(v8WOFilter==='All'||(v8WOFilter==='Completed'?w.status==='Completed':w.status!=='Completed')));selected.workorders=e?.id||'';}catch(e){}
 if(colls&&typeof selected!=='undefined')colls.forEach(c=>{selected[c]='';});
}catch(e){}}
/* window size and position are kept per user when a list window is closed and opened again (not when it was maximized) */
const V971G={k:()=>'pcs.v971geo.'+(typeof activeUser!=='undefined'&&activeUser?activeUser:''),
 all(){try{return JSON.parse(localStorage.getItem(this.k())||'{}')||{};}catch(e){return {};}},
 put(key,r){try{const a=this.all();if(r)a[key]=r;else delete a[key];localStorage.setItem(this.k(),JSON.stringify(a));}catch(e){}}};
function v971GeoApply(w){try{if(!w||w.kind!=='module'||(typeof v23Mobile==='function'&&v23Mobile()))return;const g=V971G.all()[w.key];if(!g)return;const d=mdiDesktop();const bx=Math.max(0,w.el.offsetWidth-(parseFloat(w.el.style.width)||w.el.offsetWidth)),by=Math.max(0,w.el.offsetHeight-(parseFloat(w.el.style.height)||w.el.offsetHeight));const W=d.clientWidth-bx,H=d.clientHeight-by;
 const width=Math.max(315,Math.min(g.width,W)),height=Math.max(205,Math.min(g.height,H));
 mdiSetRect(w,{left:Math.max(0,Math.min(g.left,W-width)),top:Math.max(0,Math.min(g.top,H-height)),width,height});}catch(e){}}
{const oo=mdiOpen;mdiOpen=function(m){const had=mdiWindows.has(m);const r=oo.apply(this,arguments);try{if(!had&&mdiWindows.has(m)){v971GeoApply(mdiWindows.get(m));v971Snap(m);}}catch(e){}return r;};}
{const oc=mdiTryClose;mdiTryClose=function(key){const w=mdiWindows.get(key);let colls=null;const g=w?(()=>{const r=mdiRect(w);const sw=parseFloat(w.el.style.width),sh=parseFloat(w.el.style.height);if(sw>0)r.width=sw;if(sh>0)r.height=sh;return r;})():null;
 try{if(w&&w.el){colls=new Set();w.el.querySelectorAll('[onclick*="TMS.pick("]').forEach(e=>{const m=/TMS\.pick\('([^']+)'/.exec(e.getAttribute('onclick')||'');if(m)colls.add(m[1]);});}}catch(e){}
 const r=oc.apply(this,arguments);try{if(w&&!mdiWindows.has(key)){v971Reset(key,colls);if(g&&!w.maximized&&!w.minimized&&w.kind==='module'&&!(typeof v23Mobile==='function'&&v23Mobile())&&g.width>=200&&g.height>=150)V971G.put(key,g);}}catch(e){}return r;};}
{const Q=new Set();let T=0;const run=()=>{T=0;const a=[...Q];Q.clear();for(const n of a)if(n.isConnected!==false)v971Walk(n);};
 const mo=new MutationObserver(ms=>{for(const m of ms){if(m.type==='characterData')Q.add(m.target);else for(const n of m.addedNodes)Q.add(n);}if(!T)T=setTimeout(run,0);});
 const go=()=>{try{mo.observe(document.body,{childList:true,subtree:true,characterData:true});v971Walk(document.body);}catch(e){}};
 if(document.body)go();else document.addEventListener('DOMContentLoaded',go);}
"""


def patch(s):
    css = open(os.path.join(HERE, 'v971_contrast.css'), encoding='utf-8').read() + '\n' + CSS_HAND   # hand rules last: they win
    s = rep(s, "/* what the Google Sheet brings in: alternate names become the truck number;",
               (JS % json.dumps(css)) + "/* what the Google Sheet brings in: alternate names become the truck number;")
    # (2) a quick check that finds nothing new is still a completed check
    s = rep(s, "if(!want.length)return;", "if(!want.length){st.okAt=Date.now();return;}")
    # (3) storage in GB / MB
    s = rep(s, "el.textContent=Math.round((e.usage||0)/1048576)+' MB used of about '+Math.round(e.quota/1048576)+' MB available to the app.'",
               "el.textContent=v971Size(e.usage)+' used of about '+v971Size(e.quota)+' available to the app.'")
    # (6) Tolls amounts with thousands separators; search matches both forms
    s = rep(s, "const n2=v=>(Math.round((+v||0)*100)/100).toFixed(2);",
               "const n2r=v=>(Math.round((+v||0)*100)/100).toFixed(2),n2=v=>(Math.round((+v||0)*100)/100).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});")
    s = rep(s, "if(q)r=r.filter(x=>[x.dev,x.equip,n2(x.svc),n2(x.ptc),n2(x.tag),n2(x.toll),n2(x.total)].join(' ')",
               "if(q)r=r.filter(x=>[x.dev,x.equip,n2(x.svc),n2(x.ptc),n2(x.tag),n2(x.toll),n2(x.total),n2r(x.svc),n2r(x.ptc),n2r(x.tag),n2r(x.toll),n2r(x.total)].join(' ')")
    assert s.count('V971: readability') == 1
    return s
