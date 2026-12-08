const v102DeepEqual=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function v972Ms(ts){const t=Date.parse(ts);return isNaN(t)?0:t;}
function v972Cmp(a,b){return v972Ms(b.ts)-v972Ms(a.ts);}
function v972Sort(ns){return ns.map((n,i)=>({n,i})).sort((x,y)=>v972Cmp(x.n,y.n)||(x.i-y.i)).map(x=>x.n);}
function v972Day(ts){const t=new Date(ts);if(isNaN(t))return '';const p=x=>String(x).padStart(2,'0');return t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate());}
function v972Newest(ns){let best=null,bm=-1;for(const n of ns||[]){const m=v972Ms(n&&n.ts);if(m>bm){bm=m;best=n;}}return best;}
/* mm/dd/yyyy (also m/d/yy, mmddyyyy, yyyy-mm-dd) -> [y,m,d] or null */
function v972Parse(s){s=String(s||'').trim();let m=/^(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{2}|\d{4})$/.exec(s),r=null;if(m){let y=+m[3];if(y<100)y+=2000;r=[y,+m[1],+m[2]];}
 else if((m=/^(\d{2})(\d{2})(\d{4})$/.exec(s)))r=[+m[3],+m[1],+m[2]];else if((m=/^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(s)))r=[+m[1],+m[2],+m[3]];
 if(!r||r[1]<1||r[1]>12||r[2]<1||r[2]>31)return null;const d=new Date(r[0],r[1]-1,r[2]);if(isNaN(d)||d.getDate()!==r[2])return null;return r;}
function v972Mask(inp){inp.addEventListener('input',()=>{if(/[\/\-.]/.test(inp.value))return;const d=inp.value.replace(/[^\d]/g,'').slice(0,8);inp.value=d.length>4?d.slice(0,2)+'/'+d.slice(2,4)+'/'+d.slice(4):d.length>2?d.slice(0,2)+'/'+d.slice(2):d;});}
/* the date box next to Add: empty = now; a date = that day at the current time. undefined = typed date is not valid */
function v972NewTs(nb){const i=nb&&nb.querySelector('.v972-nd');const now=new Date();if(!i||!i.value.trim())return now.toISOString();const r=v972Parse(i.value);
 if(!r){i.classList.add('bad');i.focus();setTimeout(()=>i.classList.remove('bad'),1600);return undefined;}
 return new Date(r[0],r[1]-1,r[2],now.getHours(),now.getMinutes(),now.getSeconds(),now.getMilliseconds()).toISOString();}
function v972NdClear(nb){const i=nb&&nb.querySelector('.v972-nd');if(i)i.value='';}
const v972ND='<input type="text" class="v972-nd" inputmode="numeric" maxlength="10" placeholder="Date: now" title="Date of this entry (mm/dd/yyyy). Leave empty for now." aria-label="Date of the new entry" autocomplete="off">';
function v972Id(){return 'n'+Date.now().toString(36)+Math.random().toString(36).slice(2,7);}
/* no two entries of one record share a time (rows are found by their time) */
function v972Uniq(ns,keep){if(!keep)return;let t=v972Ms(keep.ts);if(!t)return;const used=new Set((ns||[]).filter(n=>n!==keep).map(n=>v972Ms(n.ts)));if(!used.has(t))return;while(used.has(t))t+=1;keep.ts=new Date(t).toISOString();}
/* --- notes merged entry by entry when two computers changed the same record's notes --- */
function v972NKeys(ns){const c={};return (ns||[]).map(n=>{if(n&&n.nid)return 'i|'+n.nid;const b='t|'+(n&&n.user||'')+'|'+(n&&n.text||'');c[b]=(c[b]||0)+1;return b+'|'+c[b];});}
function v972MergeNotes(b,l,r){
 const km=a=>{const k=v972NKeys(a),m=new Map();a.forEach((n,i)=>m.set(k[i],n));return m;};
 const B=km(b||[]),L=km(l||[]),R=km(r||[]),out=[],done=new Set();
 for(const [k,rn] of R){done.add(k);const bn=B.get(k),ln=L.get(k);
  if(ln===undefined){if(bn!==undefined&&v102DeepEqual(rn,bn))continue;out.push(rn);continue;}   /* deleted here (keep it if they changed it) */
  if(bn===undefined||v102DeepEqual(rn,bn)){out.push(ln);continue;}                               /* only we changed it (or both added) */
  if(v102DeepEqual(ln,bn)){out.push(rn);continue;}                                                  /* only they changed it */
  const m=Object.assign({},rn);for(const f of new Set([...Object.keys(ln),...Object.keys(rn)]))if(!v102DeepEqual(ln[f],bn[f]))m[f]=ln[f];out.push(m);}
 for(const [k,ln] of L){if(done.has(k))continue;const bn=B.get(k);if(bn!==undefined&&v102DeepEqual(ln,bn))continue; /* they deleted it */ out.push(ln);}
 return v972Sort(out);}
