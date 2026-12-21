"""1.1.19 - Fuel: automatic Samsara miles by odometer at midnight (app side).
Preview shows the Samsara miles per truck with the source used (engine odometer, GPS odometer or trips) and the trucks whose
odometer and trips do not agree. Such a truck is listed in Needs review with both numbers (existing Needs review rows; the
odometer miles stay in use). A range with no finished day says so, without "Samsara was not reached"."""
import os
def patch(s):
    assert s.count('V1119') == 0 and s.count('auto1119') == 0
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v1119_odo.js'), encoding='utf-8').read()
    a = s.index("function auto1116Res(r){"); b = s.index("function auto1116Open(){")
    assert s.count("function auto1116Res(r){") == 1 and s.count("function auto1116Open(){") == 1 and 0 < b - a < 6000
    s = s[:a] + js + s[b:]
    # Retry: the same plain message when there is no finished day
    a = "toast(r&&r.reason==='saving-off'?'Saving is not switched on at the server yet.':'Samsara was not reached. '+((r&&r.why)||'Try again in a minute.'),null,8000);}}"
    assert s.count(a) == 1
    s = s.replace(a, "toast(r&&(r.reason==='no-day'||/^No finished day/.test(r.why||''))?r.why:r&&r.reason==='saving-off'?'Saving is not switched on at the server yet.':'Samsara was not reached. '+((r&&r.why)||'Try again in a minute.'),null,8000);}}")
    # Needs review: a truck whose odometer and trips do not agree
    a = "out.push(m?{t:'line',id,file:r.file||'',line:+m[1],why:m[2],temp:true}:{t:'file',id,what:r.what,temp:true});});\n  return out;}"
    assert s.count(a) == 1
    s = s.replace(a, a[:-len("return out;}")] + "auto1119Flags().forEach(x=>out.push(x));\n  return out;}")
    a = "else{ic='file';tone='r';h='A file was not imported';sm=esc(it.what);acts=`<button data-a=\"skip\">Dismiss</button>`;}"
    assert s.count(a) == 1
    s = s.replace(a, "else if(it.t==='odo'){ic='truck';tone='w';h=`Truck ${esc(it.unit)}: odometer and trips don't agree`;"
        "sm=`${esc(md(it.w))} – ${esc(md(plus(it.w,6)))} · odometer ${n(it.odo,1)} mi · trips ${n(it.trips,1)} mi · difference ${n(r1(Math.abs(it.odo-it.trips)),1)} mi`;"
        "hint=`<span class=\"hint\">${ico('bulb')}The odometer miles are used. The tracker of this truck may be missing trips.</span>`;acts=`<button data-a=\"odook\" ${ro}>Dismiss</button>`;}\n    " + a)
    a = "if(it.t==='truck'){const u=it.unit,n_=it.L.length;"
    assert s.count(a) == 1
    s = s.replace(a, "if(it.t==='odo'){if(a==='odook')return markDo(it.id,by,{action:'fuel tracker check dismissed',unit:it.unit,week:it.w,odometer:it.odo,trips:it.trips},'Truck '+it.unit+': check dismissed');return;}\n  " + a)
    return s
