"""1.0.974 - pop-ups belong to their window (V974L), on top of p22.

Most small pop-ups (filter lists, zoom, "show on card", month picker, quick menu, export choices, autocomplete lists,
detail panels and confirmations that are not full-screen) are added to the page itself, above every window, so a
window brought to the front could not cover them. Each is now tied to the window it was opened from:
- a window in front of its window covers it (the covered part is cut away and clicks there go to that window);
  clicking its window again shows it whole;
- it is kept inside its window's area, and it moves with the window;
- it is hidden while its window is minimized, and when its window closes;
- full-screen dialogs (they block every window anyway), app-wide dialogs (sign-in, System Message, Sync details),
  messages at the bottom and pop-ups opened from outside any window keep their place above everything.
Nothing is moved in the page; the pop-ups' own code (placement, closing, Esc) is unchanged.
"""
import json

def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)

CSS = r"""
.v974-lhid{visibility:hidden!important;pointer-events:none!important}
.v110-ro .v974-np .v974-cmp,.v110-ro .v974-np .v974-tip{display:none!important}
.v110-ro .v974-np .v29-notes:after{content:"View only";display:block;padding:8px 12px;color:#6b7684;font-size:11.5px;border-top:1px solid #e1e7ef}
body.v14-dark .v110-ro .v974-np .v29-notes:after{color:#9fb0c6;border-color:#33445c}
"""

