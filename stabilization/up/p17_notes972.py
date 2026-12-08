"""1.0.972 - Note dates and sync, on top of 1.0.971 (owner's report of 8 Dec 2026: citation notes jumped to today's
date after Add; the sync log showed Citations and Estimate templates saved every few seconds with nothing changed).

(1) Sync: a list was uploaded again on every save when this computer's copy had the same content as the last synced
    copy but its fields in a different order (the database returns fields in its own order). The copies are now
    compared by content when their texts differ but have the same length, and after an upload that changed nothing
    the computer's own text is kept as the synced copy. Result: an upload only when something really changed.
    Estimates had the same text comparison: every save rewrote every estimate whose stored copy had another field
    order, which made the other computer ask "also changed on another computer" and a refresh right after typing
    could miss the change. Now compared by content too.
(2) Notes (Citations and the notes of inspections / truck chain records shown with them, Invoice disputes):
    - every entry keeps its own full date and time; adding an entry never changes the others;
    - a new entry can be given a date (empty = now); the entry gets that day with the current time;
    - one entry's date can be changed on its own (calendar button), a whole day's group as before;
    - groups newest first, entries newest first inside a day, always by real time (old imported entries stored
      without a time zone sorted wrongly as text before);
    - "Last update" is the local day of the newest entry (it used the UTC day, one day late for evening entries);
    - two computers editing the notes of the same record at once: entries are merged one by one (an added entry, an
      edited entry and a re-dated entry all survive) instead of one whole list replacing the other.
(3) Work order notes: a new entry can be given a date too; entries added on two computers at once are both kept.
"""
import os, json

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

CSS = r"""
.v972-nd{flex:0 0 86px;width:86px;height:28px;box-sizing:border-box;border:1px solid #a9a9a9;padding:2px 5px;font:12px Tahoma,Arial,sans-serif;margin-right:4px}
.v80-pop .v972-nd,.li-notep .v972-nd{height:36px;border-radius:18px;padding:0 10px;border-color:#cdd8e6;background:#f6f8fb}
body.v14-dark .v972-nd{background:#0f1b2d;border-color:#3b567d;color:#d6e0ee}
.v972-nd.bad{outline:2px solid #d9382d}
.v30-n .v94-ded{display:inline-flex;gap:3px;align-items:center}
.v30-n .v94-ded input{width:86px;font:12px Tahoma,Arial,sans-serif;padding:1px 4px}
"""

