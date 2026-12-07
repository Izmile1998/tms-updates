import asyncio
from base import *
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
O='C:/Users/USER/Desktop/PCS/work/final936/'
async def main():
    import os; os.makedirs(O,exist_ok=True)
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); await seed(pg,ev)
        await ev("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','cus','veh','inv','com'].forEach(k=>o(k).open=false);return 1})()")
        await pg.mouse.move(5,5); await pg.wait_for_timeout(300)
        await pg.locator(H+' .rep').first.locator('.itc').nth(1).locator('.imenu').click(); await pg.wait_for_timeout(250)
        await pg.locator(W).screenshot(path=O+'1 Item rows with action menu.png')
        await pg.mouse.click(700,600); await pg.wait_for_timeout(100)
        await pg.locator(H+' .top .pdfc').click(); await pg.wait_for_timeout(250)
        await pg.screenshot(path=O+'2 Download PDF options.png',clip={'x':700,'y':185,'width':780,'height':200})
        await pg.mouse.click(700,600)
        await ev("(()=>{EST.ui.mode='preview';estMount(true);return 1})()"); await pg.wait_for_timeout(600)
        await pg.screenshot(path=O+'3 Toolbar with transparent add button.png',clip={'x':30,'y':185,'width':760,'height':80})
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        await b.close()
asyncio.run(main())
