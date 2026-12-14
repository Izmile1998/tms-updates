/* ===== V117: Work Order > Add Service (grouped service list, Payment Method) and Maintenance Reports > Payments =====
   Storage: one optional text field on a service line, payMethod ("N/A", "Comcheck", "Zelle", "Credit Card" or typed text),
   and a marker payV:1 on work orders created with this build or later. Nothing else is written; older work orders and
   their lines are never touched. A build without this code keeps both fields when it saves (lines are copied whole). */
(function(){
'use strict';
if(window.V117)return;
const S=(p,c,w)=>'<svg class="v117-ic" viewBox="0 0 20 20" fill="none" stroke="'+c+'" stroke-width="'+(w||1.7)+'" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+p+'</svg>';
const BL='#2f6fd0',GR='#1e9e55',PU='#7b3fe4',OR='#e07b12',RD='#d93a2f',TE='#0e8f8f',GY='#5f6f82',BR='#8a5a2b';
const P={
 wrench:'<path d="M12.5 3.2a4 4 0 0 0-4.600 5.300L3 13.400 4.900 17l5.600-5.100a4 4 0 0 0 5.300-4.600l-2.400 2.400-2.300-.6-.6-2.300z"/>',
 drop:'<path d="M10 3c2.600 3.300 4.200 5.400 4.200 7.800a4.200 4.200 0 0 1-8.400 0C5.800 8.400 7.400 6.300 10 3z"/>',
 clip:'<rect x="4.500" y="4" width="11" height="13" rx="1.500"/><path d="M8 4V3h4v1M7.300 11l1.900 1.900 3.600-3.900"/>',
 tire:'<circle cx="10" cy="10" r="7"/><circle cx="10" cy="10" r="2.600"/><path d="M10 3v4.400M10 12.600V17M3 10h4.400M12.600 10H17"/>',
 tirenew:'<circle cx="9" cy="11" r="6"/><circle cx="9" cy="11" r="2.200"/><path d="M15.500 2.500v4M13.500 4.500h4"/>',
 align:'<path d="M10 2.500v15M4 6.500h12M4 13.500h12M4 4.500v4M16 4.500v4M4 11.500v4M16 11.500v4"/>',
 brake:'<circle cx="10" cy="10" r="7"/><circle cx="10" cy="10" r="3"/><path d="M10 4.500v.2M10 15.300v.2M4.500 10h.2M15.300 10h.2"/>',
 gear:'<circle cx="10" cy="10" r="2.600"/><path d="M10 2.800v2M10 15.200v2M2.800 10h2M15.200 10h2M4.900 4.900l1.400 1.400M13.700 13.700l1.400 1.400M4.900 15.100l1.400-1.400M13.700 6.300l1.400-1.400"/>',
 engine:'<path d="M5 8h2l1.500-2h4L14 8h1.500v2H17v3h-1.500v2H8l-2-2H5zM9 4h3M3 9.500v3"/>',
 wind:'<path d="M3 7.500h8a2 2 0 1 0-2-2M3 11h11.500a2 2 0 1 1-2 2M3 14.500h5"/>',
 temp:'<path d="M9 11.300V4.500a1.500 1.500 0 0 1 3 0v6.800a3.200 3.200 0 1 1-3 0z"/><path d="M14.500 5h2M14.500 8h2"/>',
 bolt:'<path d="M11.500 2.500 4.500 11.500h4.500l-1 6 7.500-9.500h-4.800z"/>',
 batt:'<rect x="3" y="6.500" width="14" height="9" rx="1.300"/><path d="M6 6.500V5M14 6.500V5M6 11h2.500M12 11h2.500M13.250 9.750v2.500"/>',
 bulb:'<path d="M7.500 13.500c-1.300-1-2-2.300-2-3.900a4.500 4.500 0 0 1 9 0c0 1.600-.7 2.900-2 3.900v1.500h-5zM8.300 17.500h3.400"/>',
 jump:'<rect x="3" y="7.500" width="14" height="8.500" rx="1.300"/><path d="M6 7.500V6M14 7.500V6M10.800 9.300 8.800 12h2.400l-2 2.600"/>',
 warn:'<path d="M10 3 17.500 16h-15z"/><path d="M10 8v3.800M10 14v.2"/>',
 tow:'<path d="M2.500 14.500h10V9l3-1.500M12.500 9 5 5.500V9M15.500 7.500v3.300a1.400 1.400 0 0 1-2.800 0"/><circle cx="5.500" cy="15" r="1.500"/><circle cx="10.500" cy="15" r="1.500"/>',
 winch:'<circle cx="7" cy="8" r="4"/><circle cx="7" cy="8" r="1.200"/><path d="M11 8h3.500v5.500a1.700 1.700 0 0 1-3.400 0"/>',
 trailer:'<rect x="2.500" y="5" width="13" height="8" rx="1"/><path d="M15.500 11.500h2M4 13v0"/><circle cx="6.500" cy="14.800" r="1.500"/><circle cx="11" cy="14.800" r="1.500"/>',
 dent:'<path d="M3 13.500V10l2.500-4h7l2 2.500 2.500 1v4zM9 6l-1 2.500 2 1.500-1 2"/><circle cx="6" cy="14" r="1.400"/><circle cx="14" cy="14" r="1.400"/>',
 glass:'<path d="M5 5.500h10l2 7.500H3z"/><path d="M8 7.500 6.500 11M11 7.500l-.8 2"/>',
 card:'<rect x="3" y="4.500" width="14" height="11" rx="1.500"/><path d="M6 8h4M6 11h8M6 13.200h5"/>',
 shield:'<path d="M10 2.800 16 5v4.600c0 3.600-2.400 6.300-6 7.600-3.600-1.300-6-4-6-7.600V5z"/><path d="M7.500 10l1.800 1.800 3.300-3.600"/>',
 box:'<path d="M3.500 6.500 10 3.200l6.500 3.300v7L10 16.800 3.500 13.500zM3.500 6.500 10 9.800l6.500-3.300M10 9.800v7"/>',
 dots:'<circle cx="10" cy="10" r="7"/><path d="M6.600 10h.2M10 10h.2M13.400 10h.2" stroke-width="2.200"/>',
 wand:'<path d="M4 16 12.500 7.500M11 6l3 3M14.500 2.800v2.400M13.300 4h2.400M16.500 8.500v2M15.500 9.500h2M7 3.500v2M6 4.500h2"/>',
 pin:'<path d="M12 3l5 5-2.200.6-2.600 2.600.3 3.300-1.300 1.300-3-3L4 17l-.5-.5 4.200-4.200-3-3L6 8l3.300.3 2.600-2.600z"/>',
 na:'<circle cx="10" cy="10" r="7"/><path d="M5.200 14.800 14.800 5.200"/>',
 com:'<path d="M5 3.500h10v13.500l-1.700-1.200-1.650 1.200L10 15.800 8.350 17l-1.650-1.200L5 17z"/><path d="M10 6.300v7M11.900 8c-.5-.9-3.700-1-3.700.6 0 1.700 3.700.9 3.700 2.600 0 1.500-3.200 1.500-3.800.5" stroke-width="1.400"/>',
 cc:'<rect x="2.500" y="4.500" width="15" height="11" rx="1.800"/><path d="M2.500 8.300h15" stroke-width="2.400"/><path d="M5.500 12.500h3"/>',
 pen:'<path d="m4 16 .9-3.700L13.500 3.700l2.800 2.800-8.600 8.600z"/><path d="m11.800 5.400 2.800 2.800"/>',
 wallet:'<path d="M3.500 6.500h12a1.500 1.500 0 0 1 1.500 1.500v6.500a1.500 1.500 0 0 1-1.500 1.500h-12z"/><path d="M3.500 6.500 13 4v2.500M13.500 11.500h1"/>',
 info:'<circle cx="10" cy="10" r="7.200"/><path d="M10 9v5M10 6.300v.2"/>',
 list:'<path d="M4 5.500h12M4 10h12M4 14.500h12"/>',
 clock:'<circle cx="10" cy="10" r="7"/><path d="M10 6v4.300l2.800 1.700"/>',
 chev:'<path d="m7.500 5 5 5-5 5"/>'
};
const ic=(k,c,w)=>S(P[k],c,w);
/* display grouping only: names are the stored service names, unchanged */
const CATS=[
 ['Maintenance','wrench',BL,[['PM Service','wrench',BL],['Oil Change','drop',BL],['Annual DOT Inspection','clip',BL]]],
 ['Tire Services','tire',GY,[['Tire Repair','tire',GY],['Tire Replacement','tirenew',GY],['Alignment','align',GY]]],
 ['Brake & Drivetrain','brake',RD,[['Brake Service','brake',RD],['Transmission Repair','gear',RD]]],
 ['Engine & Systems','engine',OR,[['Engine Repair','engine',OR],['Air System Repair','wind',TE],['Cooling System Service','temp',BL],['Electrical Repair','bolt',OR],['Battery Replacement','batt',GR],['Lights / Wiring','bulb',OR],['Jump Start','jump',GR]]],
 ['Other Services','dots',TE,[['Roadside Assistance','warn',OR],['Towing','tow',BR],['Winch Out','winch',BR],['Trailer Repair','trailer',GY],['Damage Repair','dent',RD],['Windshield Replacement','glass',BL],['Cab Card / Registration','card',TE],['Insurance','shield',GR],['Parts','box',BR],['Other Service','dots',TE]]]
];
const SVC={};CATS.forEach(c=>c[3].forEach(x=>{SVC[x[0].toLowerCase()]=x;}));
const svcIcon=n=>{const x=SVC[String(n||'').trim().toLowerCase()];return x?ic(x[1],x[2]):(String(n||'').trim()?ic('wand',PU):ic('wrench','#8a97a6'));};
const FIX=['Comcheck','Zelle','Credit Card'];
const payKind=m=>!m?'':m==='N/A'?'na':m==='Comcheck'?'com':m==='Zelle'?'zel':m==='Credit Card'?'cc':'cus';
const PIC={na:()=>ic('na',RD,2),com:()=>ic('com',GR),zel:()=>ic('bolt',PU),cc:()=>ic('cc',BL),cus:()=>ic('pen',OR)};
const payIcon=m=>{const k=payKind(m);return k?PIC[k]():'';};
const payCell=m=>m?'<span class="v117-pc">'+payIcon(m)+'<span>'+esc(m)+'</span></span>':'';
const lineTotal=l=>num(l&&l.qty)*num(l&&l.rate);
const isNewWO=w=>!!(w&&(w.payV||(w.lines||[]).some(l=>l&&l.payMethod)));

/* ---------- small drop-down helper (menu lives inside the window that owns it) ---------- */
let openMenu=null;
function closeMenu(now){const m=openMenu;if(!m)return;openMenu=null;m.el.classList.remove('on');if(m.sub)m.sub.classList.remove('on');const kill=()=>{m.el.remove();if(m.sub)m.sub.remove();};if(now)kill();else setTimeout(kill,130);document.removeEventListener('mousedown',m.out,true);if(m.onClose)m.onClose();}
function showMenu(anchor,cls,o){
 closeMenu(true);
 const host=anchor.closest('form.wo-form')||anchor.closest('form')||anchor.closest('.mdi-body')||document.body;
 if(host!==document.body&&getComputedStyle(host).position==='static')host.style.position='relative';
 const el=document.createElement('div');el.className='v117-menu '+cls;el.setAttribute('role','listbox');host.append(el);
 const hr=host.getBoundingClientRect(),ar=anchor.getBoundingClientRect();
 const place=()=>{const w=Math.max(o.width||ar.width,ar.width);el.style.width=w+'px';let left=ar.left-hr.left+host.scrollLeft;left=Math.max(2,Math.min(left,host.clientWidth-w-4));el.style.left=left+'px';
  const below=hr.bottom-ar.bottom-6,above=ar.top-hr.top-6;const want=Math.min(o.max||272,el.scrollHeight+2);
  if(below>=Math.min(want,120)||below>=above){el.style.top=(ar.bottom-hr.top+host.scrollTop+2)+'px';el.style.maxHeight=Math.max(84,Math.min(o.max||272,below))+'px';}
  else{const h=Math.min(want,above);el.style.maxHeight=h+'px';el.style.top=(ar.top-hr.top+host.scrollTop-h-2)+'px';}};
 const m={el,host,anchor,place,out:e=>{if(el.contains(e.target)||(m.sub&&m.sub.contains(e.target))||anchor.contains(e.target))return;closeMenu();},onClose:o.onClose};
 openMenu=m;document.addEventListener('mousedown',m.out,true);
 requestAnimationFrame(()=>el.classList.add('on'));
 return m;
}

/* ---------- Service drop-down ---------- */
function svcSetup(form){
 const inp=form.querySelector('#v29Custom'),sel=form.querySelector('select#woCode');if(!inp||!sel||inp._v117)return;inp._v117=1;
 inp.removeAttribute('list');inp.setAttribute('role','combobox');inp.setAttribute('aria-autocomplete','list');
 const wrap=inp.closest('.v29-svcwrap');wrap.classList.add('v117-svc');
 const lead=document.createElement('span');lead.className='v117-lead';lead.innerHTML=svcIcon('');
 const chev=document.createElement('button');chev.type='button';chev.className='v117-chev';chev.tabIndex=-1;chev.setAttribute('aria-label','Show services');chev.innerHTML=ic('chev','#44546a',1.8);
 wrap.prepend(lead);wrap.append(chev);
 const names=[...sel.options].map(o=>o.value).filter(v=>v&&v!=='__custom');
 const known=new Set(names.map(n=>n.toLowerCase()));
 const cats=CATS.map(c=>[c[0],c[1],c[2],c[3].filter(x=>known.has(x[0].toLowerCase()))]);
 const extra=names.filter(n=>!SVC[n.toLowerCase()]);if(extra.length)cats[cats.length-1][3].push(...extra.map(n=>[n,'dots',TE]));
 const flat=cats.flatMap(c=>c[3]);
 let st=null;   /* {m, items:[{el,type,v}], i, subItems, si, cat} */
 const paint=()=>{lead.innerHTML=svcIcon(inp.value);};
 const pick=name=>{inp.value=name;inp.dispatchEvent(new Event('input',{bubbles:true}));inp.dispatchEvent(new Event('change',{bubbles:true}));paint();close();const d=form.querySelector('#woDescription');(d||inp).focus();};
 const custom=()=>{inp.value='';inp.dispatchEvent(new Event('input',{bubbles:true}));inp.placeholder='Type a service name';lead.innerHTML=ic('wand',PU);close();inp.focus();};
 const close=()=>{if(st){st=null;closeMenu();}};
 const row=(icon,label,cls,right)=>{const d=document.createElement('div');d.className='v117-mi '+(cls||'');d.setAttribute('role','option');d.innerHTML=icon+'<span class="t">'+esc(label)+'</span>'+(right||'');return d;};
 const mark=()=>{if(!st)return;st.items.forEach((it,i)=>it.el.classList.toggle('h',i===st.i&&st.si<0));(st.subItems||[]).forEach((it,i)=>it.el.classList.toggle('h',i===st.si));const a=st.si>=0?st.subItems[st.si]:st.items[st.i];if(a)a.el.scrollIntoView({block:'nearest'});};
 const closeSub=()=>{if(!st||!st.m.sub)return;st.m.sub.remove();st.m.sub=null;st.subItems=null;st.si=-1;st.cat=-1;st.items.forEach(it=>it.el.classList.remove('open'));};
 const openSub=(i,focus)=>{if(!st)return;const it=st.items[i];if(!it||it.type!=='cat')return;if(st.cat===i){if(focus){st.si=0;mark();}return;}closeSub();st.cat=i;it.el.classList.add('open');
  const sub=document.createElement('div');sub.className='v117-menu v117-sub on';sub.setAttribute('role','listbox');st.m.host.append(sub);st.m.sub=sub;
  st.subItems=it.v[3].map(x=>{const d=row(ic(x[1],x[2]),x[0]);d.addEventListener('mousedown',e=>e.preventDefault());d.addEventListener('click',()=>pick(x[0]));sub.append(d);return {el:d,v:x[0]};});
  st.subItems.forEach((s2,k)=>s2.el.addEventListener('mouseenter',()=>{st.si=k;mark();}));
  const hr=st.m.host.getBoundingClientRect(),mr=st.m.el.getBoundingClientRect(),rr=it.el.getBoundingClientRect();const w=214;sub.style.width=w+'px';
  let left=mr.right-hr.left+2;if(left+w>st.m.host.clientWidth-4)left=Math.max(2,mr.left-hr.left-w-2);sub.style.left=(left+st.m.host.scrollLeft)+'px';
  const h=Math.min(272,sub.scrollHeight+2);let top=rr.top-hr.top-3;top=Math.max(2,Math.min(top,st.m.host.clientHeight-h-4));sub.style.top=(top+st.m.host.scrollTop)+'px';sub.style.maxHeight=Math.max(84,Math.min(272,st.m.host.clientHeight-top-4))+'px';
  st.si=focus?0:-1;mark();};
 const build=()=>{const m=st.m;m.el.innerHTML='';closeSub();st.items=[];const q=inp.value.trim().toLowerCase();const exact=q&&known.has(q);
  const add=(d,type,v)=>{const i=st.items.length;d.addEventListener('mousedown',e=>e.preventDefault());d.addEventListener('mouseenter',()=>{st.i=i;st.si=-1;if(type==='cat')openSub(i,false);else closeSub();mark();});d.addEventListener('click',()=>{if(type==='cat')openSub(i,true);else if(type==='custom')custom();else if(type==='use')close();else pick(v);});m.el.append(d);st.items.push({el:d,type,v});};
  if(q&&!exact){
   const hit=flat.filter(x=>x[0].toLowerCase().startsWith(q)).concat(flat.filter(x=>!x[0].toLowerCase().startsWith(q)&&x[0].toLowerCase().includes(q)));
   hit.forEach(x=>add(row(ic(x[1],x[2]),x[0]),'svc',x[0]));
   add(row(ic('wand',PU),'Use "'+inp.value.trim()+'" as a custom service','use'),'use');
  }else{
   add(row(ic('wand',PU),'Custom Service…','pinned','<span class="pin">'+ic('pin','#8a97a6',1.5)+'</span>'),'custom');
   const sep=document.createElement('div');sep.className='v117-sep';m.el.append(sep);
   cats.forEach(c=>{if(c[3].length)add(row(ic(c[1],c[2]),c[0],'cat','<span class="arr">'+ic('chev','#5f6f82',1.8)+'</span>'),'cat',c);});
  }
  st.i=(q&&!exact)?0:-1;st.si=-1;m.place();mark();};
 const open=()=>{if(st)return;const m=showMenu(wrap,'v117-svcm',{width:Math.max(228,wrap.offsetWidth),onClose:()=>{st=null;}});st={m,items:[],i:-1,si:-1,cat:-1};build();};
 inp.addEventListener('input',()=>{paint();if(!inp.value)inp.placeholder='Select or type a service';if(!st)open();else build();});
 inp.addEventListener('mousedown',()=>{if(st)close();else setTimeout(open,0);});
 chev.addEventListener('mousedown',e=>{e.preventDefault();if(st)close();else{inp.focus();open();}});
 inp.addEventListener('blur',()=>setTimeout(()=>{if(st&&document.activeElement!==inp)close();},120));
 /* capture on the wrapper so it runs before the older Enter handler on the input */
 wrap.addEventListener('keydown',e=>{
  if(e.target!==inp)return;const k=e.key;
  if(!st){if(k==='ArrowDown'||k==='ArrowUp'){e.preventDefault();e.stopPropagation();open();if(st){st.i=0;mark();}}return;}
  if(k==='Escape'){e.preventDefault();e.stopPropagation();close();return;}
  if(k==='Tab'){close();return;}
  const inSub=st.si>=0;
  if(k==='ArrowDown'||k==='ArrowUp'){e.preventDefault();const dlt=k==='ArrowDown'?1:-1;if(inSub){const n=st.subItems.length;st.si=(st.si+dlt+n)%n;}else{const n=st.items.length;st.i=st.i<0?(dlt>0?0:n-1):(st.i+dlt+n)%n;const it=st.items[st.i];if(it&&it.type==='cat')openSub(st.i,false);else closeSub();}mark();return;}
  if(k==='ArrowRight'&&!inSub&&st.i>=0&&st.items[st.i].type==='cat'){e.preventDefault();openSub(st.i,true);return;}
  if(k==='ArrowLeft'&&inSub){e.preventDefault();st.si=-1;mark();return;}
  if(k==='Enter'){if(inSub){e.preventDefault();e.stopPropagation();pick(st.subItems[st.si].v);return;}
   if(st.i>=0){e.preventDefault();e.stopPropagation();const it=st.items[st.i];if(it.type==='cat')openSub(st.i,true);else if(it.type==='custom')custom();else if(it.type==='use')close();else pick(it.v);return;}
   close();}
 },true);
 form._v117svc={paint,close};
}

/* ---------- Payment Method control ---------- */
function payCtl(o){
 o=o||{};const total=()=>{try{return +o.total()||0;}catch(e){return 0;}};
 const el=document.createElement('div');el.className='v117-pay'+(o.compact?' compact':'');
 const btn=document.createElement('button');btn.type='button';btn.className='v117-pbtn';btn.setAttribute('aria-haspopup','listbox');btn.setAttribute('aria-label','Payment method');
 const msg=document.createElement('span');msg.className='v117-msg';msg.hidden=true;msg.setAttribute('role','alert');
 el.append(btn,msg);
 let m='',c='',last=total(),st=null;
 const get=()=>m==='__c'?c.trim():m;
 const paint=()=>{const v=get();btn.innerHTML=(m==='__c'?PIC.cus():(v?payIcon(v):ic('wallet','#6b7785',1.6)))+'<span class="t'+(v?'':' ph')+'">'+esc(v||(m==='__c'?'Custom…':'Select payment method…'))+'</span>'+ic('chev','#44546a',1.8).replace('v117-ic','v117-ic dn');};
 const ok=()=>{el.classList.remove('bad');msg.hidden=true;};
 const changed=()=>{paint();if(get())ok();if(o.onChange)o.onChange(get());};
 const close=()=>{if(st){st=null;closeMenu();}};
 const pick=v=>{m=v;if(v!=='__c')c='';changed();close();btn.focus();};
 const mark=()=>{if(st)st.items.forEach((it,i)=>it.el.classList.toggle('h',i===st.i));};
 const open=()=>{if(st){close();return;}
  const menu=showMenu(btn,'v117-paym',{width:Math.max(268,btn.offsetWidth),onClose:()=>{st=null;if(m==='__c'&&!c.trim()&&!o.keepEmptyCustom){/* nothing typed: keep "Custom…" so the red state can explain */}paint();}});
  st={m:menu,items:[],i:-1};
  const opts=(total()>0?[]:['N/A']).concat(FIX);
  opts.forEach(v=>{const d=document.createElement('div');d.className='v117-mi'+(m===v?' sel':'');d.setAttribute('role','option');d.innerHTML=payIcon(v)+'<span class="t">'+esc(v)+'</span>';d.addEventListener('mousedown',e=>e.preventDefault());d.addEventListener('click',()=>pick(v));menu.el.append(d);st.items.push({el:d,v});});
  const d=document.createElement('div');d.className='v117-mi cus'+(m==='__c'?' sel':'');d.setAttribute('role','option');d.innerHTML=PIC.cus()+'<span class="t">Custom…</span>';
  const ti=document.createElement('input');ti.type='text';ti.className='v117-ctext';ti.placeholder='Enter payment method';ti.maxLength=40;ti.autocomplete='off';ti.spellcheck=false;ti.value=c;ti.setAttribute('aria-label','Custom payment method');
  d.append(ti);menu.el.append(d);st.items.push({el:d,v:'__c',ti});
  d.addEventListener('mousedown',e=>{if(e.target!==ti)e.preventDefault();});
  d.addEventListener('click',()=>{m='__c';changed();st&&st.items.forEach(it=>it.el.classList.toggle('sel',it.v==='__c'));ti.focus();});
  ti.addEventListener('input',()=>{m='__c';c=ti.value;changed();});
  ti.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();e.stopPropagation();close();btn.focus();}else if(e.key==='Escape'){e.preventDefault();e.stopPropagation();close();btn.focus();}else if(e.key==='ArrowUp'){e.preventDefault();st.i=st.items.length-2;mark();btn.focus();}});
  st.items.forEach((it,i)=>it.el.addEventListener('mouseenter',()=>{st.i=i;mark();}));
  st.i=Math.max(-1,st.items.findIndex(it=>it.v===m));menu.place();mark();if(m==='__c')setTimeout(()=>ti.focus(),0);};
 btn.addEventListener('click',open);
 btn.addEventListener('keydown',e=>{const k=e.key;
  if(!st){if(k==='ArrowDown'||k==='ArrowUp'){e.preventDefault();e.stopPropagation();open();if(st&&st.i<0){st.i=0;mark();}}return;}
  if(k==='Escape'){e.preventDefault();e.stopPropagation();close();return;}
  if(k==='Tab'){close();return;}
  if(k==='ArrowDown'||k==='ArrowUp'){e.preventDefault();const n=st.items.length;st.i=st.i<0?(k==='ArrowDown'?0:n-1):(st.i+(k==='ArrowDown'?1:-1)+n)%n;mark();return;}
  if(k==='Enter'||k===' '){e.preventDefault();e.stopPropagation();const it=st.items[st.i];if(!it){close();return;}if(it.v==='__c'){m='__c';changed();it.ti.focus();}else pick(it.v);}
 });
 paint();
 return {el,btn,get,
  set(v){v=String(v||'').trim();if(!v){m='';c='';}else if(v==='N/A'||FIX.includes(v)){m=v;c='';}else{m='__c';c=v;}paint();ok();},
  reset(){close();m='';c='';last=total();paint();ok();},
  cost(){const t=total();if(t<=0&&last>0){m='';c='';paint();ok();}else if(t>0&&m==='N/A'){m='';paint();}if(t<=0)ok();last=t;if(st){close();}},
  /* returns the method to store, or null after showing the red state */
  check(){const t=total();if(t<=0){return 'N/A';}const v=get();if(v&&v!=='N/A')return v;el.classList.add('bad');msg.textContent=m==='__c'?'Enter the payment method.':'Choose a payment method.';msg.hidden=false;
   if(m==='__c'){open();}else btn.focus();return null;},
  open,close};
}

