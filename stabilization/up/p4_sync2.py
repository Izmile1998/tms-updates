"""Stage 4 (1.0.958): sync downloads only what changed.
The 90-second / focus re-check used to download every record of the company (about 2.9 MB for Westmore) each time.
It now asks the server for each record's last-changed time first (a few KB) and downloads only records whose time
differs from the one this computer last took in. A full download still runs every 15 minutes as a safety net.
Other computers' sync logs are no longer downloaded at sign-in or processed from the live feed (they are only read
on demand by Management -> Logs, which is unchanged)."""
from p1_sync import rep

NEW_RESYNC = r"""/* V958: re-check against the server, downloading only what changed.
   Step 1 asks only for each record's last-changed time (a few KB). Step 2 downloads only the records whose time differs
   from the one this computer last took in (cloud.seenUa). Every 15 minutes, and whenever times are unknown, every record
   is downloaded and compared as before, so nothing can be missed even if a record was changed without a new time. */
function cloudSeen(id,at){const t=at?Date.parse(at):NaN;if(isNaN(t))return;(cloud.seenUa||(cloud.seenUa={}))[id]=t;}
async function cloudResync(full){
 if(!cloud.on||!cloud.sb||!cloud.company)return;
 if(cloud._resyncing){cloud._resyncAgain=true;return;}
 cloud._resyncing=true;
 const co=cloud.company;
 try{
  const t0=Date.now();
  const q=()=>cloud.sb.from('kv_store').in('company',[co,'_global']).not('key','like','media:%').not('key','like','est:%').not('key','like','elock:%').not('key','like','synclog:%');
  const st=cloud.v958||(cloud.v958={full:0,lite:0,fetched:0,bytes:0});
  const seen=cloud.seenUa||(cloud.seenUa={});
  let rows;
  if(full||!cloud.fullAt||t0-cloud.fullAt>900000){
   const r=await q().select('company,key,value,updated_at');if(r.error||cloud.company!==co)return;
   rows=r.data||[];cloud.fullAt=t0;st.full++;
  }else{
   const r=await q().select('company,key,updated_at');if(r.error||cloud.company!==co)return;st.lite++;
   const want=(r.data||[]).filter(x=>{const id=x.company+'/'+x.key;return seen[id]!==Date.parse(x.updated_at)&&!cloud.pending.has(id)&&!(cloud.inflight&&cloud.inflight.has(id));});
   if(!want.length)return;
   if(want.length>60){const r2=await q().select('company,key,value,updated_at');if(r2.error||cloud.company!==co)return;rows=r2.data||[];cloud.fullAt=t0;st.full++;}
   else{
    const keys=[...new Set(want.map(x=>x.key))];
    const r2=await cloud.sb.from('kv_store').select('company,key,value,updated_at').in('company',[co,'_global']).in('key',keys);if(r2.error||cloud.company!==co)return;
    const ids=new Set(want.map(x=>x.company+'/'+x.key));rows=(r2.data||[]).filter(x=>ids.has(x.company+'/'+x.key));st.fetched+=rows.length;
   }
  }
  let any=false;
  for(const row of rows){
   const id=row.company+'/'+row.key;
   if(cloud.pending.has(id)||(cloud.inflight&&cloud.inflight.has(id)))continue;
   if(cloud.baseAt&&(cloud.baseAt[id]||0)>t0)continue;
   const cur=JSON.stringify(row.value);
   if(cloud.base[id]===cur){cloudSeen(id,row.updated_at);continue;}
   cloudApply(row.company,row.key,row.value,false);
   cloud.base[id]=cur;(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,row.updated_at);cloud.uiData=true;any=true;
   if(row.company==='_global'){try{v9Accounts=v9Read(v9Storage.users,[]);v9ProfilesFromStorage();v9TabUi();}catch(e){}}
  }
  if(any)cloudSchedUi();
 }catch(e){}
 finally{cloud._resyncing=false;if(cloud._resyncAgain){cloud._resyncAgain=false;setTimeout(()=>cloudResync(),400);}}
}"""

OLD_RESYNC_START = "/* re-check everything against the server, in case the live feed missed something (e.g. it silently dropped while this device was asleep) */\nasync function cloudResync(){"
OLD_RESYNC_END = "  if(any)cloudSchedUi();\n }catch(e){}\n}\nfunction cloudScheduleReconnect(){"


