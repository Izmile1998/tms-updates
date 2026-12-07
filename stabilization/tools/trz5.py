import asyncio, json
from base import *
from aaaseed import SEED
async def chk(pg,ev,name,hsel,thsel):
    h=pg.locator(hsel).first
    if not await h.count(): print(name,'no handle');return
    bb=await h.bounding_box(); x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
    await ev(f"window.__t=document.querySelector(\"{thsel}\");1")
    await pg.mouse.move(x,y); await pg.mouse.down(); er=[]
    for i in range(1,7):
        await pg.mouse.move(x+15*i,y); await ev("new Promise(r=>requestAnimationFrame(()=>r(1)))")
        er.append(round(abs(await ev("window.__t.getBoundingClientRect().right")-(x+15*i)),1))
    await pg.mouse.up(); await pg.wait_for_timeout(200)
    print(name,'distance edge↔mouse',er)
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("setRibbon('fleet');mdiOpen('maintreports')"); await pg.wait_for_timeout(1500)
        await chk(pg,ev,'Maintenance Reports','#v33eTbl thead th:nth-child(3) .rz','#v33eTbl thead th:nth-child(3)')
        for k in ['citations','hr','safety','invreports','tolls']:
            await ev(f"(()=>{{try{{mdiOpen('{k}')}}catch(e){{}};return 1}})()"); await pg.wait_for_timeout(1500)
            sel=await ev(f"(()=>{{const w=document.querySelector('.mdi-child[data-mdi-key={k}]');if(!w)return '';const h=w.querySelector('thead th:nth-child(3) .v80-rz, thead th:nth-child(3) .li-rz');return h?h.className:''}})()")
            if sel: await chk(pg,ev,k,f'.mdi-child[data-mdi-key={k}] thead th:nth-child(3) .'+sel.split()[0],f'.mdi-child[data-mdi-key={k}] thead th:nth-child(3)')
            else: print(k,'no resize handle')
            await ev(f"(()=>{{try{{mdiClose(mdiWindows.get('{k}'))}}catch(e){{}};return 1}})()")
        print([e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e][:4])
        await b.close()
asyncio.run(main())