function v972IsNotes(a){return Array.isArray(a)&&a.every(n=>n&&typeof n==='object'&&!Array.isArray(n)&&'ts' in n&&'text' in n);}
/* work order notes: one text, one stamped entry per block */
function v972WoBlocks(s){const out=[];String(s||'').split('\n').forEach(line=>{if(/^\d{2}\/\d{2}\/\d{4} \d{1,2}:\d{2} [AP]M — /.test(line)||!out.length)out.push(line);else out[out.length-1]+='\n'+line;});return out.filter(x=>x.trim());}
function v972WoKey(x){const m=/(\d+)\/(\d+)\/(\d+) (\d+):(\d+) ([AP])M/.exec(x);if(!m)return -1;let h=(+m[4])%12;if(m[6]==='P')h+=12;return new Date(+m[3],+m[1]-1,+m[2],h,+m[5]).getTime();}
function v972MergeWo(b,l,r){const B=new Set(v972WoBlocks(b)),L=v972WoBlocks(l),R=v972WoBlocks(r),Ls=new Set(L),out=[];
 for(const x of R){if(!Ls.has(x)&&B.has(x))continue;out.push(x);}const Rs=new Set(R);for(const x of L){if(Rs.has(x)||B.has(x))continue;out.push(x);}
 return out.map((x,i)=>({x,i})).sort((a,c)=>(v972WoKey(c.x)-v972WoKey(a.x))||(a.i-c.i)).map(o=>o.x).join('\n');}


let ok=0,bad=0;const t=(n,c,g)=>{if(c)ok++;else{bad++;console.log('FAIL',n,JSON.stringify(g));}};
const N=(ts,text,user,nid)=>Object.assign({ts,text,user:user||'I'},nid?{nid}:{});
const b=[N('2026-11-01T15:00:00.000Z','base')];
// A re-dates, B adds
let r=v972MergeNotes(b,[N('2026-10-20T15:00:00.000Z','base')],[N('2026-11-01T15:00:00.000Z','base'),N('2026-11-02T15:00:00.000Z','new','W','x1')]);
t('redate+add',r.length===2&&r.find(n=>n.text==='base').ts.startsWith('2026-10-20'),r);
// A deletes, B unchanged -> deleted
r=v972MergeNotes(b,[],b);t('delete',r.length===0,r);
// A deletes, B edits text -> keep B (key changes: text) -> B edited note counts as new; base deleted
r=v972MergeNotes(b,[],[N('2026-11-01T15:00:00.000Z','base edited')]);t('delete vs edit keeps edit',r.length===1&&r[0].text==='base edited',r);
// both add different
r=v972MergeNotes(b,b.concat([N('2026-12-01T10:00:00.000Z','a','I','a1')]),b.concat([N('2026-12-01T10:00:01.000Z','b','W','b1')]));t('both add',r.length===3,r);
// same text twice by same user
r=v972MergeNotes([],[N('2026-01-01T00:00:00Z','dup'),N('2026-01-02T00:00:00Z','dup')],[N('2026-01-01T00:00:00Z','dup')]);t('dup texts',r.length===2,r);
// ordering
t('sort mixed',v972Sort([N('2026-03-17T12:00:00','x'),N('2026-03-17T18:30:00.000Z','y')])[0].text==='y');
t('parse',JSON.stringify(v972Parse('10/27/2026'))==='[2026,10,27]'&&v972Parse('02/30/2026')===null&&v972Parse('13/01/2026')===null&&JSON.stringify(v972Parse('10272026'))==='[2026,10,27]');
// WO merge
const s1='12/01/2026 9:00 AM — Izzy: base';
r=v972MergeWo(s1,'12/02/2026 9:00 AM — Izzy: mine\n'+s1,'12/03/2026 9:00 AM — Wade: theirs\n'+s1);t('wo both add',r.split('\n').length===3&&r.startsWith('12/03'),r);
r=v972MergeWo(s1,'','12/03/2026 9:00 AM — Wade: theirs\n'+s1);t('wo delete+add',r==='12/03/2026 9:00 AM — Wade: theirs',r);
r=v972MergeWo(s1,'12/02/2026 9:00 AM — Izzy: multi\n  line two\n'+s1,s1);t('wo multiline',r.split('\n').length===3,r);
// uniq
const ns=[N('2026-01-01T00:00:00.000Z','a'),N('2026-01-01T00:00:00.000Z','b')];v972Uniq(ns,ns[1]);t('uniq',ns[0].ts!==ns[1].ts,ns);
console.log('unit',ok,'pass',bad,'fail');

