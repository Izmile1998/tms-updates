// Runs the app's own cloudResync (cut from each build) with the real supabase-js 2.45.4 client.
// fetch is intercepted: requests are recorded and answered like PostgREST, so we see exactly what the library builds.
const fs=require('fs');const {createClient}=require('C:/Users/USER/Desktop/PCS/sbjs/node_modules/@supabase/supabase-js');
const build=process.argv[2];const s=fs.readFileSync(build,'utf8');
const a=s.indexOf('function cloudSeen(');const b=s.indexOf('function cloudScheduleReconnect(');
const code=s.slice(a,b);
const rows=[{company:'westmore',key:'db:workorders',value:[{id:'1',notes:'NEW'}],updated_at:'2026-12-07T12:00:00.123456+00:00'},
            {company:'westmore',key:'db:drivers',value:[{id:'d'}],updated_at:'2026-12-05T10:00:00+00:00'}];
const reqs=[];
const fakeFetch=async(url,opt)=>{const u=new URL(url);reqs.push(decodeURIComponent(u.search));
  const sel=u.searchParams.get('select').split(',');let out=rows;
  const keyIn=u.searchParams.get('key');if(keyIn&&keyIn.startsWith('in.'))out=out.filter(r=>keyIn.includes(r.key));
  out=out.map(r=>Object.fromEntries(sel.map(c=>[c,r[c]])));
  return new Response(JSON.stringify(out),{status:200,headers:{'content-type':'application/json','content-range':'0-'+(out.length-1)+'/*'}});};
const sb=createClient('https://x.supabase.co','k',{global:{fetch:fakeFetch},auth:{persistSession:false}});
const applied=[];
const ctx={cloud:{on:true,sb,company:'westmore',base:{'westmore/db:workorders':JSON.stringify([{id:'1',notes:'OLD'}]),'westmore/db:drivers':JSON.stringify([{id:'d'}])},
  seenUa:{'westmore/db:drivers':Date.parse('2026-12-05T10:00:00+00:00'),'westmore/db:workorders':Date.parse('2026-12-06T00:00:00Z')},fullAt:Date.now(),pending:new Map(),inflight:new Map()},
  cloudApply:(c,k,v)=>applied.push(k),cloudSchedUi:()=>{},cloudSyncLog:e=>logs.push(e),v9Read:()=>[],v9ProfilesFromStorage:()=>{},v9TabUi:()=>{},v9Storage:{},v9Accounts:null};
const logs=[];
const f=new Function(...Object.keys(ctx),code+'\nreturn {cloudResync};');
const {cloudResync}=f(...Object.values(ctx));
(async()=>{await cloudResync();
 const r={build:build.match(/1\.0\.\d+/)[0],requests:reqs,applied,base_now:ctx.cloud.base['westmore/db:workorders'],stats:ctx.cloud.v958,sync_log:logs};
 console.log(JSON.stringify(r,null,1));fs.writeFileSync('real_'+r.build+'.json',JSON.stringify(r,null,1));})();
