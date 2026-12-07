import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H='.mdi-child[data-mdi-key=estimates] .est-host'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await seed(pg,ev)
        r=await ev("(()=>{const r=document.querySelector('.est-host .split').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        # drag the splitter to make the editor wider
        await pg.mouse.move(r[0],r[1]);await pg.mouse.down();await pg.mouse.move(r[0]+120,r[1],steps=6);await pg.mouse.move(r[0]+220,r[1],steps=6);await pg.mouse.up()
        await pg.wait_for_timeout(300)
        print('panel width',await ev("document.querySelector('.est-host .edc').getBoundingClientRect().width"),'stored',await ev("localStorage.getItem('estmaker-panel-w')"))
        await ev("(()=>{document.querySelector('.est-host details[data-p=co]').open=false;document.querySelector('.est-host details[data-p=cus]').open=false;document.querySelector('.est-host details[data-p=veh]').open=false;document.querySelector('.est-host details[data-p=inv]').open=false;return 1})()")
        await ev("document.querySelector('.est-host .rep').scrollIntoView({block:'start'})")
        await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/s5.png')
        # price history on the brake chamber line
        info=await ev("(()=>{const b=[...document.querySelectorAll('.est-host .phl')].filter(x=>!x.hidden);return b.map(x=>x.id)})()")
        print('history links',info)
        await ev("(()=>{const b=[...document.querySelectorAll('.est-host .phl')].find(x=>!x.hidden);b.scrollIntoView({block:'center'});return 1})()")
        await pg.wait_for_timeout(150)
        await pg.locator(H+' .phl:not([hidden])').first.click()
        await pg.wait_for_timeout(250)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/s6.png')
        print('pop',await ev("document.querySelector('.est-host .phpop').innerText.replace(/\\n+/g,' | ')"))
        await pg.locator(H+' .phpop [data-use]').nth(1).click(); await pg.wait_for_timeout(1500)
        print('after use avg', await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return e.sections[0].items.slice(-1)[0].p})()"), await ev("document.querySelector('.est-host .sbt').textContent"), await ev("document.querySelector('.est-host .sbs').textContent"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
