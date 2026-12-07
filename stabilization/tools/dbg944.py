import asyncio
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1280,720); await clean(pg)
        await ev(SEED()); await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
        await ev("mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:820,height:500});TMSV42.set('view','detailed')"); await pg.wait_for_timeout(600)
        print(await ev("[...document.querySelectorAll('.mdi-child[data-mdi-key=aaarep] .aaa-t td')].filter(td=>td.scrollWidth>td.clientWidth+1).map(td=>td.className+'|'+td.textContent.slice(0,40)+'|'+td.clientWidth+'/'+td.scrollWidth)"))
        await b.close()
asyncio.run(main())
