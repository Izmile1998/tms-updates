"""1.0.975 - Inspections > Files & Media: "Add Document" with a document type, and files named from the inspection.

- The add button opens an "Add Document" dialog (the same dialog as HR > Drivers > Files & Media): pick the document,
  then the file(s). The dialog shows the name the file will be saved under.
- Names: Inspection Report -> "Dver# <DVER #>", Citation -> "Citation# <citation #>", any other type ->
  "<type> - Dver# <DVER #>", Custom -> "<typed name> - Dver# <DVER #>". The file's own extension is kept. A name that is
  already used on this inspection gets " (2)", " (3)" ...
- Citation: the citation # is filled in from the Citations window (the citation with the same DVER #); with several, the
  box starts empty and lists them to pick from; with none, it is typed. Add stays off until there is a number.
- No DVER # on the inspection: the file keeps its own name (the dialog says so).
- The list shows a Document column. Files uploaded before keep their names (owner, 10 Dec); their Document shows "-".
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

JS = r"""
/* V975D: Inspections > Files & Media: Add Document with type + automatic names */
const V975_DOCS=['Inspection Report','Citation','DataQs Request','DataQs Decision','Court Papers','Repair Receipt','Photo'];
const v975Clean=s=>String(s||'').replace(/[\\\/:*?"<>|\u0000-\u001f]+/g,' ').replace(/\s+/g,' ').trim();
const v975Ext=n=>{const m=/(\.[A-Za-z0-9]{1,8})$/.exec(String(n||''));return m?m[1]:'';};
function v975Cits(dv){const k=String(dv||'').trim().toUpperCase();if(!k)return [];const out=[];
 try{(db.citations||[]).forEach(c=>{if(String(c.dver||'').trim().toUpperCase()===k&&String(c.cit||'').trim()&&!out.includes(String(c.cit).trim()))out.push(String(c.cit).trim());});}catch(e){}return out;}
function v975Base(doc,dv,cit){dv=v975Clean(dv);cit=v975Clean(cit);
 if(doc==='Citation')return cit?'Citation# '+cit:'';
 if(!dv)return '';
 if(doc==='Inspection Report')return 'Dver# '+dv;
 const d=v975Clean(doc);return d?d+' - Dver# '+dv:'';}
function v975Unique(name,taken){const low=name.toLowerCase();if(!taken.has(low))return name;const ext=v975Ext(name),b=ext?name.slice(0,-ext.length):name;
 for(let i=2;i<1000;i++){const t=b+' ('+i+')'+ext;if(!taken.has(t.toLowerCase()))return t;}return name;}
function v975InsDlg(id){const c=v82Get(id);if(!c)return;const host=mdiWindows.get('cit-if:'+id)?.area.querySelector('.v10-files-window');if(!host)return;
 host.querySelector('#v975Dlg')?.remove();const dv=String(c.dver||'').trim(),cits=v975Cits(dv);
 const sh=document.createElement('div');sh.id='v975Dlg';sh.className='v87-dlg-shade v975-dlg';
 sh.innerHTML=`<div class="v87-dlg" role="dialog" aria-modal="true" aria-label="Add document"><div class="v87-dlg-h"><b>Add Document</b><small>DVER ${esc(dv||'(none)')}</small><button type="button" class="c" title="Close" aria-label="Close">✕</button></div><div class="v87-dlg-b"><div class="v87-r2"><label class="dc"><span>Document</span><select name="doc">${V975_DOCS.map(n=>`<option>${n}</option>`).join('')}<option value="__c">Custom…</option></select></label><label class="cu" hidden><span>Name</span><input name="cname" placeholder="e.g. Tow bill" autocomplete="off"></label><label class="ct" hidden><span>Citation #</span><input name="cit" list="v975cl" autocomplete="off" value="${esc(cits.length===1?cits[0]:'')}"><datalist id="v975cl">${cits.map(x=>`<option value="${esc(x)}">`).join('')}</datalist></label><div class="fl"><span>File</span><span class="v87-pick"><button type="button" class="pk">Choose…</button><em>No file</em><input type="file" multiple accept=".pdf,.doc,.docx,.xls,.xlsx,.txt,.csv,image/*,video/*" hidden></span></div></div><div class="v87-r1"><div class="v87-note v975-as"></div><button type="button" class="ok" disabled>+ Add Document</button></div></div></div>`;
 host.style.position='relative';host.appendChild(sh);try{v80Enh(sh);}catch(e){}
 const $=s=>sh.querySelector(s),sel=$('[name=doc]'),cn=$('[name=cname]'),ci=$('[name=cit]'),ok=$('.ok'),note=$('.v975-as'),fi=$('input[type=file]');let files=[];
 const doc=()=>sel.value==='__c'?v975Clean(cn.value):sel.value;
 const plan=()=>{const base=v975Base(doc(),dv,ci.value);const taken=new Set((c.files||[]).map(f=>String(f.name||'').toLowerCase()));
  return files.map(f=>{let n=base?base+v975Ext(f.name):f.name;n=v975Unique(n,taken);taken.add(n.toLowerCase());return n;});};
 const upd=()=>{const isC=sel.value==='Citation';$('.cu').hidden=sel.value!=='__c';$('.ct').hidden=!isC;
  const base=v975Base(doc(),dv,ci.value);let msg='';
  if(isC&&!v975Clean(ci.value))msg='Type the citation #'+(cits.length?'':' (no citation with DVER '+esc(dv||'-')+' in Citations)')+'.';
  else if(sel.value==='__c'&&!doc())msg='Type a name for this document.';
  else if(!base)msg='This inspection has no DVER #: the file keeps its own name.';
  else{const ns=files.length?plan():[base+'.pdf'];msg='Saved as: <b>'+ns.map(esc).join('</b>, <b>')+'</b>'+(files.length?'':' <i>(the file keeps its own extension)</i>');}
  if(isC&&cits.length)msg+='<br><small>'+(cits.length>1?cits.length+' citations have this DVER #: pick one from the list.':'Citation # from Citations (same DVER #). You can change it.')+'</small>';
  note.innerHTML=msg;ok.disabled=!(files.length&&doc()&&(!isC||v975Clean(ci.value)));};
 sel.addEventListener('change',()=>{upd();if(sel.value==='__c')cn.focus();else if(sel.value==='Citation')ci.focus();});cn.addEventListener('input',upd);ci.addEventListener('input',upd);
 $('.pk').onclick=()=>fi.click();fi.onchange=()=>{files=[...fi.files];$('.v87-pick em').textContent=files.length?files.map(f=>f.name).join(', '):'No file';upd();};
 const close=()=>sh.remove();$('.c').onclick=close;
 sh.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();close();}else if(e.key==='Enter'&&!ok.disabled&&e.target.tagName!=='BUTTON'){e.preventDefault();ok.click();}});
 ok.onclick=async()=>{if(ok.disabled)return;ok.disabled=true;const d=doc(),names=plan();
  for(let k=0;k<files.length;k++){const file=files[k],name=names[k];if(file.size>1600000){v13Notice(file.name+': too large (maximum 1.6 MB).','Inspections');continue;}
   try{const data=await new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(String(r.result));r.onerror=rej;r.readAsDataURL(file);});
    const f={name,type:file.type||'application/octet-stream',size:file.size,data,doc:d,orig:file.name,ts:new Date().toISOString()};
    (c.files=c.files||[]).push(f);try{v91Mem.set(name+'|'+file.size,data);}catch(_){}
    if(!save()){cloudFlushNow();c.files.pop();v13Notice('Could not save this file.','Inspections');break;}}catch(err){v13Notice('Unable to read '+file.name,'Inspections');}}
  save();cloudFlushNow();close();v82FilesRender(id);v82Fill();};
 upd();setTimeout(()=>sel.focus(),30);}
