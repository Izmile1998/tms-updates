import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/v1.png')
        print('preview info',await ev("document.querySelector('.est-host .pgn').innerText"),'| page total',await ev("document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' ')"),'| estimates',await ev("EST.ed.getState().estimates.length"))
        await seed(pg,ev)
        await ev("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','cus','veh','inv','com'].forEach(k=>o(k).open=false);return 1})()")
        await pg.wait_for_timeout(200); await pg.mouse.move(5,5)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/v2.png')
        await pg.locator(H+' .rep').first.locator('.itc').nth(4).click(); await pg.wait_for_timeout(300)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/v3.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
