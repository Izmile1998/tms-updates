// small helper for the real test database, signed in as the test master account.
// node db.js seed <file.json> | get <company> <key> | del <company> <key> | raw-delete-as <email> <company> <key>
const {createClient}=require('/tmp/claude-0/s/154506341217/scratchpad/pcsrun/sbjs/node_modules/@supabase/supabase-js');const E=require('./env.json');const fs=require('fs');
(async()=>{const [cmd,a,b,c]=process.argv.slice(2);const sb=createClient(E.url,E.anon,{auth:{persistSession:false}});
 const who=(cmd==='raw-delete-as'||cmd==='rpc-as')?a:'izzy@pcs.test';const s=await sb.auth.signInWithPassword({email:who,password:E.pw});if(s.error){console.log(JSON.stringify({error:s.error.message}));return;}
 const me=s.data.user.id;
 if(cmd==='seed'){const rows=JSON.parse(fs.readFileSync(a));for(const r of rows){const x=await sb.from('kv_store').upsert({company:r.company,key:r.key,value:r.value,updated_by:me,updated_at:r.updated_at||new Date().toISOString()},{onConflict:'company,key'});if(x.error){console.log(JSON.stringify({error:x.error.message,key:r.key}));return;}}console.log(JSON.stringify({ok:rows.length}));}
 if(cmd==='get'){const r=await sb.from('kv_store').select('value,updated_at,updated_by').eq('company',a).eq('key',b).maybeSingle();console.log(JSON.stringify(r.error?{error:r.error.message}:r.data));}
 if(cmd==='del'){const r=await sb.from('kv_store').delete().eq('company',a).eq('key',b);console.log(JSON.stringify(r.error?{error:r.error.message}:{ok:1}));}
 if(cmd==='rpc-as'){const r=await sb.rpc(b,JSON.parse(c||'{}'));console.log(JSON.stringify(r.error?{error:r.error.message,code:r.error.code}:{data:r.data}));}
 if(cmd==='raw-delete-as'){const r=await sb.from('kv_store').delete().eq('company',b).eq('key',c);console.log(JSON.stringify(r.error?{error:r.error.message,code:r.error.code}:{ok:1,status:r.status}));}
})();
