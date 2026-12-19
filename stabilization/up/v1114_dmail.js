/* V1114: dispute email memory. "Save for this dispute" keeps the edited text on the dispute
   (mailSubj/mailBody); "Add to memory" stores it as a reusable example in db.dispMail with the
   dispute's own details swapped for {placeholders}. New drafts and the AI button follow them. */
const DMM=()=>Array.isArray(db.dispMail)?db.dispMail:(db.dispMail=[]);
const DM_KEYS=['greeting','charge','amount','invoice','unit','date','lessor'];
function dmVals(key){const D=LI.dw[key];if(!D)return null;const d=D.d;
 const iv=INV().find(x=>x.id===d.invId)||INV().find(x=>x.no===d.invNo&&x.lessor===d.lessor);const l=dwMailLine(d,iv);
 const charge=(l&&(l.desc||l.otherNote))||d.desc||'this charge';
 const amount=d.amount!=null?Number(d.amount).toFixed(2):(l&&l.total!=null?Number(l.total).toFixed(2):'');
 const dt=(l&&(l.to||l.from))||(iv&&iv.date)||d.upd||'';const name=d.rep?String(d.rep).trim().split(/\s+/)[0]:'';
 return {greeting:v146Greet()+(name?' '+name:''),charge:String(charge),amount,invoice:String(d.invNo||''),unit:String(d.unit||''),date:dt?us(dt):'',lessor:String(d.lessor||'')};}
const dmRx=x=>String(x).replace(/[.*+?^$()|[\]{}\\]/g,'\\$&');
function dmToTpl(t,v){let s=String(t||'');
 s=s.replace(/^\s*Good (Morning|Afternoon|Evening)[^\n,]*,?/i,'{greeting},');
 const date=[];if(v.date){date.push(v.date);const m=/^(\d\d)\/(\d\d)\/(\d{4})$/.exec(v.date);if(m)date.push(+m[1]+'/'+(+m[2])+'/'+m[3],m[1]+'/'+m[2]+'/'+m[3].slice(2),+m[1]+'/'+(+m[2])+'/'+m[3].slice(2));}
 const amt=[];if(v.amount){amt.push(Number(v.amount).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}),v.amount);}
 const sets=[['charge',v.charge==='this charge'?[]:[v.charge]],['invoice',[v.invoice]],['date',date],['amount',amt],['unit',[v.unit]],['lessor',[v.lessor]]];
 for(const [k,arr] of sets)for(const x of arr){if(!x||String(x).length<2)continue;
  s=s.replace(new RegExp('(?<![A-Za-z0-9{])'+dmRx(x)+'(?![A-Za-z0-9}])','gi'),'{'+k+'}');}
 return s;}
function dmFill(t,v){return String(t||'').replace(/\{(greeting|charge|amount|invoice|unit|date|lessor)\}/g,(_,k)=>v[k]||'');}
function dmIsRed(c){c=String(c||'').trim().toLowerCase();if(!c)return null;if(/^(red|darkred|crimson|firebrick)$/.test(c))return true;
 let r,g,b,m;if((m=/^#([0-9a-f])([0-9a-f])([0-9a-f])$/.exec(c))){r=parseInt(m[1]+m[1],16);g=parseInt(m[2]+m[2],16);b=parseInt(m[3]+m[3],16);}
 else if((m=/^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})/.exec(c))){r=parseInt(m[1],16);g=parseInt(m[2],16);b=parseInt(m[3],16);}
 else if((m=/^rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)/.exec(c))){r=+m[1];g=+m[2];b=+m[3];}else return false;
 return r>150&&g<100&&b<100;}
/* Turns edited / pasted rich text into the app's plain form: **bold**, {{RED:red}}, line breaks.
   Reads only tags and inline colour/weight, so it also works on an inert (never attached) paste. */