/* ---------- Work order editor ---------- */
function edWin(){try{return mdiWindows.get('editor')||null;}catch(e){return null;}}
function edForm(){const w=edWin();return w?((w.embedInner||w.el).querySelector('form.wo-form')||document.querySelector('#departmentForm.wo-form')):document.querySelector('#departmentForm.wo-form');}
function edRec(){const w=edWin();return w&&w.woDraftId!=null?(db.workorders||[]).find(x=>x.id===w.woDraftId)||null:null;}
function setup(form,isNew){
 if(form._v117)return;form._v117={isNew};form.classList.add('v117');if(isNew)form.classList.add('v117-new');
 svcSetup(form);
 const add=form.querySelector('.wo-add'),dates=form.querySelector('.v20-service-dates');
 const b=add&&[...add.querySelectorAll('button')].find(x=>/Add Service/i.test(x.textContent));
 if(b){b.classList.add('v117-addbtn');b.innerHTML='<svg class="v117-ic" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.500" fill="#1faa4b"/><path d="M10 5.800v8.400M5.800 10h8.400" stroke="#fff" stroke-width="2.200" stroke-linecap="round"/></svg><span>Add Service</span>';}
 if(!isNew||!dates)return;
 const qty=form.querySelector('#woQty'),rate=form.querySelector('#woRate');
 const ctl=payCtl({total:()=>num(qty&&qty.value)*num(rate&&rate.value)});
 const f=document.createElement('div');f.className='v117-payf';f.innerHTML='<span class="v117-pl">Payment Method</span>';f.append(ctl.el);
 const hint=document.createElement('span');hint.className='v117-hint';hint.title='Required when unit cost is greater than $0.';hint.innerHTML=ic('info','#4a5868',1.6)+'<span>Required when unit cost is greater than $0.</span>';
 const first=dates.querySelector('label');if(first)first.after(f,hint);else dates.prepend(f,hint);
 [qty,rate].forEach(x=>x&&x.addEventListener('input',()=>ctl.cost()));
 form._v117.ctl=ctl;
 /* row 1 never scrolls sideways: the standard date note is dropped; a special note (for example a DOT expiration) or an extra date box shortens the payment hint to its icon */
 const ex=dates.querySelector('[data-v20-explain]');
 const fit=()=>{const n=[...dates.querySelectorAll('[data-v20-duebox],[data-v65-milesbox]')].filter(b=>!b.hidden).length;const t=ex?ex.textContent.trim():'';if(ex&&ex.title!==t)ex.title=t;dates.classList.toggle('v117-ex',n===1&&!!t);dates.classList.toggle('v117-tight',n>0);dates.classList.toggle('v117-tight2',n>1);};
 fit();new MutationObserver(fit).observe(dates,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:['hidden']});
 /* the panel always opens empty: nothing is remembered between openings */
 const pop=form.querySelector('.v29-addpop');
 if(pop)new MutationObserver(()=>{ctl.reset();closeMenu(true);}).observe(pop,{attributes:true,attributeFilter:['hidden']});
 const head=form.querySelectorAll('.wo-services-table thead th');
 if(head.length>=6&&!form.querySelector('.wo-services-table thead th.v117-th')){const th=document.createElement('th');th.className='v117-th';th.textContent='Payment Method';head[4].before(th);if(/each|cost|rate/i.test(head[3].textContent))head[3].textContent='Cost Each';}
}
{const prev=workOrderEditor;
workOrderEditor=function(){
 const had=!!edWin();prev.apply(this,arguments);if(had)return;
 const w=edWin();if(!w)return;const form=edForm();if(!form||form._v117)return;
 const rec=edRec();let isNew=isNewWO(rec);
 if(rec&&!isNew&&w.isDraftFlow&&rec.draft&&!(rec.lines||[]).length){rec.payV=1;isNew=true;}   /* a work order created now; saved with its first save */
 setup(form,isNew);
 if(isNew){try{woRefreshDraft();}catch(e){}}
 try{w.initial=mdiEditorSnapshot(w);}catch(e){}
};}
{const prev=woAddDraft;
woAddDraft=function(){
 const form=edForm(),x=form&&form._v117;if(!x||!x.isNew||!x.ctl)return prev.apply(this,arguments);
 const sel=document.getElementById('woCode'),inp=document.getElementById('v29Custom'),qty=document.getElementById('woQty');
 const hasSvc=sel&&sel.value&&(sel.value!=='__custom'||(inp&&inp.value.trim()));
 if(!hasSvc||num(qty&&qty.value)<=0)return prev.apply(this,arguments);     /* the existing message for a missing service or quantity */
 const pm=x.ctl.check();if(pm==null)return;
 const n=woDraftLines.length;const r=prev.apply(this,arguments);
 if(woDraftLines.length>n){woDraftLines[woDraftLines.length-1].payMethod=pm;const rec=edRec();if(rec&&!rec.payV)rec.payV=1;x.ctl.reset();if(form._v117svc)form._v117svc.paint();try{woRefreshDraft();}catch(e){}}
 return r;
};
if(window.TMS)window.TMS.woAddDraft=woAddDraft;}
function cellEdit(td,i){
 const l=woDraftLines[i];if(!l||td.querySelector('.v117-pay'))return;
 const ctl=payCtl({compact:true,total:()=>lineTotal(l),onChange:v=>{if(!v)return;}});
 ctl.set(l.payMethod||'');td.innerHTML='';td.append(ctl.el);
 const done=()=>{const v=ctl.get();if(v&&v!==(l.payMethod||'')&&!(lineTotal(l)>0&&v==='N/A')){woDraftLines[i]={...l,payMethod:v};}try{woRefreshDraft();}catch(e){}};
 const o0=ctl.open;ctl.open();const m=openMenu;if(m){const oc=m.onClose;m.onClose=()=>{if(oc)oc();setTimeout(done,0);};}else done();
}
{const prev=woRefreshDraft;
woRefreshDraft=function(){
 const form=edForm(),x=form&&form._v117;
 if(x&&x.isNew){woDraftLines.forEach(l=>{if(!l)return;if(lineTotal(l)<=0){if(l.payMethod!=='N/A')l.payMethod='N/A';}else if(l.payMethod==='N/A')delete l.payMethod;});}
 prev.apply(this,arguments);
 if(!x||!x.isNew)return;
 const body=document.getElementById('woDraftBody');if(!body)return;
 const rows=[...body.children];
 if(!woDraftLines.length){const td=rows[0]&&rows[0].querySelector('td[colspan]');if(td&&!td._v117){td._v117=1;td.colSpan=(+td.colSpan||6)+1;}return;}
 rows.forEach((tr,i)=>{const l=woDraftLines[i];if(!l||tr.querySelector('td.v117-td')||tr.children.length<5)return;
  const td=document.createElement('td');td.className='v117-td';td.title='Click to change the payment method';
  if(l.payMethod)td.innerHTML=payCell(l.payMethod);else{td.classList.add('need');td.innerHTML='<span class="v117-pc need">'+ic('wallet',RD,1.6)+'<span>Choose…</span></span>';}
  td.addEventListener('click',e=>{e.stopPropagation();cellEdit(td,i);});td.addEventListener('dblclick',e=>e.stopPropagation());
  tr.children[4].before(td);});
};}
{const prev=saveWO;
saveWO=function(event,editing){
 const form=edForm(),x=form&&form._v117;
 if(x&&x.isNew){
  const miss=woDraftLines.filter(l=>l&&lineTotal(l)>0&&(!l.payMethod||l.payMethod==='N/A'));
  if(miss.length){if(event&&event.preventDefault)event.preventDefault();try{v13Notice('Choose a payment method for: '+miss.map(l=>l.service||l.code||'service').join(', ')+'. Click the red "Choose…" box in the Payment Method column.','Payment method');}catch(e){}return;}
  woDraftLines.forEach(l=>{if(l&&!l.payMethod)l.payMethod='N/A';});
  const rec=edRec();if(rec&&!rec.payV)rec.payV=1;
 }
 return prev.apply(this,arguments);
};
if(window.TMS)window.TMS.saveWO=saveWO;}

