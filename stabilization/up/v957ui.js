/* ===== V957: window behaviour =====
   1) a window cannot be made narrower than its tool bar, so every button stays reachable at the smallest size
   2) Ctrl+F puts the cursor in the search box of the window you are working in (the browser's own Find is
      used when that window has no search box)
   3) column widths in the Truck Database, PTI, Chains and Ready Units are kept for each user, not shared */
const V957_BARS='.aaa-bar,.v33e-bar,.v92-bar,.v89-row,.v89-cc-f';
function v957Need(win){if(!win||!win.el)return 0;const now=Date.now();if(win.__needT&&now-win.__needT<250)return win.__need||0;win.__needT=now;
 let need=0;try{const W=win.el.getBoundingClientRect().width;
  for(const bar of win.el.querySelectorAll(V957_BARS)){if(!bar.offsetParent)continue;const bw=bar.getBoundingClientRect().width;const w0=bar.style.width,f0=bar.style.flex;bar.style.width='min-content';bar.style.flex='none';const mc=Math.ceil(bar.getBoundingClientRect().width);bar.style.width=w0;bar.style.flex=f0;
   need=Math.max(need,mc+Math.max(0,Math.round(W-bw)));
   /* and whatever still sticks out of the bar at the current size */
   const br=bar.getBoundingClientRect().right;let mx=0;for(const c of bar.querySelectorAll('button,input,select,a,label')){if(!c.offsetParent)continue;const rr=c.getBoundingClientRect().right;if(rr>mx)mx=rr;}
   if(mx>br+1)need=Math.max(need,Math.ceil(W+(mx-br)+4));}}catch(e){}
 win.__need=need;return need;}
{const o=v18MinWidth;v18MinWidth=function(win){const m=o.apply(this,arguments);if(!win||win.key==='leaseinv'||win.key==='leasedisp')return m;const max=Math.max(315,mdiDesktop().clientWidth-6);const n=v957Need(win);return n>m?Math.min(max,n):m;};}
/* a window that opens narrower than its tool bar is widened to fit (when the workspace has room) */
{const o=mdiOpen;mdiOpen=function(key){const had=mdiWindows.has(key);const r=o.apply(this,arguments);if(!had)setTimeout(()=>v957Fit(mdiWindows.get(key)),120);return r;};}
/* after a resize ends, anything still sticking out widens the window to fit */
function v957Fit(w){try{if(!w||w.maximized||!w.el.isConnected)return;w.__needT=0;const n=v18MinWidth(w),R=w.el.getBoundingClientRect();if(n>R.width+1){const D=mdiDesktop().getBoundingClientRect();mdiSetRect(w,{left:Math.max(0,Math.min(R.left-D.left,D.width-n-2)),top:R.top-D.top,width:n,height:R.height});}}catch(e){}}
document.addEventListener('pointerup',e=>{try{if(!e.target||!e.target.closest||!e.target.closest('.mdi-resize'))return;const el=e.target.closest('.mdi-child');const w=el&&mdiWindows.get(el.dataset.mdiKey);if(w)setTimeout(()=>v957Fit(w),60);}catch(x){}},true);
/* Ctrl+F: the search box of the active window */
document.addEventListener('keydown',e=>{if(!(e.ctrlKey||e.metaKey)||e.altKey||e.shiftKey||String(e.key).toLowerCase()!=='f')return;
 try{const key=typeof mdiActive!=='undefined'?mdiActive:null,w=key&&mdiWindows.get(key);if(!w||!w.el)return;
  const ok=x=>x&&x.offsetParent&&!x.disabled&&!x.readOnly;
  let c=[...w.el.querySelectorAll('input[type=search],input.li-q,input.v92-q,input[class*="search"],input[id*="earch"],input[placeholder*="earch"],input[aria-label*="earch"],input[title*="earch"]')].find(ok);
  if(!c){for(const l of w.el.querySelectorAll('label')){if(!/^\s*search\b/i.test(l.textContent||''))continue;const x=l.querySelector('input')||(l.htmlFor&&document.getElementById(l.htmlFor))||(l.nextElementSibling&&l.nextElementSibling.matches&&l.nextElementSibling.matches('input')?l.nextElementSibling:null);if(ok(x)){c=x;break;}}}
  if(!c)return;e.preventDefault();e.stopPropagation();c.focus();try{c.select();}catch(x){}}catch(x){}},true);
