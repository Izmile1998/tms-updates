"""1.1.0 - Fuel host (Stage A, data protection): the Fuel window is told when a save is really stored.
durable(wantServer) resolves 'server' once the sync engine has uploaded every waiting fuel list, 'local' once the existing
V964 local database has written the fuel data without an error (for an import: only when the server could not confirm
within 60 seconds or is unreachable), or 'none' after 15 seconds with nothing durable.
The storage layer and the sync engine themselves are not changed."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, " write:o=>{localStorage.setItem(STORE+'_fuel',JSON.stringify(o));try{cloudFlushNow();}catch(e){}},\n",
               " write:o=>{const r=JSON.stringify(o);localStorage.setItem(STORE+'_fuel',r);fa9LastRaw=r;try{cloudFlushNow();}catch(e){}},\n"
               " durable:wantServer=>new Promise(res=>{const K=STORE+'_fuel',V=window.V964,mine=fa9LastRaw,t0=Date.now();let loc=false;\n"
               "   const on=()=>{try{return !!(cloud&&cloud.on&&cloud.sb)&&!cloud.offline;}catch(e){return false;}};\n"
               "   const srv=()=>{try{if(!on()||cloud._flushing)return false;for(const it of cloud.pending.values()){if(it&&String(it.key||'').indexOf('fuel:')===0)return false;}return !v963Counts().bad.length;}catch(e){return false;}};\n"
               "   const tick=()=>{try{const age=Date.now()-t0;\n"
               "     /* no local database on this computer: the value went straight to browser storage (a save that does not fit throws) */\n"
               "     if(!loc){if(!V||!V.ok)loc=true;\n"
               "       else if(!V.dirty.has(K)&&(V.cache.get(K)!==mine||(!V.writeErr&&!V.full&&V.lastWrite>=t0)))loc=true;}   /* written, or replaced by a newer save that is confirmed on its own */\n"
               "     if(age>300&&srv()){res('server');return;}\n"
               "     if(loc&&(!wantServer||!on()||age>60000)){res('local');return;}\n"
               "     if(!loc&&age>15000){res('none');return;}\n"
               "     if(!loc&&V&&V.ok&&V.dirty.has(K)&&!V.writeErr)V.flush();}catch(e){}\n"
               "    setTimeout(tick,25);};\n"
               "   tick();}),\n")
    s = rep(s, "function fa9Read(){", "let fa9LastRaw='';\nfunction fa9Read(){")
    return s
