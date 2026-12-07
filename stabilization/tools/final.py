import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
O='C:/Users/USER/Desktop/PCS/work/shots/'
async def main():
    import os; os.makedirs(O,exist_ok=True)
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); q=lambda c:ev(c)
        await seed(pg,ev)
        await pg.locator(H+' .top [data-g=back]').click(); await pg.wait_for_timeout(700)
        await pg.mouse.move(5,5)
        await pg.locator(W).screenshot(path=O+'1 Preview mode.png')
        await pg.locator(H+' .use').click(); await pg.wait_for_timeout(500)
        # open the seeded estimate again
        await q("(()=>{const S=EST.ed.getState();S.estimates=S.estimates.filter(e=>e.sections.length);const e=S.estimates.find(x=>x.number==='24364');S.current=e.id;return 1})()")
        await pg.locator(H+' .top [data-g=back]').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(200)
        await pg.locator(H+' .svr[data-open]').filter(has_text='24364').click(); await pg.wait_for_timeout(700)
        fold="(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');%s;return 1})()"
        await q(fold%"o('co').open=false;o('cus').open=false;o('veh').open=false;o('inv').open=false;o('com').open=false")
        await q("document.querySelector('.est-host .ed').scrollTop=0"); await pg.wait_for_timeout(250); await pg.mouse.move(5,5)
        await pg.locator(W).screenshot(path=O+'2 Edit mode - parts and labor.png')
        await q(fold%"o('co').open=true;o('veh').open=true")
        await q("document.querySelector('.est-host .ed').scrollTop=0"); await pg.wait_for_timeout(250)
        await pg.locator(W).screenshot(path=O+'3 Company and vehicle details.png')
        await q(fold%"o('co').open=false;o('veh').open=false")
        await q("(()=>{const b=[...document.querySelectorAll('.est-host .phl')].find(x=>!x.hidden);const ed=document.querySelector('.est-host .ed');ed.scrollTop+=b.getBoundingClientRect().top-ed.getBoundingClientRect().top-230;return 1})()")
        await pg.wait_for_timeout(200)
        await pg.locator(H+' .phl:not([hidden])').first.click(); await pg.wait_for_timeout(300)
        await pg.locator(W).screenshot(path=O+'4 Part price history.png')
        await pg.locator(H+' .phpop [data-p=x]').click(); await pg.wait_for_timeout(150)
        r=await q("(()=>{const r=document.querySelector('.est-host .split').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        await pg.mouse.move(r[0],r[1]);await pg.mouse.down();await pg.mouse.move(r[0]+110,r[1],steps=5);await pg.mouse.move(r[0]+215,r[1],steps=5);await pg.mouse.up()
        await pg.wait_for_timeout(300)
        await q("document.querySelector('.est-host .rep').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200); await pg.mouse.move(5,5)
        await pg.locator(W).screenshot(path=O+'5 Resized editing panel.png')
        await q("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(300)
        await q("document.querySelector('.est-host .ed').scrollTop=0"); await q(fold%"o('inv').open=true"); await pg.wait_for_timeout(250)
        await pg.locator(W).screenshot(path=O+'6 Dark mode.png')
        # narrowest panel check
        await q("document.body.classList.remove('v14-dark')")
        r=await q("(()=>{const r=document.querySelector('.est-host .split').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        await pg.mouse.move(r[0],r[1]);await pg.mouse.down();await pg.mouse.move(r[0]-600,r[1],steps=8);await pg.mouse.up(); await pg.wait_for_timeout(300)
        await q("document.querySelector('.est-host .rep').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200)
        print('min width',await q("Math.round(document.querySelector('.est-host .edc').getBoundingClientRect().width)"))
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/x_narrow.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
