import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev("setRibbon('fleet')"); await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(1000)
        print("KEYS",await ev("[...mdiWindows.keys()].join(',')"));print("TXT",await ev("document.querySelector('.mdi-child[data-mdi-key=maintreports]')?.innerText.slice(0,200)"))
        await pg.screenshot(path='/tmp/mr.png'); print(errs[:4]); await b.close()
asyncio.run(main())
