/* ===== V1111: Work Order - switch a saved work order between Truck and Trailer; unsaved changes block Complete =====
   No storage change: the work order keeps its two existing fields (unitType, unit), written by the normal Save. */
(function(){
'use strict';
if(window.V1111)return;window.V1111=1;
const edForm=()=>{const w=mdiWindows.get('editor');return w&&(w.embedInner||w.el).querySelector('form.wo-form');};
const recOf=form=>{const id=String((form.querySelector('#wo_id')||{}).value||'');return id?db.workorders.find(w=>String(w.id)===id):null;};
const done=form=>{const r=recOf(form);return !!(r&&r.status==='Completed');};
const dirty=form=>form._v29Base!==undefined&&v29Snap(form)!==form._v29Base;

/* 1. Unit Type stays changeable, except on a completed work order (its service is already posted to that unit). */
{const prev=v30LockType;
v30LockType=function(form,lock){
 const d=done(form);prev.call(this,form,d);
 const sel=form.querySelector('#v9_wo_unit_type');if(!sel)return;
 if(d)sel.title='A completed work order keeps its unit type. Set Status back to Open first.';
 if(!sel._v1111){sel._v1111=1;sel._v1111val=sel.value;}
};}

/* 2. Changing the type asks first, then empties Unit No so a unit of the new type is picked. */
document.addEventListener('change',e=>{
 const sel=e.target;if(!sel||sel.id!=='v9_wo_unit_type'||sel._v1111go)return;
 const form=sel.closest('form.wo-form');if(!form)return;
 const from=sel._v1111val||(sel.value==='Trailer'?'Truck':'Trailer'),to=sel.value;
 if(sel.dataset.locked||to===from)return;
 const inp=form.querySelector('input[name="unit"]');const cur=String(inp&&inp.value||'').trim();const rec=recOf(form);
 const apply=()=>{sel.value=to;sel._v1111val=to;sel._v30val=to;if(inp)inp.value='';
  sel._v1111go=1;try{sel.dispatchEvent(new Event('change',{bubbles:true}));}finally{delete sel._v1111go;}
  if(inp){inp.value='';try{v29UnitRefresh(form);}catch(_){}inp.dispatchEvent(new Event('input',{bubbles:true}));try{inp.focus();}catch(_){}}};
 if(!cur&&(!rec||rec.draft)){sel._v1111val=to;return;}                    /* a new work order with no unit yet: nothing to lose, no question */
 e.stopImmediatePropagation();e.stopPropagation();sel.value=from;try{v29Sync(form);}catch(_){}
 const id=String((form.querySelector('#wo_id')||{}).value||'');
 v11Ask('Change Unit Type','Change Work Order'+(id?' #'+id:'')+' from '+from+' to '+to+'?'+(cur?' Unit No "'+cur+'" will be cleared and you will pick a '+to.toLowerCase()+'.':' You will pick a '+to.toLowerCase()+'.')+' Nothing is saved until you press Save.',apply);
},true);

/* 3. When Save is off because of the Unit No, say so in the window (it was only a tooltip on the Save button). */
{const prev=v29Sync;
v29Sync=function(form){
 prev.apply(this,arguments);
 try{
  const box=form.querySelector('.v29-box');if(!box)return;let h=box.querySelector('.v1111-hint');
  const show=dirty(form)&&!v30UnitValid(form);
  if(!show){if(h)h.remove();return;}
  const {kind}=v29UnitList(form);const k=kind.toLowerCase(),o=kind==='Trailer'?'truck':'trailer';
  const v=String((form.querySelector('input[name="unit"]')||{}).value||'').trim();
  const other=(kind==='Trailer'?trucksData.map(t=>String(t.truck)):db.trailers.map(t=>String(t.id))).some(x=>x.toLowerCase()===v.toLowerCase());
  const txt=!v?'Pick a '+k+' in Unit No. Save turns on when a '+k+' is chosen.'
   :other?'"'+v+'" is a '+o+', not a '+k+'. Change Unit Type to '+(kind==='Trailer'?'Truck':'Trailer')+', or pick a '+k+'.'
   :'"'+v+'" is not in your '+k+' list. Pick a '+k+' from the list.';
  if(!h){h=document.createElement('div');h.className='v1111-hint';h.setAttribute('role','status');box.append(h);}
  const html='<b>Not saved yet.</b> '+esc(txt);if(h.innerHTML!==html)h.innerHTML=html;
 }catch(_){}
};}

/* 4. Complete never runs on top of unsaved changes (it used to complete the last saved copy and drop them). */
{const prev=completeWO;
completeWO=function(){
 try{
  const form=edForm(),wo=v9WOSelected();const rec=form&&recOf(form);
  if(form&&rec&&wo&&String(rec.id)===String(wo.id)&&dirty(form)){
   const ok=v30UnitValid(form);
   v13Notice('This work order has changes that are not saved yet. '+(ok?'Press Save first, then Complete.':'Pick a valid Unit No, press Save, then Complete.')+' Nothing was completed.','Complete Work Order');return;
  }
 }catch(_){}
 return prev.apply(this,arguments);
};
if(window.TMS)window.TMS.completeWO=completeWO;}
})();