/* ---------- Add Service on a saved work order (new work orders only) ---------- */
{const prev=addLine;
addLine=function(){
 prev.apply(this,arguments);
 let wo=null;try{wo=v9WOSelected();}catch(e){}
 const w=edWin(),form=w&&w.el.querySelector('#lineForm');if(!form||form._v117||!isNewWO(wo))return;
 const q=form.querySelector('[name=qty]'),r=form.querySelector('[name=rate]');
 const ctl=payCtl({total:()=>num(q&&q.value)*num(r&&r.value)});form._v117={ctl};
 const d=document.createElement('div');d.className='dept-editfield v117-linef';d.innerHTML='<label>Payment Method</label>';d.append(ctl.el);
 const after=(r&&r.closest('.dept-editfield'))||form.querySelector('.dept-editfield:last-of-type');if(after)after.after(d);
 [q,r].forEach(x=>x&&x.addEventListener('input',()=>ctl.cost()));
 try{w.initial=mdiEditorSnapshot(w);}catch(e){}
};
if(window.TMS)window.TMS.addLine=addLine;}
{const prev=saveLine;
saveLine=function(e){
 const f=e&&e.target,x=f&&f._v117;if(!x||!x.ctl)return prev.apply(this,arguments);
 let wo=null;try{wo=v9WOSelected();}catch(_){}
 const pm=x.ctl.check();if(pm==null){e.preventDefault();return;}
 const n=wo&&wo.lines?wo.lines.length:0;prev.apply(this,arguments);
 if(wo&&wo.lines&&wo.lines.length>n){wo.lines[wo.lines.length-1].payMethod=pm;if(!wo.payV)wo.payV=1;save();cloudFlushNow();try{v101WOPush(wo);}catch(_){}try{v9RefreshDetail(wo.id);}catch(_){}}
};
if(window.TMS)window.TMS.saveLine=saveLine;}

