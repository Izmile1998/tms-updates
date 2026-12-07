import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1200)
        print(await ev("JSON.stringify([...document.querySelectorAll('.mdi-child[data-mdi-key=aaarep] button')].filter(x=>!x.closest('.aaa-body')).slice(0,8).map(x=>[x.className,x.title,x.innerHTML.slice(0,80)]))"))
        await b.close()
asyncio.run(main())
