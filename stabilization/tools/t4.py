import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await seed(pg,ev)
        q=lambda c:ev(c)
        # 3: company + vehicle expanded
        await q("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');o('co').open=true;o('cus').open=false;o('veh').open=true;o('inv').open=false;document.querySelector('.est-host .ed').scrollTop=0;return 1})()")
        await pg.wait_for_timeout(250); await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/shot3.png')
        # 2: edit mode with parts and labor (default width)
        await q("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');o('co').open=false;o('veh').open=false;document.querySelector('.est-host .rep').scrollIntoView({block:'start'});return 1})()")
        await pg.wait_for_timeout(250); await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/shot2.png')
        # add-item menu open
        await pg.locator(H+' .addit').first.scroll_into_view_if_needed(); await pg.locator(H+' .addit').first.click(); await pg.wait_for_timeout(250)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/x_addmenu.png')
        await pg.locator(H+' .addw.open [data-t=Labor]').click(); await pg.wait_for_timeout(400)
        print('items in first repair',await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return e.sections[0].items.map(i=>i.t).join(',')})()"),'focused',await q("document.activeElement.className"))
        # remove that labor line again
        await pg.locator(H+' .rep').first.locator('.it').last.locator('[data-a=idel]').click(); await pg.wait_for_timeout(500)
        # move an item down, collapse a repair
        await pg.locator(H+' .rep').first.locator('.it').first.locator('[data-a=idn]').click(); await pg.wait_for_timeout(300)
        print('order',await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return e.sections[0].items.slice(0,2).map(i=>i.d).join(' / ')})()"))
        await pg.locator(H+' .rep').nth(1).locator('[data-a=scol]').click(); await pg.wait_for_timeout(350)
        print('collapsed',await q("document.querySelectorAll('.est-host .rep.col').length"))
        # optional charge
        await q("document.querySelector('.est-host details[data-p=tot]').scrollIntoView({block:'start'})")
        await pg.locator(H+' details[data-p=tot] .lk[data-a=pmenu]').click(); await pg.wait_for_timeout(200)
        await pg.locator(H+' details[data-p=tot] [data-a=opt][data-fk=shop]').click(); await pg.wait_for_timeout(300)
        await pg.keyboard.type('40'); await pg.wait_for_timeout(1400)
        print('shop',await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return [e.shop,EstimateCore.totals(e,S.settings).grand]})()"),await q("document.querySelector('.est-host .sbt').textContent"))
        await q("document.querySelector('.est-host details[data-p=tot]').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/x_totals.png')
        # 6: dark mode, edit
        await q("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(300)
        await q("document.querySelector('.est-host .rep').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/shot6.png')
        await q("document.body.classList.remove('v14-dark')")
        # collapse the panel
        await pg.locator(H+' .top [data-g=side]').click(); await pg.wait_for_timeout(400)
        print('hidden',await q("document.querySelector('.est-host').classList.contains('est-col')"),await q("document.querySelector('.est-host .pv').clientWidth"))
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/x_hidden.png')
        await pg.locator(H+' .sgrip').click(); await pg.wait_for_timeout(400)
        print('shown',await q("!document.querySelector('.est-host').classList.contains('est-col')"))
        # fit page
        await pg.locator(H+' [data-z=fp]').click(); await pg.wait_for_timeout(200)
        print('fit page pct',await q("document.querySelector('.est-host .zpct').textContent"))
        await pg.locator(H+' [data-z=in]').click(); await pg.wait_for_timeout(200)
        print('zoom in',await q("document.querySelector('.est-host .zpct').textContent"))
        await pg.locator(H+' [data-z=fw]').click(); await pg.wait_for_timeout(200)
        print('fit width',await q("document.querySelector('.est-host .zpct').textContent"))
        # back to preview, 1 + saved list
        await pg.locator(H+' [data-g=back]').click(); await pg.wait_for_timeout(500)
        await q("(()=>{EST.ui.zoom=0;return 1})()")
        await pg.locator(H+' .tpick').select_option(index=0); await pg.wait_for_timeout(400)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/shot1.png')
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(300)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/x_saved.png')
        await pg.locator(H+' .svq').type('4412'); await pg.wait_for_timeout(200)
        print('search 4412 rows',await q("document.querySelectorAll('.est-host .svr:not(.hd)').length"))
        await pg.keyboard.press('Escape')
        print('mode',await q("EST.ed.mode()"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