JS = r"""
/* ===== V972: note dates and sync ===== */
(function(){const st=document.createElement('style');st.id='v972-css';st.textContent=__CSS972__;(document.head||document.documentElement).appendChild(st);})();
function v972Same(a,b){if(a===b)return true;if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;try{return v102DeepEqual(JSON.parse(a),JSON.parse(b));}catch(e){return false;}}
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
 /* only stamped note entries are combined; a hand-edited text changed on both computers stays a conflict */
 const st=x=>/^\d{2}\/\d{2}\/\d{4} \d{1,2}:\d{2} [AP]M — /.test(x);for(const x of [...L,...R,...B])if(!(B.has(x)&&Ls.has(x)&&R.includes(x))&&!st(x))return undefined;
 for(const x of R){if(!Ls.has(x)&&B.has(x))continue;out.push(x);}const Rs=new Set(R);for(const x of L){if(Rs.has(x)||B.has(x))continue;out.push(x);}
 return out.map((x,i)=>({x,i})).sort((a,c)=>(v972WoKey(c.x)-v972WoKey(a.x))||(a.i-c.i)).map(o=>o.x).join('\n');}
/* --- per-entry date change (Citations family and Invoice disputes) --- */
function v972Ctx(nb){if(!nb)return null;const id=nb.dataset.id;
 if(nb.classList.contains('li-nb')){const d=(Array.isArray(db.leaseDisp)?db.leaseDisp:[]).find(x=>x.id===id);if(!d)return null;return {rec:d,done:()=>{const nw=v972Newest(d.notes);if(nw&&v972Day(nw.ts))d.upd=v972Day(nw.ts);try{window.LI.notesRefresh(id);}catch(e){}save();try{cloudFlushNow();}catch(e){}try{if(typeof paint==='function')paint();}catch(e){}}};}
 const c=typeof v80Get==='function'?v80Get(id):null;if(!c)return null;return {rec:c,done:()=>{v80Save();v80NotesRefresh(id);}};}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.v80-nb .v30-n .v972-dt');if(!b)return;e.stopPropagation();e.preventDefault();
 const row=b.closest('.v30-n'),nb=row.closest('.v80-nb'),X=v972Ctx(nb);if(!X)return;const n=(X.rec.notes||[]).find(x=>x.ts===row.dataset.ts);if(!n)return;
 const hd=row.querySelector('.v30-h');if(!hd||row.querySelector('.v94-ded'))return;const t=new Date(n.ts);if(isNaN(t))return;const p2=x=>String(x).padStart(2,'0');
 const ed=document.createElement('span');ed.className='v94-ded';ed.innerHTML='<input type="text" inputmode="numeric" maxlength="10" placeholder="mm/dd/yyyy" autocomplete="off" aria-label="Date of this entry" value="'+p2(t.getMonth()+1)+'/'+p2(t.getDate())+'/'+t.getFullYear()+'"><button type="button" class="ok" title="Save date">✓</button><button type="button" class="no" title="Cancel">✕</button>';
 hd.style.display='none';row.insertBefore(ed,hd);const inp=ed.querySelector('input');v972Mask(inp);inp.focus();inp.select();
 const close=()=>{ed.remove();hd.style.display='';};
 const apply=()=>{const r=v972Parse(inp.value);if(!r){inp.style.outline='2px solid #d9382d';setTimeout(()=>inp.style.outline='',1400);return;}
  const nt=new Date(r[0],r[1]-1,r[2],t.getHours(),t.getMinutes(),t.getSeconds(),t.getMilliseconds()).toISOString();if(v972Day(nt)===v972Day(n.ts)){close();return;}
  n.ts=nt;v972Uniq(X.rec.notes,n);X.done();};
 inp.addEventListener('keydown',ev=>{ev.stopPropagation();if(ev.key==='Enter'){ev.preventDefault();apply();}else if(ev.key==='Escape'){ev.preventDefault();close();}});
 ed.querySelector('.ok').onclick=ev=>{ev.stopPropagation();apply();};ed.querySelector('.no').onclick=ev=>{ev.stopPropagation();close();};ed.addEventListener('click',ev=>ev.stopPropagation());},true);
/* the date box next to Add gets the mm/dd/yyyy typing help wherever it appears */
document.addEventListener('focusin',e=>{const i=e.target;if(i&&i.classList&&i.classList.contains('v972-nd')&&!i._v972){i._v972=1;v972Mask(i);
 i.addEventListener('keydown',ev=>{if(ev.key==='Enter'){ev.preventDefault();const b=i.parentElement&&i.parentElement.querySelector('.v30-addnote');if(b)b.click();}});}},true);
"""

DT_BTN = "<button type=\"button\" class=\"v30-t v972-dt\" title=\"Change the date of this entry\" aria-label=\"Change date\">"


