import asyncio
from base import *
W='.mdi-child[data-mdi-key=estimates]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        print(await ev("[...document.querySelectorAll('.est-host .top > *')].filter(x=>x.getClientRects().length).map(x=>(x.className.split(' ').filter(c=>!/only|^ib$/.test(c))[0])||x.tagName)"))
        print('tooltip:',await ev("document.querySelector('.est-host .addinv').title"))
        await pg.locator(W+' .addinv').hover(); await pg.wait_for_timeout(250)
        await pg.screenshot(path='C:/Users/USER/Desktop/PCS/work/Toolbar 1.0.935.png',clip={'x':30,'y':185,'width':760,'height':80})
        await ev("document.body.classList.add('v14-dark')"); await pg.mouse.move(5,5); await pg.wait_for_timeout(250)
        await pg.screenshot(path='C:/Users/USER/Desktop/PCS/work/Toolbar 1.0.935 dark.png',clip={'x':30,'y':185,'width':760,'height':80})
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        await b.close()
asyncio.run(main())
