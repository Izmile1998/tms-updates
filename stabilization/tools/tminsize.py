"""Smallest window size reached by dragging the corner, and which controls are cut off there (before/after)."""
import asyncio, json, sys, os
from apop import boot, closeall
LABEL=sys.argv[1]; OUT=f'C:/Users/USER/Desktop/PCS/up/evidence/minsize_{LABEL}.json'; SH=f'C:/Users/USER/Desktop/PCS/up/evidence/minsize_{LABEL}/'; os.makedirs(SH,exist_ok=True)
W=[('fleet','aaarep'),('fleet','tollreports'),('fleet','invreports'),('fleet','maintreports'),('fleet','fuelreports'),('fleet','leaseinv'),('fleet','workorders'),('fleet','fleetdb'),('hr','drivers'),('management','mgmt_companies'),('management','mgmt_users'),('management','mgmt_datatools'),('training','training')]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); res={}
        for tab,k in W:
            await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(1000)
            if not await ev(f"mdiWindows.has('{k}')"): res[k]={'missing':True}; continue
            await ev(f"(()=>{{const w=mdiWindows.get('{k}');mdiSetRect(w,{{left:30,top:30,width:1300,height:760}});return 1}})()"); await pg.wait_for_timeout(500)
            gb=await pg.locator(f".mdi-child[data-mdi-key=\"{k}\"] .mdi-resize.se").bounding_box()
            await pg.mouse.move(gb['x']+gb['width']/2,gb['y']+gb['height']/2); await pg.mouse.down(); await pg.mouse.move(60,60,steps=12); await pg.mouse.up(); await pg.wait_for_timeout(800)
            m=json.loads(await ev(f"""(()=>{{const w=mdiWindows.get('{k}'),el=w.el,r=el.getBoundingClientRect(),p=w.pane||el;
              const scrollAnc=x=>{{for(let e=x.parentElement;e&&e!==el;e=e.parentElement){{const cs=getComputedStyle(e);if((cs.overflowX==='auto'||cs.overflowX==='scroll')&&e.scrollWidth>e.clientWidth+1)return true;}}return false;}};
              const cut=[...p.querySelectorAll('button,select,input,a')].filter(x=>{{const b=x.getBoundingClientRect();return b.width>0&&x.offsetParent&&b.right>r.right+1;}});
              const unreach=cut.filter(x=>!scrollAnc(x));
              return JSON.stringify({{min:[el.offsetWidth,el.offsetHeight],cut_right:cut.length,cut_and_not_scrollable:unreach.length,names:unreach.slice(0,8).map(x=>(x.title||x.getAttribute('aria-label')||x.innerText||x.placeholder||x.tagName).trim().slice(0,28))}})}})()"""))
            res[k]=m; print(k,json.dumps(m),flush=True)
            await pg.screenshot(path=SH+k+'_minimum.png')
            await closeall(pg,ev)
        json.dump(res,open(OUT,'w'),indent=1); await b.close()
asyncio.run(main())