/* ---------- Work order window (read view): Payment column on new work orders only ---------- */
{const prev=v9DetailsHtml;
v9DetailsHtml=function(wo){
 const h=prev.apply(this,arguments);if(!isNewWO(wo))return h;
 const dom=document.createElement('div');dom.innerHTML=h;const t=dom.querySelector('.v9-detail-services table');if(!t)return h;
 const ths=[...t.querySelectorAll('thead th')];const ci=ths.findIndex(x=>/^(cost|line total)$/i.test(x.textContent.trim()));if(ci<0)return h;
 const th=document.createElement('th');th.textContent='Payment';th.className='v117-th';ths[ci].after(th);
 [...t.querySelectorAll('tbody tr')].forEach((tr,i)=>{const one=tr.querySelector('td[colspan]');if(one){one.colSpan=(+one.colSpan||1)+1;return;}const l=(wo.lines||[])[i];const td=document.createElement('td');td.className='v117-td';td.innerHTML=l&&l.payMethod?payCell(l.payMethod):'';if(tr.children[ci])tr.children[ci].after(td);});
 return dom.innerHTML;
};}

/* ---------- Maintenance Reports > Payments ---------- */
const iso=v=>{v=String(v||'');let m=/^(\d{4})-(\d{2})-(\d{2})/.exec(v);if(m)return m[1]+'-'+m[2]+'-'+m[3];m=/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})/.exec(v);if(m)return (m[3].length===2?'20'+m[3]:m[3])+'-'+m[1].padStart(2,'0')+'-'+m[2].padStart(2,'0');return '';};
const us=v=>{const m=/^(\d{4})-(\d{2})-(\d{2})/.exec(String(v||''));return m?m[2]+'/'+m[3]+'/'+m[1].slice(2):'';};
const grp=m=>FIX.includes(m)?m:'Other';
const GROUPS=['Comcheck','Zelle','Credit Card','Other'];
function pst(){const s=v31State('maintreports');if(!s.pinit){s.pinit=1;s.ppreset='month';[s.pfrom,s.pto]=v31Range('month');s.pm='';s.pq='';s.pbar=false;}return s;}
function payRows(s,all){
 const q=String(s.pq||'').trim().toLowerCase();
 const out=[];
 (db.workorders||[]).forEach(w=>{if(!w||w.draft||!isNewWO(w))return;(w.lines||[]).forEach((l,i)=>{const a=lineTotal(l),pm=String(l&&l.payMethod||'');if(!(a>0)||!pm||pm==='N/A')return;
  const date=iso(l.serviceDate)||iso(w.completedDate)||iso(w.opened);
  out.push({k:w.id+':'+i,id:String(w.id),date,unit:String(w.unit||''),shop:String(w.vendor||''),svc:String(l.service||l.code||''),det:String(l.description||''),pm,g:grp(pm),amt:a,status:String(w.status||'')});});});
 let r=out.filter(x=>(!s.pfrom||!x.date||x.date>=s.pfrom)&&(!s.pto||!x.date||x.date<=s.pto));
 if(q)r=r.filter(x=>[x.id,x.unit,x.shop,x.svc,x.det,x.pm,x.status].join(' ').toLowerCase().includes(q));
 r.sort((a,b)=>String(a.date).localeCompare(String(b.date))||(parseFloat(String(a.id).replace(/\D/g,''))||0)-(parseFloat(String(b.id).replace(/\D/g,''))||0));
 if(all)return r;
 return s.pm?r.filter(x=>x.g===s.pm):r;
}
const COLS=[['id','WO #'],['date','Serviced'],['unit','Unit'],['shop','Shop'],['svc','Service'],['pm','Payment method'],['amt','Amount'],['status','Status']];
const cval=(r,k)=>k==='date'?us(r.date):k==='amt'?money(r.amt):r[k];
function payBody(s){
 const all=payRows(s,true),rows=s.pm?all.filter(x=>x.g===s.pm):all;
 const sum=g=>{const a=g?all.filter(x=>x.g===g):all;return [a.reduce((n,x)=>n+x.amt,0),a.length];};
 const tile=(g,label,icon)=>{const [t,n]=sum(g);return '<button type="button" class="v117-tile'+((s.pm||'')===g?' on':'')+'" onclick="V117.pm(\''+g+'\')" title="Show '+(g?esc(label)+' payments only':'all payments')+'"><span class="l">'+icon+esc(label)+'</span><b>'+money(t)+'</b><small>'+n+' payment'+(n===1?'':'s')+'</small></button>';};
 const tot=rows.reduce((n,x)=>n+x.amt,0);
 const range=(s.pfrom||s.pto)?us(s.pfrom)+' to '+us(s.pto):'All dates';
 return '<div class="v117-tiles">'+tile('','All',ic('list','#44546a'))+tile('Comcheck','Comcheck',PIC.com())+tile('Zelle','Zelle',PIC.zel())+tile('Credit Card','Credit Card',PIC.cc())+tile('Other','Other',PIC.cus())+'</div>'+
  '<div class="v33e-wrap v117-wrap"><div class="v33e-scroll"><table class="v33e-t v117-t" id="v117Tbl" data-title="Maintenance Payments'+(s.pm?' — '+esc(s.pm):'')+'" data-range="Serviced '+esc(range)+'" data-count="'+rows.length+'"><thead><tr>'+COLS.map(c=>'<th data-k="'+c[0]+'">'+c[1]+'</th>').join('')+'</tr></thead><tbody>'+
  (rows.length?rows.map(r=>'<tr ondblclick="TMSV9.openWO(\''+esc(r.id)+'\')" title="Double-click to open the work order">'+COLS.map(c=>'<td data-k="'+c[0]+'" class="'+(c[0]==='amt'?'r nw':'')+'">'+(c[0]==='pm'?payCell(r.pm):esc(cval(r,c[0])))+'</td>').join('')+'</tr>').join(''):'<tr><td colspan="'+COLS.length+'" class="v33m-no">No payments in this period. Payments come from work orders created with this version or later.</td></tr>')+
  '</tbody></table></div><div class="v33e-foot v117-foot"><span>'+(s.pm?'Showing: '+esc(s.pm):'Click a box to show only that method.')+'</span><span class="v33e-fr"><em class="v33e-fa">'+esc(s.pm||'All')+' <b>'+money(tot)+'</b></em></span></div></div>';
}
function payView(){
 const s=pst(),rows=payRows(s);
 const chip=(p,l)=>'<button type="button" class="v33-chip '+(s.ppreset===p?'on':'')+'" onclick="V117.chip(\''+p+'\')">'+l+'</button>';
 const tools='<span class="v33tq"><label class="v33-qb">Search: <input class="v33-q" type="text" autocomplete="off" spellcheck="false" value="'+esc(s.pq||'')+'" oninput="V117.q(this)"></label><div class="v33e-kp"><span id="v117Cnt">'+rows.length+' record'+(rows.length===1?'':'s')+'</span></div></span>'+
  '<span class="v33tl"><button type="button" class="v33e-ic '+(s.pbar?'hon':'')+'" title="Period" aria-label="Period" onclick="V117.bar()">'+ic('clock','#5a6b7e',1.7).replace('v117-ic','v117-ic big')+'</button>'+
  '<button type="button" class="v33e-ic v33e-cb" onclick="V117.copy(this)" title="Copy table" aria-label="Copy table">'+V33E_ICT+'</button>'+
  '<button type="button" class="v33e-ic v33e-cb" onclick="V117.pic(this)" title="Copy picture" aria-label="Copy picture">'+V33E_ICP+'</button>'+
  '<span class="v33e-ig"><button type="button" class="v33e-ic" title="Refresh" aria-label="Refresh" onclick="V117.refresh()"><svg class="pcs-icon" aria-hidden="true"><use href="#pcs-refresh"></use></svg></button><button type="button" class="v33e-ic" title="Print" aria-label="Print" onclick="window.print()" style="margin-left:auto"><svg class="pcs-icon" aria-hidden="true"><use href="#pcs-print"></use></svg></button></span></span>';
 let tabs=v33Tabs('pay');
 tabs=tabs.indexOf('<span class="v33tl"></span>')>=0?tabs.replace('<span class="v33tl"></span>',tools):tabs.replace(/<\/div>\s*$/,tools+'</div>');
 const bar=s.pbar?'<div class="v117-pbar"><div class="v33-chips">'+chip('week','This week')+chip('lastweek','Last week')+chip('month','This month')+chip('lastmonth','Last month')+chip('all','All dates')+'</div><div class="v33-fields"><label>From<input type="date" value="'+esc(s.pfrom||'')+'" onchange="V117.dt(\'pfrom\',this.value)"></label><label>To<input type="date" value="'+esc(s.pto||'')+'" onchange="V117.dt(\'pto\',this.value)"></label></div></div>':'';
 return '<div class="v33 v33x v117p">'+tabs+bar+'<div id="v117Body" class="v117-body">'+payBody(s)+'</div></div>';
}
{const prev=v33Tabs;
v33Tabs=function(a){let h=prev.apply(this,arguments);
 if(h.indexOf("'pay')")<0){const b='<button type="button" class="v33tab '+(a==='pay'?'on':'')+'" onclick="TMSV33M.view(\'maintreports\',\'pay\')">Payments</button>';const k=h.lastIndexOf('class="v33tab');const e=k>=0?h.indexOf('</button>',k):-1;if(e>=0)h=h.slice(0,e+9)+b+h.slice(e+9);}
 return h;};}
{const prev=v8ReportFrame;
v8ReportFrame=function(kind){if(kind==='maintreports'){let v='';try{v=v31State(kind).view;}catch(e){}if(v==='pay'){try{return payView();}catch(e){try{console.warn('payments view',e);}catch(_){}v31State(kind).view='expense';}}}return prev.apply(this,arguments);};}
function reBody(){const s=pst(),b=document.getElementById('v117Body');if(!b){v5Rerender('maintreports');return;}b.innerHTML=payBody(s);const c=document.getElementById('v117Cnt');if(c){const n=payRows(s).length;c.textContent=n+' record'+(n===1?'':'s');}}
function tableOut(){const s=pst(),rows=payRows(s);const clean=x=>String(x==null?'':x).replace(/[\t\r\n]+/g,' ').trim();
 const tot=rows.reduce((n,x)=>n+x.amt,0);
 const tsv=[COLS.map(c=>c[1]).join('\t')].concat(rows.map(r=>COLS.map(c=>clean(cval(r,c[0]))).join('\t'))).concat(['Total\t\t\t\t\t'+(s.pm||'All')+'\t'+money(tot)]).join('\n');
 const html='<table border="1" cellspacing="0" cellpadding="4" style="border-collapse:collapse;font-family:Tahoma,Arial;font-size:12px"><tr>'+COLS.map(c=>'<th style="background:#ececec;text-align:left">'+esc(c[1])+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+COLS.map(c=>'<td>'+esc(clean(cval(r,c[0])))+'</td>').join('')+'</tr>').join('')+'<tr><th colspan="5" style="text-align:left">Total</th><th style="text-align:left">'+esc(s.pm||'All')+'</th><th>'+money(tot)+'</th><th></th></tr></table>';
 return {rows,tsv,html,tot};}
