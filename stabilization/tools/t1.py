import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/s1.png')
        print(await seed(pg,ev))
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/s2.png')
        print('total',await ev("document.querySelector('.est-host .sbt').textContent"), await ev("EstimateCore.totals(EST.ed.getState().estimates.find(e=>e.number==='24364'),EST.ed.getState().settings).grand"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
