"""1.1.17 - Fuel: automatic Samsara miles, app side made ready for saving at the server.
A day record written by the server run and a day record from a dropped file never share one record:
the file gets its own record and wins; the automatic record stays in the store (hidden) and shows again if the file is undone.
After a saved "Fetch now" / Retry the window re-reads the cloud before it redraws. Nothing visible changes."""
def patch(s):
    assert s.count('V1117') == 0
    # 1) the stored figure of a truck and day: a file's record first, an automatic record only when there is no file
    a = "MILEAGE.forEach(x=>{if(x.day&&!x.void){const k=dayKey(x),o=have.get(k);if(!o||String(x.at)>String(o.at))have.set(k,x);}});"
    assert s.count(a) == 1
    s = s.replace(a, "MILEAGE.forEach(x=>{if(x.day&&!x.void){const k=dayKey(x),o=have.get(k),xa=x.provider==='Samsara auto',oa=!!o&&o.provider==='Samsara auto';/*V1117*/if(!o||(oa&&!xa)||(oa===xa&&String(x.at)>String(o.at)))have.set(k,x);}});")
    # 2) a file never takes over the automatic record itself - it gets its own record
    a = "const rec={id:old?old.id:'MD|'+e.key+'|'+d.date,day:1,"
    assert s.count(a) == 1
    s = s.replace(a, "const rec={id:old&&old.provider!=='Samsara auto'?old.id:'MD|'+e.key+'|'+d.date,day:1,")
    # 3) Undo of a file that replaced an automatic figure: the file's record is voided, the automatic record shows again
    a = "return x.day&&h&&!(hb&&hb.undone)?{...x,miles:h.miles,"
    assert s.count(a) == 1
    s = s.replace(a, "return x.day&&h&&!h.provider&&!(hb&&hb.undone)?{...x,miles:h.miles,")
    a = "b.undone=v;sib.forEach(x=>{x.undone={...v,with:id};});}"
    assert s.count(a) == 1
    s = s.replace(a, "b.undone=v;sib.forEach(x=>{x.undone={...v,with:id};});if(MB.some(x=>x.day&&x.void&&x.hist&&x.hist.length&&x.hist[x.hist.length-1].provider))loadAll();}")
    # 4) hide the automatic record when a file covers the same truck and day - also for a vehicle that matches no PCS truck
    a = s.index("function auto1116Dedupe(){"); b = s.index("\n", s.index("\n", a) + 1)
    assert s[a:b].count("MILEAGE.splice(i,1);else A.add(k);}}") == 1 and s[a:b].rstrip().endswith("}}")
    assert s.count("function auto1116Dedupe(){") == 1
    s = s[:a] + ("function auto1116Dedupe(){const F=new Set(),A=new Set(),ks=x=>(x.vehicleId?['v:'+x.vehicleId+'|'+x.date]:[]).concat('u:'+dayKey(x));"
        "MILEAGE.forEach(x=>{if(x.day&&!x.void&&x.provider!==AUTO1116)ks(x).forEach(k=>F.add(k));});"
        "for(let i=MILEAGE.length-1;i>=0;i--){const x=MILEAGE[i];if(!x.day||x.void||x.provider!==AUTO1116)continue;const K=ks(x);if(K.some(k=>F.has(k)||A.has(k)))MILEAGE.splice(i,1);else K.forEach(k=>A.add(k));}}") + s[b:]
    # 5) after the server saved: read the cloud again, then redraw
    a = "try{await HOST.refresh&&HOST.refresh();}catch(e){}loadAll();render();return;}"
    assert s.count(a) == 1
    s = s.replace(a, "try{if(HOST.refresh)await HOST.refresh();}catch(e){}loadAll();render();return;}")
    a = "if(r&&r.ok){loadAll();render();toast('Miles updated from Samsara · '+(r.trucks||0)+' trucks');}"
    assert s.count(a) == 1
    s = s.replace(a, "if(r&&r.ok){try{if(HOST.refresh)await HOST.refresh();}catch(e){}loadAll();render();toast(r.recent?'Samsara miles are already up to date':'Miles updated from Samsara · '+(r.trucks||0)+' trucks');}")
    a = "\n isMaster:()=>{try{return !!v9IsMaster();}catch(e){return false;}},"
    assert s.count(a) == 1
    s = s.replace(a, a + "\n refresh:async()=>{try{if(typeof cloud!=='undefined'&&cloud&&cloud.on&&typeof cloudResync==='function')await cloudResync();}catch(e){}},")
    return s
