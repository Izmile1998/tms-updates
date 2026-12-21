// run the real entry file with stand-ins for Deno, the database and Samsara
let handler;const env={SUPABASE_URL:'u',SUPABASE_ANON_KEY:'anon',SUPABASE_SERVICE_ROLE_KEY:'svc',SAMSARA_API_TOKEN:'tok',SAMSARA_TOKEN_WESTMORE:'tok',SAMSARA_TOKEN:'tok'};
globalThis.Deno={env:{get:k=>env[k]||'tok'},serve:h=>{handler=h;}};
const S={marks:[],applied:[],user:null,master:false,mode:'none',rows:{}};
globalThis.__mk=(url,key,opt)=>{const svc=key==='svc';return {
 auth:{getUser:async()=>S.user?{data:{user:S.user}}:{error:{message:'no'},data:{}}},
 rpc:async(fn,a)=>{if(fn==='fuel_auto_key_ok')return svc?{data:a.k==='GOODKEY'}:{error:{message:'denied'}};if(fn==='fuel_auto_miles_apply'){if(!svc)return {error:{message:'denied'}};S.applied.push(a);(a.marks||[]).forEach(m=>{S.marks=S.marks.filter(x=>x.id!==m.id).concat(m);});return {data:{wrote:a.puts.length,kept:0}};}
  if(fn==='fuel_auto_miles_read'){if(!svc)return {error:{message:'denied'}};S.reads.push('svc-fn');const o={};a.keys.forEach(k=>{if(k==='fuel:fmarks')o[k]=S.marks;else if(k!=='trucks'&&!/^fuel:mdy\d{4}-\d\d-\d\d$/.test(k))S.badKey=k;});return {data:o};}
  if(fn==='is_active')return {data:!!S.user};if(fn==='is_master')return {data:S.master};if(fn==='fuel_mode')return {data:S.mode};return {error:{message:'?'}};},
 from:()=>({select:()=>({eq:()=>({in:async(_k,keys)=>{S.reads.push(svc?'svc-table':'user');if(svc)S.svcTable=true;return {data:keys.filter(k=>k==='fuel:fmarks').map(k=>({key:k,value:S.marks}))};}})})})};};
const day=Date.parse('2026-12-18T15:00:00Z');
globalThis.fetch=async(u)=>{S.sam++;const U=new URL(u);if(U.pathname==='/fleet/vehicles')return {ok:true,status:200,json:async()=>({data:[{id:'v1',name:'Unit 1001'}],pagination:{}})};
 return {ok:true,status:200,json:async()=>({data:[{asset:{id:'v1'},tripStartTime:new Date(day).toISOString(),tripEndTime:new Date(day+3600e3).toISOString(),finalDistanceMeters:160934.4,completionStatus:'completed'}],pagination:{}})};};
await import('./index.ts');
const call=async(h,b)=>{S.reads=[];S.sam=0;const n=S.applied.length;const r=await handler(new Request('http://x/',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer t',...h},body:JSON.stringify(b)}));return {s:r.status,b:await r.json(),saved:S.applied.length-n,sam:S.sam,reads:[...new Set(S.reads)].join()};};
let P=0,F=0;const ok=(n,c,x)=>{c?P++:F++;console.log((c?'PASS ':'FAIL ')+n+(x?'  '+x:''));};const on=v=>{S.marks=S.marks.filter(m=>m.id!=='Z|autoMiles').concat({id:'Z|autoMiles',v:{on:v}});};
let r=await call({'x-pcs-cron-key':'WRONG'},{op:'run',company:'westmore',scheduled:true});ok('schedule call with a wrong key: 403, Samsara not asked, nothing saved',r.s===403&&r.sam===0&&r.saved===0);
r=await call({'x-pcs-cron-key':'GOODKEY'},{op:'run',company:'westmore',scheduled:true});ok('schedule call, switch off: nothing fetched, nothing saved',r.b.reason==='switched-off'&&r.sam===0&&r.saved===0,r.b.reason);
r=await call({'x-pcs-cron-key':'GOODKEY'},{op:'trips',company:'westmore'});ok('schedule key cannot ask for anything but the run',r.s===400&&r.saved===0);
on(true);r=await call({'x-pcs-cron-key':'GOODKEY'},{op:'run',company:'westmore',scheduled:true});ok('schedule call, switch on: fetched and saved through the one database function',r.s===200&&r.b.ok&&r.b.saved===true&&r.saved===1&&r.sam>0&&S.applied.at(-1).puts.length===7&&S.applied.at(-1).puts.filter(p=>p.miles===100&&p.date==='2026-12-18').length===1&&r.b.total===100&&S.applied.at(-1).logrow.by==='Samsara auto',JSON.stringify({trucks:r.b.trucks,changed:r.b.changed,from:r.b.from,to:r.b.to}));
r=await call({'x-pcs-cron-key':'GOODKEY'},{op:'run',company:'westmore',scheduled:true});ok('schedule call again right away still runs (the 05:00 run is never skipped)',r.saved===1);
r=await call({},{op:'run',company:'westmore'});ok('Retry without sign-in: 401',r.s===401&&r.saved===0);
S.user={id:'u1'};S.mode='none';r=await call({},{op:'run',company:'westmore'});ok('Retry by an account that may not see Fuel: 403',r.s===403&&r.saved===0);
S.mode='view';r=await call({},{op:'run',company:'westmore'});ok('Retry within 10 minutes of a good run: answered "recent", Samsara not asked again',r.b.ok&&r.b.recent===true&&r.sam===0&&r.saved===0);
S.marks=S.marks.filter(m=>m.id!=='Z|autoRun');r=await call({},{op:'run',company:'westmore'});ok('Retry by a Fuel user, switch on: runs and saves',r.b.ok&&r.b.saved===true&&r.saved===1&&S.applied.at(-1).logrow.by==='Samsara auto (Retry)');
on(false);S.marks=S.marks.filter(m=>m.id!=='Z|autoRun');r=await call({},{op:'run',company:'westmore'});ok('Retry with the switch off: nothing',r.b.reason==='switched-off'&&r.saved===0&&r.sam===0);
S.master=false;S.mode='edit';r=await call({},{op:'miles',company:'westmore',from:'2026-12-14',to:'2026-12-20'});ok('Fetch now by a non-Master: 403',r.s===403&&r.saved===0&&r.sam===0);
S.master=true;S.mode='view';r=await call({},{op:'miles',company:'westmore',from:'2026-12-14',to:'2026-12-20'});ok('Fetch now by a Master who may not edit this company: 403',r.s===403&&r.saved===0);
S.mode='edit';r=await call({},{op:'miles',company:'westmore',from:'2026-12-14',to:'2026-12-20',preview:true});ok('Preview: nothing saved, stored miles read with the signed-in user\'s permissions only',r.b.ok&&r.b.preview===true&&r.saved===0&&r.reads==='user',r.reads);
r=await call({},{op:'miles',company:'westmore',from:'2026-12-14',to:'2026-12-20'});ok('Fetch now by the Master: saves (works with the automatic switch off)',r.b.ok&&r.b.saved===true&&r.saved===1&&S.applied.at(-1).logrow.by==='Samsara auto (Fetch now)');
r=await call({},{op:'miles',company:'../x',from:'2026-12-14',to:'2026-12-20'});ok('bad company name refused',r.s===400);
ok('in all of the above the server role never read or wrote a table directly, and asked only for Fuel day lists, the Fuel marks and the truck list',!S.svcTable&&!S.badKey,String(S.badKey||''));
console.log(P+' pass / '+F+' fail');
