"""1.0.974 (part 2) - coloured note day headers, the pinned dispute subject, date-only entries, readable "NO VIOLATION".

- Every notes log (Citations, Inspections, Invoice disputes, Work orders): the "Update mm/dd/yyyy" day headers alternate
  green and purple (light and dark mode), as in the owner's mockup.
- Invoice disputes: a dispute's subject ("DISPUTE | Unit# ... | Invoice# ...", field `subj`) is pinned at the top of its
  note pop-up.
- An entry saved with a date only (`nt`, from the one-time conversion of hand-typed notes) shows no time.
- Citations: a note that already starts with "-" is not given a second dash.
- Inspections list: on the highlighted row, "NO VIOLATION" and its 0 points are white (they were dark green on blue).
"""
import json

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

CSS = r"""
html body .v80-nh.v975-a,html body .v80-nh.v975-b{border:0!important;border-radius:6px!important;padding:6px 0!important;margin:12px 0 6px!important;font-weight:600!important}
html body .v80-nh.v975-a{background:#e2f6ee!important;color:#1d6b4b!important;box-shadow:inset 0 -2px 0 #2fa874,inset 0 2px 0 #2fa874!important}
html body .v80-nh.v975-b{background:#ecebfc!important;color:#43389e!important;box-shadow:inset 0 -2px 0 #6d5fd3,inset 0 2px 0 #6d5fd3!important}
html body .v80-nh.v975-a::before,html body .v80-nh.v975-a::after,html body .v80-nh.v975-b::before,html body .v80-nh.v975-b::after{display:none!important}
html body .v80-nh.v975-a span,html body .v80-nh.v975-b span{background:transparent!important;color:inherit!important}
html body .v80-nh.v975-a .v80-nhe,html body .v80-nh.v975-b .v80-nhe{color:inherit!important}
html body.v14-dark .v80-nh.v975-a{background:#173a2d!important;color:#9fe3c2!important;box-shadow:inset 0 -2px 0 #2f9e6e,inset 0 2px 0 #2f9e6e!important}
html body.v14-dark .v80-nh.v975-b{background:#27234a!important;color:#c9c2ff!important;box-shadow:inset 0 -2px 0 #7d70e0,inset 0 2px 0 #7d70e0!important}
.v975-subj{position:sticky;top:0;z-index:2;display:flex;gap:8px;align-items:baseline;margin:0 0 8px;padding:7px 10px;border:1px solid #cdd8e6;border-left:4px solid #2f6db5;border-radius:6px;background:#f4f8fd;font-weight:600;font-size:12.5px;color:#1f2a37;overflow-wrap:anywhere}
.v975-subj small{flex:0 0 auto;font-size:10.5px;font-weight:600;color:#2f6db5;text-transform:uppercase;letter-spacing:.04em}
body.v14-dark .v975-subj{background:#16263d;border-color:#36506f;border-left-color:#5b9be6;color:#e3ebf6}
body.v14-dark .v975-subj small{color:#8cc0ff}
html body .v82-t tbody tr.v80-sel div.v82-vi.nv > b,html body .v82-t tbody tr.v80-sel div.v82-vi.nv > span.v82-pt,html body .v82-t tbody tr.v80-sel td.v82-pts,html body .v82-t tbody tr.v80-sel td.v82-pts *{color:#fff!important}
"""

def patch(s):
    # alternating header colours: a day counter in both note renderers
    s = rep(s, "let last='',h='';", "let last='',h='',dk=0;", 2)
    s = rep(s, '<div class="v80-nh"><span>Update ${esc(day)}</span>', '<div class="v80-nh ${dk++%2?\'v975-b\':\'v975-a\'}"><span>Update ${esc(day)}</span>', 2)
    # date-only entries have no time
    s = rep(s, "const tm=ok?p2(hh)+':'+p2(t.getMinutes())+' '+ap:'';", "const tm=ok&&!n.nt?p2(hh)+':'+p2(t.getMinutes())+' '+ap:'';", 2)
    # Citations: no second dash
    s = rep(s, '<span class="v30-x v80-dash">${esc(n.text)}</span>', '<span class="v30-x${/^\\s*[-–—•]/.test(n.text||\'\')?\'\':\' v80-dash\'}">${esc(n.text)}</span>')
    # Disputes: the pinned subject
    s = rep(s, "function dispNoteBody(d){const ns=v972Sort((d.notes||[]).slice());if(!ns.length)return V974E;",
               "function dispNoteBody(d){const sj=d&&d.subj?'<div class=\"v975-subj\"><small>Subject</small><span>'+esc(d.subj)+'</span></div>':'';const ns=v972Sort((d.notes||[]).slice());if(!ns.length)return sj+V974E;")
    s = rep(s, "dispNoteIc('pcs-delete')}</button></span></div>`;}\n return h;}", "dispNoteIc('pcs-delete')}</button></span></div>`;}\n return sj+h;}")
    # Work orders: the same colours
    s = rep(s, "function v974WoGroup(log){let last='';", "function v974WoGroup(log){let last='',dk=0;")
    s = rep(s, "h.className='v80-nh v974-wnh';", "h.className='v80-nh v974-wnh '+(dk++%2?'v975-b':'v975-a');")
    i = s.index('/* ---------- V927 / V937: Estimates window')
    js = "\n/* V975N */\n(function(){const st=document.createElement('style');st.id='v975nCss';st.textContent=" + json.dumps(CSS) + ";document.head.appendChild(st);})();\n"
    assert s.count('V975N') == 0
    return s[:i] + js + s[i:]