def patch(s):
    # 1) the re-check downloads only changed records
    i = s.index(OLD_RESYNC_START); assert s.count(OLD_RESYNC_START) == 1
    j = s.index(OLD_RESYNC_END, i) + len("  if(any)cloudSchedUi();\n }catch(e){}\n}\n")
    old = s[i:j]
    assert "select('company,key,value').in('company',[cloud.company,'_global'])" in old and old.count('async function') == 1
    s = s[:i] + NEW_RESYNC + "\n" + s[j:]
    # 2) sign-in download: records the last-changed time of each record; other computers' sync logs are not downloaded
    s = rep(s, " cloud.company=company;cloud.base={};cloud.pending.clear();\n const r=await cloud.sb.from('kv_store').select('company,key,value').in('company',[company,'_global']).not('key','like','media:%').not('key','like','est:%').not('key','like','elock:%');if(r.error)throw r.error;",
        " cloud.company=company;cloud.base={};cloud.pending.clear();cloud.seenUa={};cloud.fullAt=Date.now();\n /* V958: other computers' sync logs (synclog:*) are not downloaded here; Management -> Logs reads them when opened */\n const r=await cloud.sb.from('kv_store').select('company,key,value,updated_at').in('company',[company,'_global']).not('key','like','media:%').not('key','like','est:%').not('key','like','elock:%').not('key','like','synclog:%');if(r.error)throw r.error;")
    s = rep(s, " for(const row of r.data||[]){cloudApply(row.company,row.key,row.value,false);if(row.key.indexOf('lock:')!==0)cloud.base[row.company+'/'+row.key]=JSON.stringify(row.value);}",
        " for(const row of r.data||[]){cloudApply(row.company,row.key,row.value,false);if(row.key.indexOf('lock:')!==0)cloud.base[row.company+'/'+row.key]=JSON.stringify(row.value);cloudSeen(row.company+'/'+row.key,row.updated_at);}")
    # 3) live feed: other computers' sync logs are ignored (nothing in the app uses them from here); the time of every
    #    change this computer takes in (or recognises as its own) is remembered
    s = rep(s, " const row=p.eventType==='DELETE'?p.old:p.new;if(!row||(row.company!==cloud.company&&row.company!=='_global'))return;\n if(p.eventType!=='DELETE'&&cloudIsMine(row.company+'/'+row.key,row))return;",
        " const row=p.eventType==='DELETE'?p.old:p.new;if(!row||(row.company!==cloud.company&&row.company!=='_global'))return;\n if(/^synclog:/.test(String(row.key||'')))return; /* V958 */\n if(p.eventType!=='DELETE'&&cloudIsMine(row.company+'/'+row.key,row)){cloudSeen(row.company+'/'+row.key,row.updated_at);return;}")
    s = rep(s, " if(p.eventType!=='DELETE'&&row.updated_by===cloud.me){let b0=null;try{b0=JSON.parse(cloud.base[id]||'null')}catch{}if(v102DeepEqual(row.value,b0))return;}",
        " if(p.eventType!=='DELETE'&&row.updated_by===cloud.me){let b0=null;try{b0=JSON.parse(cloud.base[id]||'null')}catch{}if(v102DeepEqual(row.value,b0)){cloudSeen(id,row.updated_at);return;}}")
    s = rep(s, " cloudApply(row.company,row.key,row.value,p.eventType==='DELETE');cloud.base[id]=JSON.stringify(row.value);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();\n if(row.company==='_global')",
        " cloudApply(row.company,row.key,row.value,p.eventType==='DELETE');cloud.base[id]=JSON.stringify(row.value);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();if(p.eventType!=='DELETE')cloudSeen(id,row.updated_at);\n if(row.company==='_global')")
    # 4) a record read again from the server remembers its time
    s = rep(s, " const r=await cloud.sb.from('kv_store').select('value').eq('company',company).eq('key',key).maybeSingle();if(r.error)return;\n if(cloud.pending.has(id)){cloudRefetch(company,key);return;}\n const v=r.data?r.data.value:undefined;let b0=null;try{b0=JSON.parse(cloud.base[id]||'null');}catch(e){}\n if(r.data&&v102DeepEqual(v,b0))return;",
        " const r=await cloud.sb.from('kv_store').select('value,updated_at').eq('company',company).eq('key',key).maybeSingle();if(r.error)return;\n if(cloud.pending.has(id)){cloudRefetch(company,key);return;}\n const v=r.data?r.data.value:undefined;let b0=null;try{b0=JSON.parse(cloud.base[id]||'null');}catch(e){}\n if(r.data&&v102DeepEqual(v,b0)){cloudSeen(id,r.data.updated_at);return;}")
    s = rep(s, " cloudApply(company,key,v,!r.data);if(r.data){cloud.base[id]=JSON.stringify(v);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();}",
        " cloudApply(company,key,v,!r.data);if(r.data){cloud.base[id]=JSON.stringify(v);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,r.data.updated_at);}")
    # 5) a successful save remembers the time it was saved with
    s = rep(s, "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();delete cloud.fails[id];",
        "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);delete cloud.fails[id];")
    s = rep(s, "    const row={company:it.company,key:it.key,value:merged,updated_by:cloud.me,updated_at:new Date().toISOString()};cloudMine(id,row.updated_at,merged);",
        "    const row={company:it.company,key:it.key,value:merged,updated_by:cloud.me,updated_at:new Date().toISOString()};cloudMine(id,row.updated_at,merged);(cloud.v958At||(cloud.v958At={}))[id]=row.updated_at;")
    return s
