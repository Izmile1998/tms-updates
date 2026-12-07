import asyncio
from base import *
H='.mdi-child[data-mdi-key=estimates] .est-host'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); await seed(pg,ev)
        await ev("(()=>{const b=[...document.querySelectorAll('.est-host .phl')].find(x=>!x.hidden);b.scrollIntoView({block:'center'});return 1})()")
        await pg.locator(H+' .phl:not([hidden])').first.click(); await pg.wait_for_timeout(200)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        print('popover hidden',await ev("document.querySelector('.est-host .phpop').hidden"),'window open',await ev("mdiWindows.has('estimates')"))
        await pg.locator(H+' .back').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(200); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        print('saved list hidden',await ev("document.querySelector('.est-host .svp').hidden"),'window open',await ev("mdiWindows.has('estimates')"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        await b.close()
asyncio.run(main())