JS = r"""
/* V974L: pop-ups opened from a window are layered with that window */
(function(){
 const SKIP=/toast|Toast|prog|Busy|Conn|v45Upd|Lock|Quit|v974-np|li-im|v811Find|Canvas|GradDefs|pdot|v64Up|v937|v963|v13Notice|v65|v52Menu|v122|v11-shade|sign|login|Login/;
 const T=new Map();let lastWin=null,lastAt=0,raf=0;
 const winOf=t=>{if(!t||!t.closest)return null;const w=t.closest('.mdi-child');if(w)return w;for(const [el,s] of T)if(el.contains(t))return s.win;return null;};
 const note=e=>{const w=winOf(e.target)||(e.type==='keydown'&&winOf(document.activeElement));lastWin=w||null;lastAt=performance.now();if(T.size){go();setTimeout(go,120);setTimeout(go,600);}};
 ['pointerdown','mousedown','contextmenu','keydown','focusin'].forEach(k=>document.addEventListener(k,note,true));
 const fresh=()=>lastWin&&lastWin.isConnected&&performance.now()-lastAt<2500?lastWin:null;
 const name=el=>(el.id||'')+' '+(typeof el.className==='string'?el.className:'');
 function track(el){if(!(el instanceof HTMLElement)||T.has(el))return;if(/^(SCRIPT|STYLE|LINK|DATALIST|CANVAS|TEMPLATE|IFRAME)$/.test(el.tagName))return;if(SKIP.test(name(el)))return;
  const w=fresh();if(!w)return;T.set(el,{win:w,base:null,own:null,vis:false,tx:0,ty:0});go();}
 new MutationObserver(ms=>{for(const m of ms)m.addedNodes.forEach(n=>{if(n.parentNode===document.body)track(n);});}).observe(document.body,{childList:true});
 const visible=el=>el.isConnected&&!el.hidden&&el.getClientRects().length>0&&getComputedStyle(el).display!=='none';
 const winUp=w=>w&&w.isConnected&&w.getClientRects().length>0&&getComputedStyle(w).display!=='none'&&!w.classList.contains('minimized')&&!w.classList.contains('mdi-min');
 const zi=w=>parseInt(getComputedStyle(w).zIndex,10)||0;
 function reset(el){el.classList.remove('v974-lhid');el.style.removeProperty('clip-path');el.style.removeProperty('translate');}
 function cells(outer,holes){/* visible part = outer minus every hole, as non-overlapping rectangles */
  const xs=new Set([outer.l,outer.r]),ys=new Set([outer.t,outer.b]);holes.forEach(h=>{xs.add(Math.min(Math.max(h.l,outer.l),outer.r));xs.add(Math.min(Math.max(h.r,outer.l),outer.r));ys.add(Math.min(Math.max(h.t,outer.t),outer.b));ys.add(Math.min(Math.max(h.b,outer.t),outer.b));});
  const X=[...xs].sort((a,b)=>a-b),Y=[...ys].sort((a,b)=>a-b),out=[];
  for(let i=0;i<X.length-1;i++)for(let j=0;j<Y.length-1;j++){const cx=(X[i]+X[i+1])/2,cy=(Y[j]+Y[j+1])/2;if(X[i+1]-X[i]<0.5||Y[j+1]-Y[j]<0.5)continue;if(holes.some(h=>cx>h.l&&cx<h.r&&cy>h.t&&cy<h.b))continue;out.push([X[i],Y[j],X[i+1],Y[j+1]]);}
  return out;}
 function step(el,s){
  if(!el.isConnected){T.delete(el);return;}
  const vis=visible(el);
  if(!vis){s.vis=false;return;}
  if(!s.vis){/* (re)shown: a reused pop-up belongs to the window it was opened from this time */const w=fresh();if(w&&w!==s.win){s.win=w;delete s.gone;}s.base=null;s.own=null;s.tx=0;s.ty=0;el.style.removeProperty('translate');s.vis=true;}
  if(!s.win.isConnected){/* its window is gone: a reused pop-up placed again from another window moves over to that window */
   const f=fresh(),q=el.getBoundingClientRect(),own0=[q.left-s.tx,q.top-s.ty,q.width,q.height].map(v=>Math.round(v)).join();
   if(f&&f!==s.win&&s.gone!==undefined&&own0!==s.gone){s.win=f;s.base=null;s.own=null;s.tx=0;s.ty=0;el.style.removeProperty('translate');delete s.gone;}
   else{if(s.gone===undefined)s.gone=own0;el.classList.add('v974-lhid');return;}}
  const w=s.win;
  if(!winUp(w)){el.classList.add('v974-lhid');return;}
  el.classList.remove('v974-lhid');
  const wr=w.getBoundingClientRect();
  const r1=el.getBoundingClientRect();
  if(r1.width>=innerWidth*0.85&&r1.height>=innerHeight*0.85){reset(el);T.delete(el);return;}/* full-screen: a dialog over everything */
  const own=[r1.left-s.tx,r1.top-s.ty,r1.width,r1.height].map(v=>Math.round(v)).join();
  if(s.own!==own||!s.base){s.own=own;s.base=[wr.left,wr.top];if(s.tx||s.ty){s.tx=0;s.ty=0;}}
  /* moves with its window, and is kept inside it */
  let tx=wr.left-s.base[0],ty=wr.top-s.base[1];
  const L=r1.left-s.tx+tx,Tp=r1.top-s.ty+ty,R=L+r1.width,B=Tp+r1.height;
  if(r1.width<=wr.width){if(R>wr.right)tx+=wr.right-R;else if(L<wr.left)tx+=wr.left-L;}
  if(r1.height<=wr.height){if(B>wr.bottom)ty+=wr.bottom-B;else if(Tp<wr.top)ty+=wr.top-Tp;}
  tx=Math.round(tx);ty=Math.round(ty);
  if(tx!==s.tx||ty!==s.ty){s.tx=tx;s.ty=ty;if(tx||ty)el.style.setProperty('translate',tx+'px '+ty+'px');else el.style.removeProperty('translate');}
  /* covered by any window in front of its own, and cut to its own window */
  const r=el.getBoundingClientRect(),z=zi(w);
  const holes=[];document.querySelectorAll('.mdi-child').forEach(o=>{if(o===w||!winUp(o)||zi(o)<=z)return;const q=o.getBoundingClientRect();if(q.right<=r.left||q.left>=r.right||q.bottom<=r.top||q.top>=r.bottom)return;holes.push({l:q.left,t:q.top,r:q.right,b:q.bottom});});
  const outer={l:Math.max(r.left,wr.left),t:Math.max(r.top,wr.top),r:Math.min(r.right,wr.right),b:Math.min(r.bottom,wr.bottom)};
  const full=!holes.length&&outer.l<=r.left+0.5&&outer.t<=r.top+0.5&&outer.r>=r.right-0.5&&outer.b>=r.bottom-0.5;
  let cp='';
  if(!full){if(outer.r<=outer.l||outer.b<=outer.t){el.classList.add('v974-lhid');return;}
   const c=cells(outer,holes);if(!c.length){el.classList.add('v974-lhid');return;}
   const ox=r.left,oy=r.top;cp='path("'+c.map(([a,b,cc,d])=>'M'+(a-ox).toFixed(1)+' '+(b-oy).toFixed(1)+'H'+(cc-ox).toFixed(1)+'V'+(d-oy).toFixed(1)+'H'+(a-ox).toFixed(1)+'Z').join(' ')+'")';}
  if(el.style.clipPath!==cp){if(cp)el.style.setProperty('clip-path',cp);else el.style.removeProperty('clip-path');}
 }
 function tick(){raf=0;let any=false;for(const [el,s] of [...T]){try{step(el,s);}catch(e){}if(s.vis)any=true;}if(any)raf=requestAnimationFrame(tick);}
 function go(){if(!raf)raf=requestAnimationFrame(tick);}
 window.__v974L={size:()=>T.size,list:()=>[...T].map(([el,s])=>[name(el).trim(),s.win&&s.win.dataset.mdiKey])};
})();
"""

def patch(s):
    # view-only windows: the note pop-up and the invoice list now live inside the window, so the view-only guard
    # covers them. Their close buttons and the date picker's Cancel must still work; the writing row is hidden.
    s = rep(s, "{const ok=t=>t.closest('.mdi-title,.v110-ask,.est-host.est-ro')",
               "{const ok=t=>t.closest('.mdi-title,.v110-ask,.est-host.est-ro,.v974-x,.li-imx')")
    i = s.index('/* ---------- V927 / V937: Estimates window')
    js = "\n/* V974L */\n(function(){const st=document.createElement('style');st.id='v974lCss';st.textContent=" + json.dumps(CSS) + ";document.head.appendChild(st);})();\n" + JS
    assert s.count('V974L:') == 0
    return s[:i] + js + s[i:]