const flash=(btn,t)=>{try{v33eOk(btn,t);}catch(e){}};
window.V117={
 isNewWO,payRows:()=>payRows(pst()),
 pm(g){const s=pst();s.pm=(s.pm===g?'':g);reBody();},
 q(inp){pst().pq=inp.value;reBody();},
 bar(){const s=pst();s.pbar=!s.pbar;v5Rerender('maintreports');},
 chip(p){const s=pst();s.ppreset=p;if(p==='all'){s.pfrom='';s.pto='';}else [s.pfrom,s.pto]=v31Range(p);v5Rerender('maintreports');},
 dt(k,v){const s=pst();s[k]=v;s.ppreset='custom';v5Rerender('maintreports');},
 refresh(){try{if(window.TMSV33H&&TMSV33H.refresh){TMSV33H.refresh();return;}}catch(e){}v5Rerender('maintreports');},
 copy(btn){const o=tableOut();const done=()=>flash(btn,'Table copied');const fb=()=>{const a=document.createElement('textarea');a.value=o.tsv;document.body.append(a);a.select();try{document.execCommand('copy');}catch(e){}a.remove();done();};
  try{if(window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write){navigator.clipboard.write([new ClipboardItem({'text/plain':new Blob([o.tsv],{type:'text/plain'}),'text/html':new Blob([o.html],{type:'text/html'})})]).then(done,fb);return;}}catch(e){}fb();},
 pic(btn){const s=pst(),o=tableOut(),rows=o.rows;if(!rows.length)return;const dk=document.body.classList.contains('v14-dark');
  const C=dk?{bg:'#17212d',hd:'#243244',tx:'#e8eef5',z:'#1b2837'}:{bg:'#ffffff',hd:'#ececec',tx:'#222222',z:'#f4f4f4'};
  const F='12px Tahoma,Arial,sans-serif',FB='bold 12px Tahoma,Arial,sans-serif',sc=2,rh=24,pad=10,cv=document.createElement('canvas'),x=cv.getContext('2d');
  const W=COLS.map(c=>{x.font=FB;let m=x.measureText(c[1]).width;x.font=F;rows.forEach(r=>{m=Math.max(m,x.measureText(String(cval(r,c[0]))).width);});return Math.min(Math.ceil(m)+16,260);});
  const tw=W.reduce((a,b)=>a+b,0),TW=Math.max(tw,420),H=pad*2+34+rh*(rows.length+2);cv.width=(TW+pad*2)*sc;cv.height=H*sc;x.scale(sc,sc);
  x.fillStyle=C.bg;x.fillRect(0,0,TW+pad*2,H);x.textBaseline='middle';x.fillStyle=C.tx;x.font='bold 15px Tahoma,Arial,sans-serif';x.textAlign='left';
  x.fillText('Maintenance Payments'+(s.pm?' — '+s.pm:'')+'   |   '+((s.pfrom||s.pto)?us(s.pfrom)+' to '+us(s.pto):'All dates'),pad,pad+12);
  let y=pad+34;const line=(vals,bold,bg)=>{if(bg){x.fillStyle=bg;x.fillRect(pad,y,tw,rh);}let cx=pad;vals.forEach((v,i)=>{const R=COLS[i][0]==='amt';x.fillStyle=C.tx;x.font=bold?FB:F;x.textAlign=R?'right':'left';let t=String(v==null?'':v);while(t.length>1&&x.measureText(t).width>W[i]-12)t=t.slice(0,-2)+'…';x.fillText(t,R?cx+W[i]-7:cx+7,y+rh/2);cx+=W[i];});y+=rh;};
  line(COLS.map(c=>c[1]),true,C.hd);rows.forEach((r,i)=>line(COLS.map(c=>cval(r,c[0])),false,i%2?C.z:null));
  line(['Total ('+rows.length+')','','','','',s.pm||'All',money(o.tot),''],true,C.hd);
  const done=()=>flash(btn,'Picture copied');
  try{cv.toBlob(b=>{try{navigator.clipboard.write([new ClipboardItem({'image/png':b})]).then(done,()=>{});}catch(e){}},'image/png');}catch(e){}}
};
})();
