"""1.0.973 - Text and icons stay inside their cells, on top of p19 (owner's report, Citations list, 1.0.969).

(1) Citations, Court column: the court, pin, phone and person marks were emoji characters typed in front of the text.
    Their size depends on the computer's emoji font (Windows draws them wider than the space the text layout gives
    them), so the pin could be drawn over the first letters of the address and a line over the line above. They are
    now small drawn icons of a fixed size, each in its own box next to the text with a gap; long text wraps under
    itself, never under the icon.
(2) Citations, Court Date column: "Hearing: 12/02/2026" was kept on one line whatever the column width, so it could run
    into the Court column. It now wraps between "Hearing:" and the date when the column is narrow (the date itself is
    never split); the row grows to fit. The same for "Trial:".
"""
import json

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

SVG = {
 'court': '<svg class="v973-i v973-ic-court" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.5 1.5 4.6v1.4h13V4.6z" fill="currentColor"/><path d="M3 7h1.6v5H3zm3.2 0h1.6v5H6.2zm3.2 0h1.6v5H9.4zm3.2 0h-1.6v5h1.6z" fill="currentColor"/><path d="M1.5 12.8h13V14.5h-13z" fill="currentColor"/></svg>',
 'pin': '<svg class="v973-i v973-ic-pin" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.2a4.6 4.6 0 0 0-4.6 4.6c0 3.4 4.6 8.9 4.6 8.9s4.6-5.5 4.6-8.9A4.6 4.6 0 0 0 8 1.2z" fill="currentColor"/><circle cx="8" cy="5.8" r="1.8" fill="#fff"/></svg>',
 'phone': '<svg class="v973-i v973-ic-phone" viewBox="0 0 16 16" aria-hidden="true"><path d="M4.3 1.6 6.5 4c.4.4.4 1 0 1.4L5.4 6.6a8.4 8.4 0 0 0 4 4l1.2-1.1c.4-.4 1-.4 1.4 0l2.4 2.2c.4.4.4 1 0 1.4l-1.2 1.2c-.8.8-2 1-3 .5A14.6 14.6 0 0 1 1.2 5.8c-.5-1-.3-2.2.5-3l1.2-1.2c.4-.4 1-.4 1.4 0z" fill="currentColor"/></svg>',
 'person': '<svg class="v973-i v973-ic-person" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="4.8" r="3.1" fill="currentColor"/><path d="M1.8 14.6c.4-3.2 3-5.2 6.2-5.2s5.8 2 6.2 5.2z" fill="currentColor"/></svg>',
}

CSS = r"""
.v80-court .v973-l{display:flex;align-items:flex-start;gap:4px}
.v80-court .v973-l>.v973-i{flex:0 0 12px;width:12px;height:12px;margin-top:2px}
.v80-court .v973-l>.v973-t{flex:1 1 auto;min-width:0;overflow-wrap:anywhere}
.v80-court .v973-ic-court{color:#4b5563}.v80-court .v973-ic-pin{color:#d93025}.v80-court .v973-ic-phone{color:#c2410c}.v80-court .v973-ic-person{color:#5b6b80}
body.v14-dark .v80-court .v973-ic-court{color:#c3cede}body.v14-dark .v80-court .v973-ic-pin{color:#ff8a80}body.v14-dark .v80-court .v973-ic-phone{color:#ffb074}body.v14-dark .v80-court .v973-ic-person{color:#aab7c8}
body.v14-dark .v80-court .v973-ic-pin circle{fill:#1b2638}
.v80-t td.v80-cd{white-space:normal!important}
.v80-t td.v80-cd::before{white-space:nowrap}
.v80-t td.v80-cd .v973-nw{white-space:nowrap}
#tmsPrintSheet .v80-court .v973-l>.v973-i{flex-basis:10px;width:10px;height:10px}
"""

CLAMP = r"""
 /* (3) a window's title bar always stays inside the work area */
 let q=0;const fix=()=>{q=0;const d=document.getElementById('mdiDesktop');if(!d)return;const H=d.clientHeight;
  d.querySelectorAll(':scope>.mdi-child').forEach(el=>{if(el.classList.contains('v973-ghost'))return;let w=null;try{w=mdiWindows.get(el.dataset.mdiKey);}catch(e){}if(w&&(w.maximized||w.minimized))return;
   const t=parseFloat(el.style.top);if(!isNaN(t)&&t<0){el.style.top='0px';if(H>200&&el.offsetHeight>H)el.style.height=H+'px';}});};
 const go=()=>{if(!q)q=requestAnimationFrame(fix);};
 const watch=()=>{const d=document.getElementById('mdiDesktop');if(!d)return setTimeout(watch,500);new MutationObserver(go).observe(d,{subtree:true,childList:true,attributes:true,attributeFilter:['style']});addEventListener('resize',go);go();};
 watch();
"""

def patch(s):
    L = lambda ic, inner, cls='': "'<div class=\"v973-l" + cls + "\">" + SVG[ic] + "<span class=\"v973-t\">'+" + inner + "+'</span></div>'"
    s = rep(s, "`<div class=\"v80-court\">${c.court?'<b>🏛️ '+esc(c.court)+'</b>':''}${hear?'<div>'+esc(hear)+'</div>':''}${c.courtAddr?'<div>📍'+esc(c.courtAddr)+'</div>':''}${c.courtPhone?'<div>📞'+esc(c.courtPhone)+'</div>':''}${c.courtContact?'<div>👤'+esc(c.courtContact)+'</div>':''}</div>`",
               "`<div class=\"v80-court\">${c.court?" + L('court', "'<b>'+esc(c.court)+'</b>'", ' v973-cn') + ":''}${hear?'<div>'+esc(hear)+'</div>':''}${c.courtAddr?" + L('pin', 'esc(c.courtAddr)') + ":''}${c.courtPhone?" + L('phone', 'esc(c.courtPhone)') + ":''}${c.courtContact?" + L('person', 'esc(c.courtContact)') + ":''}</div>`")
    s = rep(s, ">${c.courtDate?esc(v80D4(c.courtDate)):''}</td><td>${court}</td>",
               ">${c.courtDate?'<span class=\"v973-nw\">'+esc(v80D4(c.courtDate))+'</span>':''}</td><td>${court}</td>")
    i = s.index('/* ---------- V927 / V937: Estimates window')
    js = "\n/* V973L: text and icons stay inside their cells */\n(function(){const st=document.createElement('style');st.id='v973lCss';st.textContent=" + json.dumps(CSS) + ";document.head.appendChild(st);" + CLAMP + "})();\n"
    assert s.count('V973L:') == 0
    return s[:i] + js + s[i:]