def patch(s):
    # (1) sync: same content in a different field order is not a change
    s = rep(s, "{const cur=JSON.stringify(it.value),bs=cloud.base[id];if(cur===bs){",
               "{const cur=JSON.stringify(it.value),bs=cloud.base[id];if(cur!==bs&&bs&&cur.length===bs.length){try{if(v102DeepEqual(it.value,JSON.parse(bs)))cloud.base[id]=cur;}catch(e){}}if(cur===cloud.base[id]){")
    s = rep(s, "   cloud.base[id]=JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);",
               "   cloud.base[id]=(Array.isArray(merged)&&Array.isArray(it.value)&&v102DeepEqual(merged,it.value))?JSON.stringify(it.value):JSON.stringify(merged);(cloud.baseAt||(cloud.baseAt={}))[id]=Date.now();cloudSeen(id,cloud.v958At&&cloud.v958At[id]);")
    # (1b) Estimates: a saved estimate / template / price compared with its server copy by content, not text
    s = rep(s, "if(r&&estRecPay(r)===JSON.stringify({e:it.e,w:it.w||null}))continue;", "if(r&&v972Same(estRecPay(r),JSON.stringify({e:it.e,w:it.w||null})))continue;")
    s = rep(s, "if(known&&estRecPay(known)===pay)return;", "if(known&&v972Same(estRecPay(known),pay))return;")
    s = rep(s, "if(r&&estRecPay(r)===pay)continue;", "if(r&&v972Same(estRecPay(r),pay))continue;")
    s = rep(s, "if(base.get(k)===j)continue;", "if(v972Same(base.get(k),j))continue;")
    # (2) notes merged entry by entry (work order notes block by block)
    s = rep(s, "     const localChanged=!v102DeepEqual(lf,bf),remoteChanged=!v102DeepEqual(rf,bf);\n     if(localChanged&&!remoteChanged)merged[fld]=v[fld];",
               "     if(fld==='notes'&&typeof v972MergeNotes==='function'&&!v102DeepEqual(lf,bf)&&!v102DeepEqual(rf,bf)&&!v102DeepEqual(lf,rf)){\n"
               "      if(v972IsNotes(lf)&&v972IsNotes(rf)&&(bf===undefined||v972IsNotes(bf))){merged[fld]=v972MergeNotes(bf||[],lf,rf);continue;}\n"
               "      if(key==='db:workorders'&&typeof lf==='string'&&typeof rf==='string'&&(bf===undefined||typeof bf==='string')){const mw=v972MergeWo(bf||'',lf,rf);if(mw!==undefined){merged[fld]=mw;continue;}}}\n"
               "     const localChanged=!v102DeepEqual(lf,bf),remoteChanged=!v102DeepEqual(rf,bf);\n     if(localChanged&&!remoteChanged)merged[fld]=v[fld];")
    # (2) order by real time; Last update = local day of the newest entry
    s = rep(s, "function v80PopBody(c){const ns=(c.notes||[]).slice().sort((a,b)=>String(b.ts).localeCompare(String(a.ts)));",
               "function v80PopBody(c){const ns=v972Sort((c.notes||[]).slice());")
    s = rep(s, "function dispNoteBody(d){const ns=(d.notes||[]).slice().sort((a,b)=>String(b.ts).localeCompare(String(a.ts)));",
               "function dispNoteBody(d){const ns=v972Sort((d.notes||[]).slice());")
    s = rep(s, "function v80Upd(c){const n=(c.notes||[]).reduce((a,x)=>x.ts>a?x.ts:a,'');if(c.lastUpdSet&&c.lastUpd&&(!n||n<=c.lastUpdSet))return c.lastUpd;return n?n.slice(0,10):(c.lastUpd||'');}",
               "function v80Upd(c){const nn=v972Newest(c.notes),n=nn?nn.ts:'';if(c.lastUpdSet&&c.lastUpd&&(!n||v972Ms(n)<=v972Ms(c.lastUpdSet)))return c.lastUpd;return n?(v972Day(n)||String(n).slice(0,10)):(c.lastUpd||'');}")
    s = rep(s, "function dispSyncUpd(d){const ns=d.notes||[];if(!ns.length)return;let latest=ns[0];for(const n of ns){if(String(n.ts)>String(latest.ts))latest=n;}",
               "function dispSyncUpd(d){const ns=d.notes||[];if(!ns.length)return;let latest=v972Newest(ns)||ns[0];")
    # (2) per-entry date button (both note boards)
    s = rep(s, "<span class=\"v30-tools\"><button type=\"button\" class=\"v30-t v30-ed\" title=\"Edit note\" aria-label=\"Edit note\">${v80Ic('pcs-edit')}</button>",
               "<span class=\"v30-tools\">" + DT_BTN + "${v80Ic('pcs-gear').replace('pcs-gear','pcs-cal972')}</button><button type=\"button\" class=\"v30-t v30-ed\" title=\"Edit note\" aria-label=\"Edit note\">${v80Ic('pcs-edit')}</button>")
    s = rep(s, "<span class=\"v30-tools\"><button type=\"button\" class=\"v30-t v30-ed\" title=\"Edit note\" aria-label=\"Edit note\">${dispNoteIc('pcs-edit')}</button>",
               "<span class=\"v30-tools\">" + DT_BTN + "${dispNoteIc('pcs-cal972')}</button><button type=\"button\" class=\"v30-t v30-ed\" title=\"Edit note\" aria-label=\"Edit note\">${dispNoteIc('pcs-edit')}</button>")
    # (2) date box for a new entry, and the new entry uses it
    s = rep(s, "<div class=\"v30-noteadd\"><textarea class=\"v30-notein\" rows=\"1\" ></textarea><button type=\"button\" class=\"v30-addnote\" title=\"Add note (Ctrl+Enter)\" onclick=\"V80.addNote('${q}',this)\">",
               "<div class=\"v30-noteadd\"><textarea class=\"v30-notein\" rows=\"1\" ></textarea>${v972ND}<button type=\"button\" class=\"v30-addnote\" title=\"Add note (Ctrl+Enter)\" onclick=\"V80.addNote('${q}',this)\">")
    s = rep(s, "  (c.notes=c.notes||[]).push({ts:new Date().toISOString(),text:t,user:v80UName(typeof activeUser!=='undefined'?activeUser:'')||'User'});ta.value='';v80NotesRefresh(id);v80Save();ta.focus();},",
               "  const ts=v972NewTs(nb);if(ts===undefined)return;const nn={ts,text:t,user:v80UName(typeof activeUser!=='undefined'?activeUser:'')||'User',nid:v972Id()};(c.notes=c.notes||[]).push(nn);v972Uniq(c.notes,nn);ta.value='';v972NdClear(nb);v80NotesRefresh(id);v80Save();ta.focus();},")
    s = rep(s, "const ta=p.querySelector('.v30-notein'),c=v80Get(v80PopId);if(ta&&c&&ta.value.trim()){(c.notes=c.notes||[]).push({ts:new Date().toISOString(),text:ta.value.trim(),user:v80UName(typeof activeUser!=='undefined'?activeUser:'')||'User'});ta.value='';v80Save();}",
               "const ta=p.querySelector('.v30-notein'),c=v80Get(v80PopId);if(ta&&c&&ta.value.trim()){const ts=v972NewTs(p)||new Date().toISOString();const nn={ts,text:ta.value.trim(),user:v80UName(typeof activeUser!=='undefined'?activeUser:'')||'User',nid:v972Id()};(c.notes=c.notes||[]).push(nn);v972Uniq(c.notes,nn);ta.value='';v972NdClear(p);v80Save();}")
    s = rep(s, "<textarea class=\"v30-notein\" rows=\"1\" placeholder=\"Type a note. Enter = new line, Ctrl+Enter = add\"></textarea><button type=\"button\" class=\"v30-addnote\" title=\"Add note (Ctrl+Enter)\" onclick=\"LI.addNote(",
               "<textarea class=\"v30-notein\" rows=\"1\" placeholder=\"Type a note. Enter = new line, Ctrl+Enter = add\"></textarea>${v972ND}<button type=\"button\" class=\"v30-addnote\" title=\"Add note (Ctrl+Enter)\" onclick=\"LI.addNote(")
    s = rep(s, "  (d.notes=d.notes||[]).push({ts:new Date().toISOString(),text:t,user:v30UserName()});ta.value='';dispSyncUpd(d);",
               "  const ts=v972NewTs(nb);if(ts===undefined)return;const nn={ts,text:t,user:v30UserName(),nid:v972Id()};(d.notes=d.notes||[]).push(nn);v972Uniq(d.notes,nn);ta.value='';v972NdClear(nb);dispSyncUpd(d);")
    # (3) work orders: date box for a new entry
    s = rep(s, " add.append(inp,btn);fs.append(log,add);\n const RE=/^(\\d{2}\\/\\d{2}\\/\\d{4} \\d{1,2}:\\d{2} [AP]M) — (.+?): (.*)$/;",
               " const ndw=document.createElement('span');ndw.innerHTML=v972ND;const nd=ndw.firstChild;add.append(inp,nd,btn);fs.append(log,add);\n const RE=/^(\\d{2}\\/\\d{2}\\/\\d{4} \\d{1,2}:\\d{2} [AP]M) — (.+?): (.*)$/;")
    s = rep(s, " const addNote=()=>{const t=inp.value.trim();if(!t)return;const entry=v30Stamp()+' — '+v30UserName()+': '",
               " const addNote=()=>{const t=inp.value.trim();if(!t)return;const ts=v972NewTs(add);if(ts===undefined)return;v972NdClear(add);const entry=v972Stamp(ts)+' — '+v30UserName()+': '")
    s = rep(s, "function v30UserName(){",
               "function v972Stamp(ts){const n=new Date(ts);const p=x=>String(x).padStart(2,'0');let h=n.getHours();const ap=h>=12?'PM':'AM';h=h%12||12;return p(n.getMonth()+1)+'/'+p(n.getDate())+'/'+n.getFullYear()+' '+h+':'+p(n.getMinutes())+' '+ap;}\nfunction v30UserName(){")
    # calendar icon (outline, like the other toolbar icons)
    s = rep(s, '<symbol id="pcs-edit"', '<symbol id="pcs-cal972" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="15.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3.5 10h17M8 3v4M16 3v4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol><symbol id="pcs-edit"')
    # the module itself, early in the main script (functions are used later, at run time)
    s = rep(s, "function v30Stamp(){", JS.replace('__CSS972__', json.dumps(CSS)) + "\nfunction v30Stamp(){")
    s = s.replace("${v80Ic('pcs-gear').replace('pcs-gear','pcs-cal972')}", "${v80Ic('pcs-cal972')}")
    assert s.count('V972: note dates') == 1
    return s