function dmH2M(root){const runs=[];const nl=()=>{if(runs.length&&!runs[runs.length-1].nl)runs.push({nl:1,hard:0});};
 const walk=(n,b,r)=>{for(const c of n.childNodes){
  if(c.nodeType===3){const t=c.nodeValue.replace(/\u00a0/g,' ').replace(/[\r\n\t ]+/g,' ');if(t)runs.push({t,b,r});continue;}
  if(c.nodeType!==1)continue;const tag=c.tagName;if(/^(STYLE|SCRIPT|HEAD|TITLE|META|LINK|IMG|SVG|OBJECT|IFRAME)$/i.test(tag))continue;
  if(tag==='BR'){runs.push({nl:1,hard:1});continue;}
  let b2=b,r2=r;if(/^(B|STRONG)$/.test(tag))b2=true;const st=c.style||{};
  if(st.fontWeight){const w=st.fontWeight;b2=w==='bold'||w==='bolder'||parseInt(w,10)>=600;}
  const col=st.color||(tag==='FONT'?c.getAttribute('color'):'');const ir=dmIsRed(col);if(ir!==null)r2=ir;
  const blk=/^(DIV|P|LI|TR|H[1-6]|BLOCKQUOTE|UL|OL|TABLE)$/.test(tag);
  if(blk)nl();const n0=runs.length;walk(c,b2,r2);
  if(blk){if(runs.length===n0||!runs[runs.length-1].nl)runs.push({nl:1,hard:0});}}};
 walk(root,false,false);
 let out='',i=0;while(i<runs.length){const x=runs[i];if(x.nl){out+='\n';i++;continue;}
  let t=x.t;i++;while(i<runs.length&&!runs[i].nl&&runs[i].b===x.b&&runs[i].r===x.r){t+=runs[i].t;i++;}
  const m=/^(\s*)([\s\S]*?)(\s*)$/.exec(t);if(!m[2]){out+=t;continue;}
  out+=m[1]+(x.r?'{{RED:'+m[2]+'}}':x.b?'**'+m[2]+'**':m[2])+m[3];}
 return out.split('\n').map(l=>l.replace(/ +/g,' ').trim()).join('\n').replace(/\n{3,}/g,'\n\n').trim();}
function dmPick(v){const A=DMM();if(!A.length)return null;const w=x=>String(x||'').toLowerCase().match(/[a-z]{4,}/g)||[];const cw=new Set(w(v.charge));
 let best=null,bs=-1;A.forEach((m,i)=>{const sc=(m.lessor&&m.lessor===v.lessor?2:0)+(w(m.charge).some(x=>cw.has(x))?4:0)+i/1000;if(sc>bs){bs=sc;best=m;}});return best;}
function dwMailDraft(key){const std=dwMailDraft0(key);if(!std)return null;const D=LI.dw[key],d=D.d;
 if(d.mailBody)return {subject:d.mailSubj||std.subject,body:d.mailBody,src:'saved'};
 const v=dmVals(key),m=dmPick(v);
 if(m&&m.body)return {subject:dmFill(m.subj,v)||std.subject,body:dmFill(m.body,v),src:'mem',name:m.name||''};
 return std;}
function dmAIEx(){return DMM().slice(-3).reverse().map(m=>String(m.body||'').slice(0,1500)).filter(Boolean);}
function dmAIQ(){const ex=dmAIEx(),q='Write or improve this dispute email.';if(!ex.length)return q;
 return q+'\n\nFollow the wording, structure and tone of these emails that the user wrote and saved as examples. Words in {braces} stand for the details of each dispute; use this dispute\'s own details instead. Keep ** around bold text and {{RED:...}} around red text.\n\n'+ex.map((e,i)=>'EXAMPLE '+(i+1)+':\n'+e).join('\n\n');}
