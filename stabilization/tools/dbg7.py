import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev("setRibbon('fleet')"); await ev("mdiOpen('tollreports')"); await pg.wait_for_timeout(1000)
        await ev("LI.trAaa()"); await pg.wait_for_timeout(300)
        print('TOLL', await ev("document.querySelector('.mdi-child[data-mdi-key=tollreports]').innerText.slice(0,120).replace(/\\n/g,' | ')"))
        print('ERR',[e for e in errs if 'Failed to load' not in e and 'unload' not in e][:4]); await b.close()
asyncio.run(main())
