"""1.0.991 - FA982.fit(key, need): widen a window by `need` pixels (never past the desktop, never when it is
maximized or minimized). The Fuel window uses it once when it opens, so its table shows without a sideways scroll."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, "hasTruck,addTrucks,setTruckDriver,truckLinks,deleteTruck,restoreTruck};",
            "hasTruck,addTrucks,setTruckDriver,truckLinks,deleteTruck,restoreTruck,\n fit:(key,need)=>{try{const w=mdiWindows.get(key);if(!w||w.minimized||w.maximized||!(need>0))return false;const d=mdiDesktop(),r=mdiRect(w),W=Math.min(d.clientWidth-12,Math.ceil(r.width+need));if(W<=r.width)return false;mdiSetRect(w,{left:Math.max(0,Math.min(r.left,d.clientWidth-W-6)),top:r.top,width:W,height:r.height});return true;}catch(e){return false;}}};")
    s = rep(s, "mdiSetRect(w,{left:Math.max(0,(d.clientWidth-W)/2),top:Math.max(0,(d.clientHeight-H)/2),width:W,height:H});}}catch(e){}fa9Ensure();}",
            "mdiSetRect(w,{left:Math.max(0,(d.clientWidth-W)/2),top:Math.max(0,(d.clientHeight-H)/2),width:W,height:H});}}catch(e){}fa9Ensure();v991Fit();}")
    s = rep(s, "{const o=mdiOpen;mdiOpen=function(m,originEl){\n  if(m==='fuelreports'||m===FA9K){",
            "/* 1.0.991: each time the Fuel window opens, widen it once so its table needs no sideways scroll */\n"
            "/* selected Fuel rows: the Condition text is always white, so drop a text colour the row selection kept for it */\n"
            "{const f=()=>{try{document.querySelectorAll('.fa9 tr.v114-ms .v982-cd[data-v114k],.fa9 tr.v114-ms .v982-cd [data-v114k]').forEach(x=>{x.style.removeProperty('color');delete x.dataset.v114k;});}catch(e){}};"
            "['mouseup','keyup'].forEach(ev=>document.addEventListener(ev,()=>{setTimeout(f,0);setTimeout(f,120);setTimeout(f,400);},true));document.addEventListener('mouseover',e=>{try{if(e.target.closest&&e.target.closest('.fa9 tr.v114-ms .v982-cd'))f();}catch(_){}},true);}\n"
            "function v991Fit(){const w0=mdiWindows.get(FA9K);let done=false;[200,600,1500,3000].forEach(ms=>setTimeout(()=>{try{"
            "if(done||mdiWindows.get(FA9K)!==w0||!FA9.cur)return;const g=document.getElementById('fa9-gridwrap');"
            "if(!g||!g.querySelector('tbody tr'))return;done=true;const need=g.scrollWidth-g.clientWidth;if(need>0)window.FA982.fit(FA9K,need+2);"
            "}catch(e){}},ms));}\n"
            "{const o=mdiOpen;mdiOpen=function(m,originEl){\n  if(m==='fuelreports'||m===FA9K){")
    return s
