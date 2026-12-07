import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1400,900); await clean(pg)
        await ev("setRibbon('fleet')"); await ev("mdiOpen('invreports')"); await pg.wait_for_timeout(700); await ev("LI.irPBar()"); await pg.wait_for_timeout(300)
        print(await ev("(()=>{const i=document.querySelector('.irp-pbar input.irp-d'),c=getComputedStyle(i);return [c.height,c.paddingTop,c.paddingBottom,c.boxSizing,c.lineHeight,i.getBoundingClientRect().height,getComputedStyle(i.parentElement).height]})()"))
        await b.close()
asyncio.run(main())
