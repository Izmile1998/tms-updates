import asyncio
from base import *
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); await seed(pg,ev)
        await ev("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','cus','veh','inv','com'].forEach(k=>o(k).open=false);return 1})()")
        await pg.mouse.move(5,5); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/a1.png')
        # keyboard: focus the first row's menu and open it with Enter
        await pg.locator(H+' .rep').first.locator('.itc').nth(1).locator('.imenu').focus(); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200)
        print('menu focused item:',await ev("document.activeElement.textContent"))
        await pg.keyboard.press('ArrowDown'); print('after down:',await ev("document.activeElement.textContent"))
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/a2.png')
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400)
        print('order:',await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return e.sections[0].items.slice(0,3).map(i=>i.d).join(' / ')})()"))

        # enter on a folded row opens it
        await pg.locator(H+' .rep').first.locator('.itc').first.focus(); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        print('opened by keyboard:',await ev("document.activeElement.className"),await ev("document.querySelector('.est-host .rep .it').className"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        await b.close()
asyncio.run(main())
