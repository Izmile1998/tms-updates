import asyncio
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
        k=await ev("[...aaaRepD.R.L].find(e=>e.src==='inv').key"); await ev(f"TMSV42.cls('{k}')")
        for t in [100,400,1200,2500]:
            await pg.wait_for_timeout(t)
            print(t, await ev("(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaa-dlg]');const d=w.querySelector('.aaa-kv dt');return [getComputedStyle(d).fontSize,getComputedStyle(w).transform,w.getBoundingClientRect().width,w.style.width,getComputedStyle(w.querySelector('.aaa-dw')).zoom]})()"))
        await pg.screenshot(path='/tmp/cls.png')
        await b.close()
asyncio.run(main())