window.v975InsDlg=v975InsDlg;
/* Esc with an Add Document dialog open (Inspections, and HR Drivers which uses the same dialog) closes only the dialog;
   the app-wide Esc closed the whole Files & Media window, because the dialog sits inside the window */
window.addEventListener('keydown',function(e){if(e.key!=='Escape'||e.repeat||e.altKey||e.ctrlKey||e.metaKey)return;
 const d=[...document.querySelectorAll('.v87-dlg-shade')].find(x=>x.isConnected&&x.offsetParent!==null&&getComputedStyle(x).visibility!=='hidden');if(!d)return;
 e.preventDefault();e.stopImmediatePropagation();const c=d.querySelector('.v87-dlg-h .c');if(c)c.click();else d.remove();},true);
(function(){const st=document.createElement('style');st.id='v975dCss';st.textContent='.v975-dlg .v975-as b{color:#1d6b4b}.v975-dlg .v975-as small{color:#5b6b7f}.v975-dlg .v975-as i{color:#5b6b7f;font-weight:400}body.v14-dark .v975-dlg .v975-as b{color:#8fe0b9}body.v14-dark .v975-dlg .v975-as small,body.v14-dark .v975-dlg .v975-as i{color:#a9b6c6}.v975-dlg .v87-r2 .ct input{width:140px}.v975-nodoc{color:#8a96a6}';document.head.appendChild(st);})();
"""

def patch(s):
    # the add button opens the dialog
    s = rep(s, " filesPick(id){mdiWindows.get('cit-if:'+id)?.area.querySelector('.v10-files-input')?.click();},",
               " filesPick(id){v975InsDlg(id);},")
    a = "<button type=\"button\" onclick=\"V82.filesPick('${q}')\">${icon('plus')} Upload Files / Photos / Videos</button>"
    s = rep(s, a, "<button type=\"button\" onclick=\"V82.filesPick('${q}')\">${icon('plus')} Add Document</button>")
    # list: Document column, no MIME type column
    s = rep(s, "<div class=\"v10-files-list\"><table><thead><tr><th>File Name</th><th>Type</th><th>Size</th><th>Actions</th></tr></thead><tbody>${list.length?list.map((f,i)=>`<tr class=\"v10-files-row\"><td>${icon(f.type?.startsWith('image/')?'image':'file')} ${esc(f.name||'attachment')}</td><td>${esc(f.type||'File')}</td><td>${Math.round((f.size||0)/1024)} KB</td><td><div class=\"file-actions\"><button type=\"button\" onclick=\"V82.fileView(",
               "<div class=\"v10-files-list\"><table><thead><tr><th>Document</th><th>File Name</th><th>Size</th><th>Actions</th></tr></thead><tbody>${list.length?list.map((f,i)=>`<tr class=\"v10-files-row\"><td>${f.doc?'<b>'+esc(f.doc)+'</b>':'<span class=\"v975-nodoc\">—</span>'}</td><td>${icon(f.type?.startsWith('image/')?'image':'file')} ${esc(f.name||'attachment')}</td><td>${Math.round((f.size||0)/1024)} KB</td><td><div class=\"file-actions\"><button type=\"button\" onclick=\"V82.fileView(")
    i = s.index('/* ---------- V927 / V937: Estimates window')
    assert s.count('V975D') == 0
    return s[:i] + JS + s[i:]
