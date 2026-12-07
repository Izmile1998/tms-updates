import asyncio, json
from base import *
from aaaseed import SEED
from invmin import MK
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev(MK)
        await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='Ryder';LI.openI('liRYD1')},400);return 1})()"); await pg.wait_for_timeout(1500)
        print(await ev("""(()=>{const w=mdiWindows.get('leaseinv'),p=w.pane,tb=p.querySelector('table.li-tb');const t=p.querySelector('.li-top');
          p.classList.add('li-measure');const ft=p.querySelector('.li-foot');ft.style.width='max-content';const fw=ft.scrollWidth;ft.style.width='';p.classList.remove('li-measure');
          return JSON.stringify({mins:liColMins(tb),fit:[...tb.querySelectorAll('col')].map((c,i)=>tmsFitW(tb,i,34,420,160)),foot:fw,minW:LI.minW,minH:LI.minH,needH:liNeedH(p),pane:[p.clientHeight,p.scrollHeight],kids:[...ft.children].map(c=>c.className+':'+Math.round(c.getBoundingClientRect().width))})})()"""))
        await b.close()
asyncio.run(main())