const DM_CSS=`<style>
.dmail-wrap{position:relative}
.dmail-wrap .dmail-strip{display:none;align-items:center;gap:8px;padding:7px 14px;background:#fff8e6;border-bottom:1px solid #f0dfae;font-size:12px;color:#7a5b12;flex-shrink:0;flex-wrap:wrap}
.dmail-wrap .dmail-strip.on{display:flex}
.dmail-wrap .dmail-strip.info{background:#f3f6fa;border-bottom-color:#dfe5ec;color:#5b6676}
.dmail-wrap .dmail-strip.good{background:#e8f6ee;border-bottom-color:#b9e0c9;color:#1e6f42}
.dmail-wrap .dmail-strip .dm-msg{flex:1;min-width:120px}
.dmail-wrap .dmail-strip .dmail-btn{padding:5px 10px}
.dmail-wrap .dmail-strip .dm-pri{color:#2f6fb5;border-color:#aecbed;background:#eaf2fc}
.dmail-wrap .dmail-strip .dm-pri:hover{background:#dbe9fa}
.dmail-wrap .dmail-strip input{flex:1;min-width:140px;border:1px solid #cfd6de;border-radius:6px;padding:5px 8px;font:12.5px inherit;color:#1f2733;background:#fff}
.dmail-wrap .dm-pop{display:none;position:absolute;right:14px;top:60px;width:340px;max-width:calc(100% - 28px);max-height:calc(100% - 80px);overflow:auto;background:#fff;border:1px solid #cfd6de;border-radius:9px;box-shadow:0 10px 28px rgba(20,30,50,.22);font-size:12.5px;color:#1f2733;z-index:5}
.dmail-wrap .dm-pop.on{display:block}
.dmail-wrap .dm-pop-h{padding:9px 12px;font-weight:700;background:#f6f8fa}
.dmail-wrap .dm-row{display:flex;align-items:center;gap:8px;padding:9px 12px;border-top:1px solid #eef1f4}
.dmail-wrap .dm-row .dm-t{flex:1;min-width:0}
.dmail-wrap .dm-row .dm-n{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dmail-wrap .dm-row .dm-s,.dmail-wrap .dm-foot{color:#7a8798;font-size:11.5px}
.dmail-wrap .dm-foot{padding:8px 12px;border-top:1px solid #eef1f4}
.dmail-wrap .dm-row .dmail-btn{padding:4px 9px}
.dmail-wrap .dm-del{border:0;background:none;color:#b0353c;cursor:pointer;font-size:14px;padding:2px 4px;border-radius:5px}
.dmail-wrap .dm-del:hover{background:#fdeef0}
</style>`;
const DM_MEM_ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>';
const DM_ADD_ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/><path d="M12 7v6M9 10h6"/></svg>';
const DM_SAVE_ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8M7 3v5h8"/></svg>';
function dwMail(key){
 const D=LI.dw[key];let draft=dwMailDraft(key);if(!draft||!D)return;
 const mkey='dmail:'+key;
 if(mdiWindows.has(mkey)){mdiFocus(mkey);return;}
 const wrap=document.createElement('div');wrap.className='dept-panel dmail-wrap';wrap.style.cssText='display:flex;flex-direction:column;height:100%';
 wrap.innerHTML=`${DMAIL_CSS}${DM_CSS}<div class="dmail-bar">
  <div class="dmail-subjwrap"><label>Subject</label><input type="text" class="dmail-subj" value="${esc(draft.subject)}"></div>
  <button type="button" class="dmail-btn dmail-copy" title="Copy to clipboard">${DMAIL_COPY_ICON}<span class="dmail-btn-lbl">Copy</span></button>
  <button type="button" class="dmail-btn dmail-ai" title="Improve with AI">${DMAIL_AI_ICON}<span class="dmail-btn-lbl">AI</span></button>
  <button type="button" class="dmail-btn dmail-mem" title="Emails you added to memory">${DM_MEM_ICON}<span class="dmail-btn-lbl"></span></button>
 </div>
 <div class="dmail-strip"></div>
 <div class="dmail-body" contenteditable="true">${v146M2H(draft.body)}</div>
 <div class="dmail-err"></div><div class="dm-pop"></div>`;
 mdiCreate(mkey,'Dispute email',wrap,{owner:key,kind:'viewer',width:660,height:500});
 const subjEl=wrap.querySelector('.dmail-subj'),bodyEl=wrap.querySelector('.dmail-body'),errEl=wrap.querySelector('.dmail-err'),strip=wrap.querySelector('.dmail-strip'),pop=wrap.querySelector('.dm-pop'),memBtn=wrap.querySelector('.dmail-mem');
 const cur=()=>({s:subjEl.value.trim(),b:dmH2M(bodyEl)});
 let base=cur(),src=draft.src||'',srcName=draft.name||'';
 const memLbl=()=>{memBtn.querySelector('.dmail-btn-lbl').textContent='My emails ('+DMM().length+')';};memLbl();
 const btn=(cls,icon,txt)=>'<button type="button" class="dmail-btn '+cls+'">'+icon+'<span>'+txt+'</span></button>';
 const show=(kind,msg,html)=>{strip.className='dmail-strip on'+(kind?' '+kind:'');strip.innerHTML='<span class="dm-msg">'+esc(msg)+'</span>'+(html||'');wire();};
 const hide=()=>{strip.className='dmail-strip';strip.innerHTML='';};
 const fill=dr=>{subjEl.value=dr.subject;bodyEl.innerHTML=v146M2H(dr.body);base=cur();src=dr.src||'';srcName=dr.name||'';rest();};
 const rest=()=>{if(src==='saved')show('info','Your saved email for this dispute.',btn('dm-std','','Back to standard'));
  else if(src==='mem')show('info','Based on your saved email "'+srcName+'".',btn('dm-std','','Use standard'));else hide();};
 const changed=()=>{const c=cur();if(c.s===base.s&&c.b===base.b){rest();return;}
  if(strip.querySelector('.dm-name'))return;
  show('','You changed this email.',btn('dm-save',DM_SAVE_ICON,'Save for this dispute')+btn('dm-add dm-pri',DM_ADD_ICON,'Add to memory'));};
 const saveDisp=()=>{const c=cur();if(!c.b){show('','The email is empty. Nothing was saved.');return false;}
  const d=D.d;d.mailSubj=c.s;d.mailBody=c.b;const o=DSP().find(x=>x.id===d.id);base=c;src='saved';
  if(o){o.mailSubj=c.s;o.mailBody=c.b;save();cloudFlushNow();show('good','Saved for this dispute.',btn('dm-add dm-pri',DM_ADD_ICON,'Add to memory'));}
  else show('good','Kept. It is stored when you save the dispute.',btn('dm-add dm-pri',DM_ADD_ICON,'Add to memory'));return true;};
 const askName=()=>{const v=dmVals(key);const c=cur();if(!c.b){show('','The email is empty. Nothing was added.');return;}
  const def=String(v.charge==='this charge'?'Dispute email':v.charge).toLowerCase().replace(/\b[a-z]/g,x=>x.toUpperCase()).slice(0,40);
  strip.className='dmail-strip on';strip.innerHTML='<span>Name it:</span><input type="text" class="dm-name" maxlength="60">'+btn('dm-addgo dm-pri',DM_ADD_ICON,'Add')+btn('dm-cancel','','Cancel');
  const inp=strip.querySelector('.dm-name');inp.value=def;wire();inp.focus();inp.select();
  inp.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();addMem();}else if(e.key==='Escape'){e.preventDefault();e.stopPropagation();changed();if(!strip.classList.contains('on'))rest();}};};
 const addMem=()=>{const inp=strip.querySelector('.dm-name');const name=(inp&&inp.value.trim())||'Dispute email';const v=dmVals(key),c=cur();
  DMM().push({id:'dm'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),name:name.slice(0,60),lessor:v.lessor,charge:v.charge,subj:dmToTpl(c.s,v),body:dmToTpl(c.b,v),by:D.d.member||'',at:today()});
  save();cloudFlushNow();memLbl();
  const same=c.s===base.s&&c.b===base.b;show('good','Added to memory as "'+name+'".',same?'':btn('dm-save',DM_SAVE_ICON,'Save for this dispute'));};
 const std=()=>{const d=D.d;if(src==='saved'){delete d.mailSubj;delete d.mailBody;const o=DSP().find(x=>x.id===d.id);if(o&&(o.mailBody||o.mailSubj)){delete o.mailSubj;delete o.mailBody;save();cloudFlushNow();}fill(dwMailDraft(key));}
  else fill(dwMailDraft0(key));};
 function wire(){const q=c=>strip.querySelector('.'+c);
  if(q('dm-save'))q('dm-save').onclick=saveDisp;if(q('dm-add'))q('dm-add').onclick=askName;if(q('dm-addgo'))q('dm-addgo').onclick=addMem;
  if(q('dm-cancel'))q('dm-cancel').onclick=()=>{strip.innerHTML='';changed();};if(q('dm-std'))q('dm-std').onclick=std;}
 const popPaint=()=>{const A=DMM().slice().reverse();
  pop.innerHTML='<div class="dm-pop-h">My saved emails</div>'+(A.length?A.map(m=>'<div class="dm-row" data-id="'+esc(m.id)+'"><div class="dm-t"><div class="dm-n" title="'+esc(m.name||'')+'">'+esc(m.name||'Dispute email')+'</div><div class="dm-s">'+esc([m.lessor,m.at?'added '+us(m.at):''].filter(Boolean).join(' \u00b7 '))+'</div></div><button type="button" class="dmail-btn dm-use">Use</button><button type="button" class="dm-del" title="Remove from memory">\u2715</button></div>').join('')+'<div class="dm-foot">New dispute emails and the AI button follow these.</div>'
   :'<div class="dm-foot">Nothing saved yet. Edit or paste an email, then press "Add to memory".</div>');
  pop.querySelectorAll('.dm-row').forEach(row=>{const id=row.dataset.id;
   row.querySelector('.dm-use').onclick=()=>{const m=DMM().find(x=>x.id===id);if(!m)return;const v=dmVals(key);pop.classList.remove('on');
    subjEl.value=dmFill(m.subj,v)||subjEl.value;bodyEl.innerHTML=v146M2H(dmFill(m.body,v));changed();};
   row.querySelector('.dm-del').onclick=()=>{const m=DMM().find(x=>x.id===id);if(!m)return;
    v11Ask('Remove saved email','Remove "'+(m.name||'Dispute email')+'" from memory? Emails already saved on a dispute keep their text.',()=>{db.dispMail=DMM().filter(x=>x.id!==id);save();cloudFlushNow();memLbl();popPaint();});};});};
 memBtn.onclick=e=>{e.stopPropagation();if(pop.classList.contains('on'))pop.classList.remove('on');else{popPaint();pop.classList.add('on');}};
 wrap.addEventListener('mousedown',e=>{if(pop.classList.contains('on')&&!pop.contains(e.target)&&!memBtn.contains(e.target))pop.classList.remove('on');});
 bodyEl.addEventListener('input',changed);subjEl.addEventListener('input',changed);
 bodyEl.addEventListener('paste',e=>{const cd=e.clipboardData;if(!cd)return;const h=cd.getData('text/html'),t=cd.getData('text/plain');if(!h&&!t)return;e.preventDefault();let md='';
  if(h){try{const doc=new DOMParser().parseFromString(h,'text/html');md=dmH2M(doc.body);}catch(x){md='';}}
  if(!md)md=String(t||'').replace(/\r/g,'').trim();
  try{document.execCommand('insertHTML',false,v146M2H(md));}catch(x){bodyEl.innerHTML+=v146M2H(md);}changed();});
 wrap.querySelector('.dmail-copy').onclick=function(){dwMailDoCopy(subjEl,bodyEl,this);};
 wrap.querySelector('.dmail-ai').onclick=async function(){await dwMailDoAI(key,subjEl,bodyEl,this,errEl);changed();};
 rest();
}
