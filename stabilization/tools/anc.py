import asyncio, json
from apop import boot, closeall
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        for tab,k in [('fleet','aaarep'),('fleet','invreports')]:
            await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(1000)
            await ev(f"(()=>{{const w=mdiWindows.get('{k}');mdiSetRect(w,{{left:30,top:30,width:1300,height:760}});return 1}})()"); await pg.wait_for_timeout(400)
            gb=await pg.locator(f".mdi-child[data-mdi-key=\"{k}\"] .mdi-resize.se").bounding_box()
            await pg.mouse.move(gb['x']+gb['width']/2,gb['y']+gb['height']/2); await pg.mouse.down(); await pg.mouse.move(60,60,steps=12); await pg.mouse.up(); await pg.wait_for_timeout(800)
            print(await ev(f"""(()=>{{const w=mdiWindows.get('{k}'),el=w.el,r=el.getBoundingClientRect();const cut=[...el.querySelectorAll('button,select,input,a')].filter(x=>{{const b=x.getBoundingClientRect();return b.width>0&&x.offsetParent&&b.right>r.right+1;}});
              return JSON.stringify(cut.map(x=>{{const out=[];for(let e=x;e&&e!==el;e=e.parentElement){{const cs=getComputedStyle(e);out.push((e.className||e.tagName)+'['+cs.display+','+cs.position+','+cs.overflowX+',w'+Math.round(e.getBoundingClientRect().width)+']');}}return out.slice(0,7).join(' < ');}}))}})()"""))
            await closeall(pg,ev)
        await b.close()
asyncio.run(main())
