"""1.0.967 - Stage E (Modern Compact look), on top of 1.0.966.

Settings (gear) > Theme > Classic design gets a "Look" choice: Classic (default, unchanged) or Modern Compact.
The choice is saved per user like every other theme setting (this browser and the company data, so it follows the
user to another computer). Nobody's look changes unless they choose it; "Reset to defaults" goes back to Classic.

Modern Compact = the existing Compact density + a modern finish: 6 px rounded buttons and fields with a focus ring,
light table headers, row lines without the vertical grid, row hover, quieter section titles, rounded windows with a
soft shadow, thin scrollbars. Fonts, font sizes, window layout and every button stay the same (no text gets wider).
Screen only: the new rules are inside @media screen, and while the page is being printed (Print buttons, Ctrl+P) the
look steps aside (it borrows the Compact density classes, whose rules also apply to print), so printing and print
previews are exactly as in Classic.
Colours only in light mode; dark mode keeps its own colours (only the shapes and spacing change there).
The Minimal design is not affected. No effects or seasonal modes are switched on by it.

Also (found by these tests, same on 965/966): a window that reached past the edge of the desktop grew by 2 px on
every browser resize (and on Compact/Look changes, which send one); it now keeps its size.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

CSS = r"""@media screen{
html.v967-mc .mdi-child{border-radius:10px!important;box-shadow:0 10px 28px rgba(16,38,66,.20),0 1px 3px rgba(16,38,66,.12)!important}
html.v967-mc .mdi-title{min-height:0!important;height:27px!important}
html.v967-mc .mdi-title-text{font-weight:600!important;letter-spacing:.01em}
html.v967-mc .mdi-content :is(.v5-commandbar,.dept-toolbar,.dept-searchbar){padding-top:3px!important;padding-bottom:3px!important;min-height:0!important;gap:6px}
html.v967-mc .mdi-content :is(.v5-ctrl,.v27-ibtn,.v30-cbi){border-radius:6px!important}
html.v967-mc .mdi-content .dept-button{border-radius:6px!important;padding:3px 10px!important}
html.v967-mc .mdi-content :is(input[type=text],input[type=search],input[type=number],input[type=date],input:not([type]),select,textarea,.dept-input,.dept-select){border-radius:6px!important}
html.v967-mc .mdi-content :is(input[type=text],input[type=search],input[type=number],input[type=date],input:not([type]),select,.dept-input,.dept-select):focus{outline:none!important;box-shadow:0 0 0 3px rgba(56,140,220,.28)!important}
html.v967-mc .mdi-content table th{padding-top:4px!important;padding-bottom:4px!important;font-weight:600!important}
html.v967-mc .mdi-content table td{padding-top:2px!important;padding-bottom:2px!important}
html.v967-mc .mdi-content :is(.dept-section,.ref-section-title){letter-spacing:.06em}
html.v967-mc ::-webkit-scrollbar{width:10px;height:10px}
html.v967-mc ::-webkit-scrollbar-thumb{background:rgba(120,135,155,.45);border-radius:6px;border:2px solid transparent;background-clip:padding-box}
html.v967-mc ::-webkit-scrollbar-thumb:hover{background:rgba(90,105,125,.65);background-clip:padding-box;border:2px solid transparent}
html.v967-mc ::-webkit-scrollbar-track{background:transparent}
html.v967-mc body:not(.v14-dark) .mdi-child{border-color:#b9c6d6!important}
html.v967-mc body:not(.v14-dark) .mdi-content :is(.v5-commandbar,.dept-toolbar,.dept-searchbar){background:#f7f9fb!important;border-bottom:1px solid #e2e7ee!important}
html.v967-mc body:not(.v14-dark) .mdi-content .dept-button{background:#fff!important;border:1px solid #cfd7e1!important;box-shadow:0 1px 1px rgba(16,38,66,.05)}
html.v967-mc body:not(.v14-dark) .mdi-content .dept-button:hover:not(:disabled){background:#eef4fb!important;border-color:#a9bdd4!important}
html.v967-mc body:not(.v14-dark) .mdi-content :is(input[type=text],input[type=search],input[type=number],input[type=date],input:not([type]),select,textarea,.dept-input,.dept-select){border:1px solid #c9d2dd!important;background-color:#fff!important}
html.v967-mc body:not(.v14-dark) .mdi-content :is(input,select,textarea,.dept-input,.dept-select):focus{border-color:#5b95d6!important}
html.v967-mc body:not(.v14-dark) .mdi-content table th{background:#f2f5f9!important;color:#3c4a5c!important;border-color:#dfe5ec!important}
html.v967-mc body:not(.v14-dark) .mdi-content table td{border-left-color:transparent!important;border-right-color:transparent!important;border-bottom-color:#edf0f4!important}
html.v967-mc body:not(.v14-dark) .mdi-content table tbody tr:not(.sel):not(.ref-sel):not(.selected):not(.selected-row):not(.li-sel):not(.v114-ms):not(.v80-sel):not(.v92-rsel):not([aria-selected="true"]):hover>td{background-color:#eef5fd!important}
html.v967-mc body:not(.v14-dark) .mdi-content :is(.dept-section,.ref-section-title){color:#5a6778!important;background:#f5f7fa!important;border-bottom:1px solid #e3e8ee!important}
}"""

JS = r"""
/* ===== V967 (Stage E): Modern Compact look (screen only) ===== */
try{if(!document.getElementById('v967mc')){const st=document.createElement('style');st.id='v967mc';st.textContent=%s;document.head.appendChild(st);}}catch(e){}
/* printing: Modern Compact borrows the Compact density classes, whose rules are not screen-only, so while the page is
   being printed (window.print or Ctrl+P) the look steps aside and the page prints exactly as in Classic */
try{if(!window.__v967pr){window.__v967pr=1;let rm=null;const H=document.documentElement;
 window.addEventListener('beforeprint',()=>{if(rm||!H.classList.contains('v967-mc'))return;rm=['v967-mc'];if(H.dataset.v967own!=='1')rm.push('v811-compact');rm.forEach(c=>H.classList.remove(c));});
 window.addEventListener('afterprint',()=>{if(!rm)return;const r=rm;rm=null;r.forEach(c=>H.classList.add(c));});}}catch(e){}
"""


def patch(s):
    s = rep(s, "const DEF={design:'classic',appearance:'light',accent:'#38b2f8',speed:1,radius:14,frosted:true,compact:false,mag:true,autohide:false,cAccent:'',cRadius:0};",
               "const DEF={design:'classic',appearance:'light',accent:'#38b2f8',speed:1,radius:14,frosted:true,compact:false,mag:true,autohide:false,cAccent:'',cRadius:0,look:'classic'};")
    s = rep(s, "H.classList.remove('v811-nofrost');H.classList.toggle('v811-compact',!!P.compact);",
               "H.classList.remove('v811-nofrost');const v967mc=P.design==='classic'&&P.look==='mc';H.classList.toggle('v811-compact',!!P.compact||v967mc);H.classList.toggle('v967-mc',v967mc);H.dataset.v967own=P.compact?'1':'';")
    s = rep(s, " function themeHtml(){",
               " const lookSeg=()=>'<div class=\"v811-l\">Look</div><div class=\"v811-seg\" data-g=\"look\">'+[['classic','Classic'],['mc','Modern Compact']].map(([v,l])=>'<button type=\"button\" data-v=\"'+v+'\" class=\"'+((P.look||'classic')===v?'on':'')+'\">'+l+'</button>').join('')+'</div>';\n function themeHtml(){")
    s = rep(s, "if(P.design==='classic')return '<div class=\"v811-sec\">'+head+des+apSeg()+",
               "if(P.design==='classic')return '<div class=\"v811-sec\">'+head+des+apSeg()+lookSeg()+")
    s = rep(s, "if(P.design==='classic')Object.assign(P,{cAccent:DEF.cAccent,cRadius:DEF.cRadius,speed:DEF.speed,compact:DEF.compact});",
               "if(P.design==='classic')Object.assign(P,{cAccent:DEF.cAccent,cRadius:DEF.cRadius,speed:DEF.speed,compact:DEF.compact,look:DEF.look});")
    s = rep(s, "if(k==='autohide'||k==='compact')setTimeout(()=>{try{window.dispatchEvent(new Event('resize'));}catch(e){}},320);}",
               "if(k==='autohide'||k==='compact'||k==='look')setTimeout(()=>{try{window.dispatchEvent(new Event('resize'));}catch(e){}},320);}\n window.TMSLOOK={set:v=>setPref('look',v==='mc'?'mc':'classic'),get:()=>(P.design==='classic'&&P.look==='mc')?'mc':'classic'};")
    # found by the E tests (same on 965/966): mdiRect measures the window WITH its border, mdiSetRect sets the size
    # WITHOUT it, so every browser resize that pulls a window back inside the desktop made it 2 px bigger
    s = rep(s, "if(Math.abs(width-cur.width)>1||Math.abs(height-cur.height)>1||Math.abs(left-cur.left)>1||Math.abs(top-cur.top)>1)mdiSetRect(w,{left,top,width,height});});}",
               "if(Math.abs(width-cur.width)>1||Math.abs(height-cur.height)>1||Math.abs(left-cur.left)>1||Math.abs(top-cur.top)>1){let bx=0,by=0;try{const cs=getComputedStyle(w.el);if(cs.boxSizing!=='border-box'){bx=w.el.offsetWidth-(parseFloat(w.el.style.width)||w.el.offsetWidth);by=w.el.offsetHeight-(parseFloat(w.el.style.height)||w.el.offsetHeight);if(!(bx>=0&&bx<12))bx=0;if(!(by>=0&&by<12))by=0;}}catch(e){}mdiSetRect(w,{left,top,width:width-bx,height:height-by});}});}")
    import json
    s = rep(s, "const DEF={design:'classic',appearance:'light'", (JS % json.dumps(CSS)) + "const DEF={design:'classic',appearance:'light'")
    return s
