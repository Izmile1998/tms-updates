"""Find what a window leaves behind: listeners still attached to document/window/body, observers, intervals, after close."""
import asyncio, json, sys
from apop import boot, closeall
KEY=sys.argv[1]; TAB=sys.argv[2] if len(sys.argv)>2 else 'fleet'
HOOK=r"""(()=>{if(window.__lk)return 1;window.__lk={add:[],rm:0,iv:[],obs:[]};const A=EventTarget.prototype.addEventListener,R=EventTarget.prototype.removeEventListener;
 const nm=t=>t===window?'window':t===document?'document':t===document.body?'body':(t&&t.nodeType===1?(t.isConnected?'el':'el-detached'):String(t&&t.constructor&&t.constructor.name));
 EventTarget.prototype.addEventListener=function(ty,fn,o){if(window.__lkOn)window.__lk.add.push({t:this,ty,fn,cap:!!(o===true||o&&o.capture),st:(new Error().stack||'').split('\n').slice(2,5).join(' | ')});return A.apply(this,arguments);};
 EventTarget.prototype.removeEventListener=function(ty,fn,o){if(window.__lkOn){const c=!!(o===true||o&&o.capture);const i=window.__lk.add.findIndex(x=>x.t===this&&x.ty===ty&&x.fn===fn&&x.cap===c);if(i>=0)window.__lk.add.splice(i,1);}return R.apply(this,arguments);};
 const SI=window.setInterval,CI=window.clearInterval;window.setInterval=function(f,ms){const id=SI.apply(this,arguments);if(window.__lkOn)window.__lk.iv.push({id,ms,st:(new Error().stack||'').split('\n').slice(2,4).join(' | ')});return id;};
 window.clearInterval=function(id){const i=window.__lk.iv.findIndex(x=>x.id===id);if(i>=0)window.__lk.iv.splice(i,1);return CI.apply(this,arguments);};
 for(const O of ['ResizeObserver','MutationObserver','IntersectionObserver']){const C=window[O];if(!C)continue;window[O]=class extends C{constructor(cb){super(cb);if(window.__lkOn)window.__lk.obs.push({o:this,k:O,st:(new Error().stack||'').split('\n').slice(2,4).join(' | '),dis:false});}disconnect(){const x=window.__lk.obs.find(z=>z.o===this);if(x)x.dis=true;return super.disconnect();}};}
 return 1})()"""
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        await pg.evaluate("c=>window.__ev(c)",HOOK)
        await ev(f"(()=>{{setRibbon('{TAB}');mdiOpen('{KEY}');return 1}})()"); await pg.wait_for_timeout(800); await closeall(pg,ev)
        await ev("(()=>{window.__lkOn=1;window.__lk.add=[];window.__lk.iv=[];window.__lk.obs=[];return 1})()")
        for i in range(3):
            await ev(f"(()=>{{setRibbon('{TAB}');mdiOpen('{KEY}');return 1}})()"); await pg.wait_for_timeout(900); await closeall(pg,ev); await pg.wait_for_timeout(300)
        r=await ev("""(()=>{window.__lkOn=0;const nm=t=>t===window?'window':t===document?'document':t===document.body?'body':(t&&t.nodeType===1?(t.isConnected?'el:'+(t.id||t.className||t.tagName):'DETACHED:'+(t.id||String(t.className).slice(0,40)||t.tagName)):String(t&&t.constructor&&t.constructor.name));
          const g={};for(const x of window.__lk.add){const k=nm(x.t)+' '+x.ty+' @ '+x.st.replace(/http:\\/\\/localhost:\\d+\\/index.html:/g,'L');g[k]=(g[k]||0)+1;}
          return JSON.stringify({listeners:Object.entries(g).sort((a,b)=>b[1]-a[1]).slice(0,25),intervals:window.__lk.iv.map(x=>x.ms+' @ '+x.st.replace(/http:\\/\\/localhost:\\d+\\/index.html:/g,'L')),observers:window.__lk.obs.filter(x=>!x.dis).map(x=>x.k+' @ '+x.st.replace(/http:\\/\\/localhost:\\d+\\/index.html:/g,'L'))})})()""")
        print(json.dumps(json.loads(r),indent=1)[:6000])
        await b.close()
asyncio.run(main())
