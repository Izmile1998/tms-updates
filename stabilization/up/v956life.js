/* ===== V956: windows clean up after themselves =====
   Resize watchers and page-level listeners that a window sets up are released when the window closes, so
   opening and closing a window over a working day no longer keeps every closed copy of it in memory. */
const V956RO=new Set(),V956OWN=new WeakMap();
{const C=window.ResizeObserver;if(C&&!C.__v956){const R=class extends C{constructor(cb){super(cb);this.__t=new Set();V956RO.add(this);}
  observe(t,o){try{this.__t.add(t);}catch(e){}return super.observe(t,o);}unobserve(t){try{this.__t.delete(t);}catch(e){}return super.unobserve(t);}
  disconnect(){try{this.__t.clear();V956RO.delete(this);}catch(e){}return super.disconnect();}};R.__v956=1;window.ResizeObserver=R;}}
/* a listener on the page (document/window) that belongs to one window */
function v956Own(el,target,type,fn,opts){target.addEventListener(type,fn,opts);if(!el)return;let L=V956OWN.get(el);if(!L)V956OWN.set(el,L=[]);L.push([target,type,fn,opts]);}
function v956Dispose(el){if(!el)return;
 try{for(const ob of [...V956RO]){if(!ob.__t.size)continue;let all=true;for(const t of ob.__t){if(!(t===el||(el.contains&&el.contains(t)))){all=false;break;}}if(all)ob.disconnect();}}catch(e){}
 try{const L=V956OWN.get(el);if(L){for(const [t,ty,fn,o] of L)t.removeEventListener(ty,fn,o);V956OWN.delete(el);}}catch(e){}}
/* watchers whose every target has left the page (a window closed, or a part of it was rebuilt) are released */
function v956Sweep(){try{for(const ob of [...V956RO]){if(!ob.__t.size)continue;let gone=true;for(const t of ob.__t){if(t.isConnected){gone=false;break;}}if(gone)ob.disconnect();}}catch(e){}}
{const o=mdiTryClose;mdiTryClose=function(key){const w=mdiWindows.get(key),el=w&&w.el;const r=o.apply(this,arguments);try{if(el&&mdiWindows.get(key)!==w){v956Dispose(el);setTimeout(v956Sweep,0);}}catch(e){}return r;};}
{const o=estMount;estMount=function(){const old=EST.ed;const r=o.apply(this,arguments);try{if(old&&old!==EST.ed&&old.destroy)old.destroy();}catch(e){}setTimeout(v956Sweep,0);return r;};}
{const o=mdiTryClose;mdiTryClose=function(key){const ed=key==='estimates'?EST.ed:null;const r=o.apply(this,arguments);try{if(ed&&!mdiWindows.has('estimates')&&ed.destroy)ed.destroy();}catch(e){}return r;};}
