import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await seed(pg,ev)
        # fold company, scroll to repairs
        await ev("(()=>{const d=document.querySelector('.est-host details[data-p=co]');d.open=false;return 1})()")
        await ev("document.querySelector('.est-host .rep').scrollIntoView({block:'start'})")
        await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/s3.png')
        await ev("document.querySelector('.est-host details[data-p=tot]').scrollIntoView({block:'start'})")
        await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/s4.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
