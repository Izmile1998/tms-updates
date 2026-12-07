"""Stage 5 (1.0.959 hotfix): the background re-check built its request as from().in().not()...select().
supabase-js 2.x only offers filters after select(), so every re-check in 1.0.958 threw
"in is not a function" and the error was swallowed: no re-check ran in production.
Fix: select() first, same filters. A failing re-check is now written to the sync log (Management -> Logs)
instead of disappearing silently (at most once every 10 minutes)."""
from p1_sync import rep


def patch(s):
    s = rep(s,
        "  const q=()=>cloud.sb.from('kv_store').in('company',[co,'_global']).not('key','like','media:%').not('key','like','est:%').not('key','like','elock:%').not('key','like','synclog:%');",
        "  /* V959: select() must come first in supabase-js; filters exist only on the result of select() */\n"
        "  const q=cols=>cloud.sb.from('kv_store').select(cols).in('company',[co,'_global']).not('key','like','media:%').not('key','like','est:%').not('key','like','elock:%').not('key','like','synclog:%');")
    s = rep(s, "   const r=await q().select('company,key,value,updated_at');if(r.error||cloud.company!==co)return;\n   rows=r.data||[];cloud.fullAt=t0;st.full++;",
               "   const r=await q('company,key,value,updated_at');if(r.error){v959ResyncErr(r.error);return;}if(cloud.company!==co)return;\n   rows=r.data||[];cloud.fullAt=t0;st.full++;")
    s = rep(s, "   const r=await q().select('company,key,updated_at');if(r.error||cloud.company!==co)return;st.lite++;",
               "   const r=await q('company,key,updated_at');if(r.error){v959ResyncErr(r.error);return;}if(cloud.company!==co)return;st.lite++;")
    s = rep(s, "   if(want.length>60){const r2=await q().select('company,key,value,updated_at');if(r2.error||cloud.company!==co)return;",
               "   if(want.length>60){const r2=await q('company,key,value,updated_at');if(r2.error){v959ResyncErr(r2.error);return;}if(cloud.company!==co)return;")
    s = rep(s, "    const r2=await cloud.sb.from('kv_store').select('company,key,value,updated_at').in('company',[co,'_global']).in('key',keys);if(r2.error||cloud.company!==co)return;",
               "    const r2=await cloud.sb.from('kv_store').select('company,key,value,updated_at').in('company',[co,'_global']).in('key',keys);if(r2.error){v959ResyncErr(r2.error);return;}if(cloud.company!==co)return;")
    s = rep(s, "  if(any)cloudSchedUi();\n }catch(e){}\n finally{cloud._resyncing=false;",
               "  if(any)cloudSchedUi();\n  st.okAt=Date.now();\n }catch(e){v959ResyncErr(e);}\n finally{cloud._resyncing=false;")
    s = rep(s, "async function cloudResync(full){",
        "/* V959: a re-check that fails is recorded (sync log + cloud.v958.err) instead of vanishing; logged at most every 10 min */\n"
        "function v959ResyncErr(e){try{const st=cloud.v958||(cloud.v958={});st.err=String(e&&e.message||e);st.errN=(st.errN||0)+1;st.errAt=Date.now();"
        "if(!st.loggedAt||Date.now()-st.loggedAt>600000){st.loggedAt=Date.now();cloudSyncLog({key:'(re-check)',err:'background re-check failed: '+st.err+' ('+st.errN+' so far)'});}}catch(x){}}\n"
        "async function cloudResync(full){")
    return s
