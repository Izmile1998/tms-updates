"""1.1.21 - Samsara is separate per company.
Before any Samsara request the app asks the PCS server (samsara-mileage version 8) whether the open company has its own key.
No key: nothing is requested; Fleet Map and Maintenance Reports show "Samsara isn't connected for this company".
Management > Samsara (Master only): companies with their status and Add key / Replace key / Disconnect.
A company that is connected the way it is today keeps exactly the request it makes today."""
import os
def patch(s):
    assert s.count('samc') == 0 and s.count('SAMC') == 0 and s.count('v1121') == 0
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v1121_sam.js'), encoding='utf-8').read()
    def rep(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
    # the code goes right after the Locked-work-orders page (same place and pattern)
    rep("{const o=cloudResync;cloudResync=function(){const r=o.apply(this,arguments);try{v968SyncSoon();}catch(e){}return r;};}",
        js + "{const o=cloudResync;cloudResync=function(){const r=o.apply(this,arguments);try{v968SyncSoon();}catch(e){}return r;};}")
    # Fleet Map: ask through the gate; not connected -> empty state, no vehicles, no "new trucks" offer
    rep("const r=await v63Fetch('/samsara/'+encodeURIComponent(co)+'/live');let j={};try{j=await r.json();}catch(e){}\n  if(!r.ok||!j.vehicles){",
        "const g=await samcLive(co);samcFleetNone(!!g.none);const r=g.r||{ok:false,status:0},j=g.j||{};\n  if(g.none){}else if(!r.ok||!j.vehicles){")
    rep(""" if(!fm.data.length){el.innerHTML=`<div class="fm-empty">${fm.msg?esc(fm.msg):'Loading assets from Samsara…'}</div>`;return;}""",
        """ if(fm.noConn){el.innerHTML=samcEmptyHtml();return;}\n if(!fm.data.length){el.innerHTML=`<div class="fm-empty">${fm.msg?esc(fm.msg):'Loading assets from Samsara…'}</div>`;return;}""")
    rep("function fmPaintStat(){const s=document.getElementById('fmStat'),m=document.getElementById('fmMsg');if(m)m.textContent=fm.msg||'';if(!s)return;",
        "function fmPaintStat(){const s=document.getElementById('fmStat'),m=document.getElementById('fmMsg');if(m)m.textContent=fm.msg||'';if(!s)return;if(fm.noConn){s.innerHTML='<span>'+esc(SAMC.TEXT)+'</span>';return;}")
    # truck odometers in the background: the same gate
    rep("const r=await v63Fetch('/samsara/'+encodeURIComponent(co)+'/live');if(!r.ok)return;const j=await r.json();if(!j.vehicles)return;",
        "const g=await samcLive(co);if(g.none||!g.r||!g.r.ok)return;const j=g.j;if(!j||!j.vehicles)return;")
    # Maintenance Reports > Mileage
    rep("const samWhy=r=>{SAM.warn=true;SAM.msg=r.reason==='not-configured'?",
        "const samWhy=r=>{SAM.warn=true;SAM.msg=r.reason==='not-connected'?SAMC.TEXT:r.reason==='not-configured'?")
    # Management ribbon
    rep("['Locked<br>Work Orders','🔒','rb-gray',()=>v9OpenManagement('locks')]]}",
        "['Locked<br>Work Orders','🔒','rb-gray',()=>v9OpenManagement('locks')]]},{label:'Integrations',items:[['Samsara','📡','rb-gray',()=>v9OpenManagement('samsara')]]}")
    return s
