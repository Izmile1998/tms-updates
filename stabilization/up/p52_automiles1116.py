"""1.1.16 - Fuel: miles from Samsara automatically (app side, preview stage).
Fuel settings window (Master only) with the switch and "Fetch now" + Preview; the miles chip shows "· auto" and the amber
"Samsara not reached · Retry" state from stored marks only (no Samsara call when the window opens or redraws).
Day records written by the server run have provider 'Samsara auto' and a Samsara vehicle id (sid): the truck is found by
that id first, then by the unit. A file day always wins over an automatic day for the same truck and day."""
import os
def patch(s):
    assert s.count('V1116') == 0 and s.count('auto1116') == 0
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v1116_auto.js'), encoding='utf-8').read()
    css = (".fa9 .v119-dlg .v1116-box{width:min(720px,100%)}.fa9 .v1116-row{display:flex;justify-content:space-between;align-items:center;gap:14px;margin:2px 0 8px}"
           ".fa9 .v1116-row.l{justify-content:flex-start;gap:8px;flex-wrap:wrap}.fa9 .v1116-row .mut{margin-top:2px}"
           ".fa9 .v1116-sw{position:relative;display:inline-block;width:36px;height:20px;flex:none}.fa9 .v1116-sw input{position:absolute;inset:0;opacity:0;margin:0;width:100%;height:100%;cursor:pointer}"
           ".fa9 .v1116-sw i{position:absolute;inset:0;border-radius:10px;background:#c5ccd6;pointer-events:none}.fa9 .v1116-sw i:after{content:'';position:absolute;top:2px;left:2px;width:16px;height:16px;border-radius:50%;background:#fff;transition:left .12s}"
           ".fa9 .v1116-sw input:checked+i{background:#1e8a4c}.fa9 .v1116-sw input:checked+i:after{left:18px}.fa9 .v1116-sw input:disabled{cursor:not-allowed}.fa9 .v1116-sw input:disabled+i{opacity:.55}"
           ".fa9 .v1116-sw input:focus-visible+i{outline:2px solid #2a62b8;outline-offset:2px}"
           ".fa9 .v1116-sum{background:#eef4fb;border:1px solid #c6d8ee;border-radius:6px;padding:7px 10px;margin:8px 0}.fa9 .v1116-err{color:#a3271f;font-weight:600}"
           ".fa9 .v1116-scroll{max-height:240px;overflow:auto;border:1px solid var(--line,#dde2e8);border-radius:4px}.fa9 .v119-dlg .v1116-box td.num,.fa9 .v119-dlg .v1116-box th.num{text-align:right}"
           "body.v14-dark .fa9 .v1116-sum{background:#1f2c3b;border-color:#3a4d63;color:#dfe6ee}body.v14-dark .fa9 .v1116-err{color:#ff9d94}")
    a = "function chipsHtml(d,nI){const c=[];"
    assert s.count(a) == 1
    s = s.replace(a, js + "(function(){try{if(!document.getElementById('v1116-css')){const st=document.createElement('style');st.id='v1116-css';st.textContent=" + repr(css) + ";document.head.appendChild(st);}}catch(e){}})();\n" + a + "auto1116Btn();")
    a = "if(CV.mAny)c.push(`<span class=\"v982-chip ${TC.n&&TC.full<TC.n?'g':'ok'}\" id=\"fa9-covM\" title=\"${esc((CV.mAll?'A miles file covers"
    assert s.count(a) == 1
    s = s.replace(a, "const AU=auto1116Info(S.p);if(AU.warn)c.push(`<button class=\"v982-chip a\" id=\"fa9-autoRetry\" title=\"${esc(AU.why+'\\nClick to ask the server to try again.')}\">${ico('warn')}${CV.mAny?'Miles through '+esc(dn(CV.mLast)):'No miles for this '+PW} · Samsara not reached · <u>Retry</u></button>`);else "
                  "if(CV.mAny)c.push(`<span class=\"v982-chip ${TC.n&&TC.full<TC.n?'g':'ok'}\" id=\"fa9-covM\" title=\"${esc(AU.tip+(CV.mAll?'A miles file covers")
    a = "${TC.n?' · '+TC.full+' of '+TC.n+' trucks':''}</span>`);"
    assert s.count(a) == 1
    s = s.replace(a, "${TC.n?' · '+TC.full+' of '+TC.n+' trucks':''}${AU.inP?' · auto':''}</span>`);")
    a = "if(id==='revChip'){e.stopPropagation();openReview();return;}"
    assert s.count(a) == 1
    s = s.replace(a, "if(id==='setBtn'){e.stopPropagation();auto1116Open();return;}if(id==='autoRetry'){e.stopPropagation();auto1116Retry();return;}" + a)
    # the truck of an automatic record: Samsara vehicle id first, then the unit
    a = "v=vehicleByUnit(tm&&tm.to?tm.to:y.unitRaw);y.vehicleId=v?v.id:null;"
    assert s.count(a) == 1
    s = s.replace(a, "sv1116=(y.sid&&y.provider==='Samsara auto'&&!(tm&&tm.to)&&HOST.findBySamsara)?HOST.findBySamsara(y.sid):null,v=(sv1116&&VEHICLES.find(q=>q.id===sv1116))||vehicleByUnit(tm&&tm.to?tm.to:y.unitRaw);y.vehicleId=v?v.id:null;")
    # a file day always wins over an automatic day of the same truck and day; one automatic day per truck and day
    a = "MILEAGE.push(...(Array.isArray(o.mileage)?o.mileage:[]).map(fromLiveMileage),...ys('mil').map(own),...ys('mdy').map(own));"
    assert s.count(a) == 1
    s = s.replace(a, a + "auto1116Dedupe();")
    a = "BATCHES.push(batch);COVD=null;info.batch=id;return info;"
    assert s.count(a) == 1
    s = s.replace(a, "BATCHES.push(batch);auto1116Dedupe();COVD=null;info.batch=id;return info;")
    # a file with the same figure still takes the day over from the automatic run (so the run never touches it again)
    a = "if(old&&old.miles===mi){same++;return;}"
    assert s.count(a) == 1
    s = s.replace(a, "if(old&&old.miles===mi&&old.provider!=='Samsara auto'){same++;return;}")
    a = "rec.hist=(old.hist||[]).concat({miles:old.miles,batch:old.batch,batchName:old.batchName||'',by:old.by||'',at:old.at||''});"
    assert s.count(a) == 1
    s = s.replace(a, "rec.hist=(old.hist||[]).concat({miles:old.miles,batch:old.batch,batchName:old.batchName||'',by:old.by||'',at:old.at||'',...(old.provider==='Samsara auto'?{provider:old.provider,sid:old.sid||''}:{})});")
    a = "x.day&&h&&!(hb&&hb.undone)?{...x,miles:h.miles,batch:h.batch,batchName:h.batchName,by:h.by,at:h.at,hist:x.hist.slice(0,-1)}"
    assert s.count(a) == 1
    s = s.replace(a, "x.day&&h&&!(hb&&hb.undone)?{...x,miles:h.miles,batch:h.batch,batchName:h.batchName,by:h.by,at:h.at,...(h.provider?{provider:h.provider,sid:h.sid||''}:{}),hist:x.hist.slice(0,-1)}")
    a = " findVehicle:u=>{try{const t=v969Find(u);return t?fa9Vid(t):null;}catch(e){return null;}},"
    assert s.count(a) == 1
    s = s.replace(a, a + "\n isMaster:()=>{try{return !!v9IsMaster();}catch(e){return false;}},"
        "\n findBySamsara:id=>{try{const t=(trucksData||[]).find(x=>x&&String(x.samsaraId||'')===String(id));return t?fa9Vid(t):null;}catch(e){return null;}},"
        "\n autoMiles:async body=>{try{if(typeof cloud==='undefined'||!cloud||!cloud.on||!cloud.sb||!cloud.company||!cloud.sb.functions)return {ok:false,reason:'off'};"
        "const r=await Promise.race([cloud.sb.functions.invoke('samsara-mileage',{body:Object.assign({company:cloud.company},body)}),new Promise(res=>setTimeout(()=>res(null),150000))]);"
        "if(!r)return {ok:false,reason:'net',why:'The server did not answer in time.'};if(r.error){let j=null;try{j=await r.error.context.json();}catch(e){}return j&&j.reason?j:{ok:false,reason:'net',why:'The server could not be reached.'};}"
        "return r.data||{ok:false,reason:'net'};}catch(e){return {ok:false,reason:'net',why:String(e&&e.message||e)};}},")
    a = "function render(){\n  capPeriod();"
    assert s.count(a) == 1
    s = s.replace(a, "function render(){\n  auto1116Btn();capPeriod();")
    return s
