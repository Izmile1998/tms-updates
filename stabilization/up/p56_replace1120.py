"""1.1.20 - Fuel settings: "Replace file miles" (Master only), with confirmation, a 10-second Undo and Undo from History.
The server (samsara-mileage version 7) does the write through one database function; this build only asks for it.
Also: a stored day record of 0 miles is not activity - "Inactive truck has activity" needs miles above 0 or a fuel purchase."""
import os
def patch(s):
    assert s.count('V1120') == 0 and s.count('auto1120') == 0
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v1120_repl.js'), encoding='utf-8').read()
    def rep(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
    rep("function auto1116Open(){", js + "function auto1116Open(){")
    # the panel sits right under the preview summary; the summary wording follows the approved mockup
    rep("""${C.file&&Math.abs(kept-tot)>=0.05?`<br>${C.file} truck-days are kept from a file you uploaded, so the stored total for these days stays ${n1(kept)} miles.`:''}</div>""",
        """${C.file&&Math.abs(kept-tot)>=0.05?`<br>${C.file} truck-days are kept from a file you uploaded. Stored total stays ${n1(kept)}.`:''}</div>${auto1120Panel(r)}""")
    # the dialog: remember the last preview, open the confirmation
    rep("async(b,box)=>{const a=b.dataset.a;if(a!=='prev'&&a!=='fetch')return;", "async(b,box)=>{const a=b.dataset.a;if(a==='repl'){auto1120Ask(box);return;}if(a!=='prev'&&a!=='fetch')return;box.querySelectorAll(':scope>.v1120-cf').forEach(x=>x.remove());{const bx=box.querySelector('.box');if(bx)bx._r1120=null;}")
    rep("      out.innerHTML=auto1116Res(r);});", "      {const bx=box.querySelector('.box');if(bx)bx._r1120=a==='prev'?r:null;}out.innerHTML=auto1116Res(r);});")
    # Undo from History (and "Undo last import"): a replacement is undone by the server, so the file's figures come back exactly
    rep("async function undoBatch(id,reason){const b=BATCHES.find(b=>b.id===id),v={by:S.demoBy,at:nowIso(),reason};",
        "async function undoBatch(id,reason){const b=BATCHES.find(b=>b.id===id),v={by:S.demoBy,at:nowIso(),reason};if(b&&b.replace){await auto1120Undo(id,reason);toast('File miles brought back',null,5000);return;}")
    rep("if(b.dataset.undo){const r=await HOST.prompt('Undo this import? Its lines are marked void and leave the totals; they stay in the history.','Reason');",
        "if(b.dataset.undo){const rp=(BATCHES.find(x=>x.id===b.dataset.undo)||{}).replace;const r=await HOST.prompt(rp?'Undo this replacement? The miles from your file come back exactly as they were; the Samsara figures stay in the history.':'Undo this import? Its lines are marked void and leave the totals; they stay in the history.','Reason');")
    rep("""<button data-undo="${b.id}" type="button">Undo import</button>`""", """<button data-undo="${b.id}" type="button">${b.replace?'Undo replacement':'Undo import'}</button>`""")
    # a 0-mile day record is not activity
    rep("if(v&&!v.active&&(L.length||m.length||Sx.length||mi>0)) findings.push({code:'INACTIVE_ACTIVITY'",
        "if(v&&!v.active&&(L.length||Sx.some(r=>r.fuel||Number(r.mi)>0)||mi>0)) findings.push({code:'INACTIVE_ACTIVITY'")
    return s
