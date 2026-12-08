"""1.0.974 - Invoice picker list (Invoices window, "Invoice:" at the bottom right), on top of p21.

- The list's top row: the search box, then a pencil (Edit or delete invoice: the same "Edit invoices" dialog as the
  old bottom pencil, same code and questions, with the highlighted invoice already ticked) and a red X (Close: closes
  the list, the selected invoice stays). Both as high as the search box, with tooltips. The pencil shows only where
  invoices can be edited (not in a view-only window), the same rule as the old pencil.
- The pencil at the bottom right of the window is gone.
- Esc closes the list first (the 1.0.973 Esc order did deselect rows before the list had its turn), then the window
  as before. Clicking outside closes it; it always opens with an empty search box.
"""
import json

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

PEN = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4"/></svg>'
XX = '<svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path d="M3.5 3.5l9 9m0-9l-9 9" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" fill="none"/></svg>'

CSS = r"""
.li-im.li-im-in{position:absolute;z-index:9001}
.li-imtop{display:flex;align-items:center;gap:6px;margin:0 0 5px}
.li-imtop .li-imq{flex:1 1 auto;min-width:0;height:30px!important;margin:0!important}
.li-imed,.li-imx{flex:0 0 30px;width:30px;height:30px;box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;padding:0;margin:0;border-radius:6px;cursor:pointer}
.li-imed{border:1px solid #b9c4d2;background:#fff;color:#2f6db5}.li-imed:hover{background:#eaf1fa;border-color:#2f6db5}
.li-imx{border:1px solid #d43c3c;background:#e04848;color:#fff}.li-imx:hover{background:#c73636}
.li-imed:focus-visible,.li-imx:focus-visible{outline:2px solid #2f6db5;outline-offset:1px}
body.v14-dark .li-imed{background:#1b2f4b;border-color:#3d5679;color:#8cc0ff}body.v14-dark .li-imed:hover{background:#22385a}
body.v14-dark .li-imx{background:#d54545;border-color:#d54545}
.est-host .srch .res .rtop{position:sticky;top:-4px;z-index:1;display:flex;align-items:center;justify-content:space-between;gap:6px;margin:-4px -4px 4px;padding:4px 4px 4px 9px;background:var(--pan);border-bottom:1px solid var(--ln);color:var(--mut);font-size:11.5px}
.est-host .srch .res .rx{flex:0 0 26px;width:26px;height:26px;box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;padding:0;margin:0;border:1px solid #d43c3c;border-radius:6px;background:#e04848;color:#fff;cursor:pointer}
.est-host .srch .res .rx:hover{background:#c73636}
"""

def patch(s):
    # the list's top row
    s = rep(s, "o.innerHTML='<input class=\"li-imq\" placeholder=\"Search invoices\" autocomplete=\"off\"><div class=\"li-iml\">",
               "o.innerHTML='<div class=\"li-imtop\"><input class=\"li-imq\" placeholder=\"Search invoices\" aria-label=\"Search invoices\" autocomplete=\"off\">'+(btn.closest('.v110-ro')?'':'<button type=\"button\" class=\"li-imed\" title=\"Edit or delete invoice\" aria-label=\"Edit or delete invoice\">" + PEN.replace("'", "\\'") + "</button>')+'<button type=\"button\" class=\"li-imx\" title=\"Close\" aria-label=\"Close\">" + XX.replace("'", "\\'") + "</button></div><div class=\"li-iml\">")
    s = rep(s, "  q.oninput=()=>{const v=q.value.toLowerCase().trim();let n=0;o.querySelectorAll('.li-imi')",
               "  o.querySelector('.li-imx').onclick=e=>{e.stopPropagation();cl();};\n"
               "  {const ed=o.querySelector('.li-imed');if(ed)ed.onclick=e=>{e.stopPropagation();const on=o.querySelector('.li-imi.on');const id=on&&on.dataset.id!==ALLK?on.dataset.id:'';cl();LI.mg();"
               "if(id)setTimeout(()=>{const i=[...document.querySelectorAll('#liMgL input[type=checkbox]')].find(x=>x.value===id);if(i){i.checked=true;LI.mgTog();const r=i.closest('.li-mgr')||i;try{r.scrollIntoView({block:'nearest'});}catch(_){}}},60);};}\n"
               "  q.oninput=()=>{const v=q.value.toLowerCase().trim();let n=0;o.querySelectorAll('.li-imi')")
    # the old pencil at the bottom right goes
    s = rep(s, "<button type=\"button\" class=\"li-ib li-edb\" title=\"Edit / delete invoices\" aria-label=\"Edit invoices\" onclick=\"LI.mg()\"><svg viewBox=\"0 0 24 24\" width=\"17\" height=\"17\" fill=\"none\" stroke=\"#2f6db5\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4\"/></svg></button></div>`;LI._tot={};",
               "</div>`;LI._tot={};")
    # Estimates "Search invoice types" list: the same red X at the top (Esc and clicking outside already close it and clear the search)
    s = rep(s, "      sRes.hidden = false;\n    }\n",
               "      sRes.insertAdjacentHTML('afterbegin', '<div class=\"rtop\"><span>Invoice types</span><button type=\"button\" class=\"rx\" title=\"Close\" aria-label=\"Close\">" + XX.replace("'", "\\'") + "</button></div>');\n      sRes.hidden = false;\n    }\n")
    s = rep(s, "    sRes.addEventListener('mousedown', async ev => {\n      ev.preventDefault();\n",
               "    sRes.addEventListener('mousedown', async ev => {\n      ev.preventDefault();\n      if (ev.target.closest('.rx')) { sIn.value = ''; sRes.hidden = true; sIn.blur(); return; }\n")
    # the list lives inside the Invoices window (layered and clipped with it), placed inside the window's work area
    s = rep(s, "document.body.appendChild(o);const put=()=>{const r=btn.getBoundingClientRect(),dk=(typeof mdiDesktop==='function'&&mdiDesktop())||document.body,D=dk.getBoundingClientRect(),",
               "const W974=btn.closest('.mdi-child');(W974||document.body).appendChild(o);if(W974)o.classList.add('li-im-in');const put=()=>{let B974=null;const r=btn.getBoundingClientRect(),dk=(typeof mdiDesktop==='function'&&mdiDesktop())||document.body,D=(W974&&typeof v974Bounds==='function')?(B974=v974Bounds(W974),{left:B974.l-2,right:B974.r+2,top:B974.t-2,bottom:B974.b+2,width:B974.r-B974.l+4}):dk.getBoundingClientRect(),")
    s = rep(s, "o.style.top=Math.round(down?r.bottom+4:r.top-h-4)+'px';o.classList.toggle('li-im-up',!down);o.dataset.dir=down?'down':'up';};",
               "o.style.top=Math.round(Math.max(D.top,Math.min(D.bottom-h,down?r.bottom+4:r.top-h-4)))+'px';o.classList.toggle('li-im-up',!down);o.dataset.dir=down?'down':'up';if(B974){o.style.left=Math.round(parseFloat(o.style.left)-B974.ox)+'px';o.style.top=Math.round(parseFloat(o.style.top)-B974.oy)+'px';}};")
    # another window in front now simply covers the list (it no longer has to close for that)
    s = rep(s, "if(typeof mdiActive!=='undefined'&&mdiActive&&ownerKey&&mdiActive!==ownerKey){cl();return;}", "if(!W974&&typeof mdiActive!=='undefined'&&mdiActive&&ownerKey&&mdiActive!==ownerKey){cl();return;}")
    # Esc: an open picker list closes before rows are deselected
    s = rep(s, ".dd-ov,.fm-menu,.v80-pop,.v974-np,.v80pp,", ".dd-ov,.fm-menu,.v80-pop,.v974-np,.li-im,.v80pp,")
    i = s.index('/* ---------- V927 / V937: Estimates window')
    js = "\n/* V974P: invoice picker list */\n(function(){const st=document.createElement('style');st.id='v974pCss';st.textContent=" + json.dumps(CSS) + ";document.head.appendChild(st);})();\n"
    assert s.count('V974P:') == 0
    return s[:i] + js + s[i:]
