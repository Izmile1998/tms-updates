import asyncio
from base import *
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
CUR="(()=>{const S=EST.ed.getState();return S.estimates.find(x=>x.id===S.current)})()"
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); await seed(pg,ev)
        await ev("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','veh','inv','com','rep','tot','note'].forEach(k=>o(k).open=false);o('cus').open=true;return 1})()")
        c0=await ev("("+CUR+").customer")
        f=pg.locator(H+' [data-k=customer]')
        await f.click(); await pg.keyboard.press('Control+End'); await pg.keyboard.type(' ABC',delay=40); await pg.wait_for_timeout(900)
        await pg.keyboard.type(' XYZ',delay=40); await pg.wait_for_timeout(900)
        ok('Typing changes the customer', (await ev("("+CUR+").customer")).endswith(' ABC XYZ'))
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(300)
        v1=await ev("("+CUR+").customer"); fv=await f.input_value()
        ok('Ctrl+Z undoes the last typing burst only (field and page agree)', v1.endswith(' ABC') and fv==v1 and 'XYZ' not in await ev("document.querySelector('.est-host .pv').innerText"), v1[-12:])
        ok('Cursor stays in the field', await ev("document.activeElement&&document.activeElement.dataset.k")=='customer')
        t=await ev("(()=>{const t=document.querySelector('.est-host .utoast');const r=t.getBoundingClientRect(),w=document.querySelector('.mdi-child[data-mdi-key=estimates]').getBoundingClientRect();return {on:t.classList.contains('on'),txt:t.textContent,inside:r.top>w.top&&r.bottom<w.bottom&&r.left>w.left&&r.right<w.right}})()")
        ok('A short "Undone" note appears inside the window', t['on'] and 'Undone' in t['txt'] and t['inside'], t)
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(300)
        ok('Second Ctrl+Z goes back to the original', await ev("("+CUR+").customer")==c0)
        await pg.keyboard.press('Control+y'); await pg.wait_for_timeout(300)
        ok('Ctrl+Y redoes', (await ev("("+CUR+").customer")).endswith(' ABC'))
        await pg.keyboard.press('Control+Shift+z'); await pg.wait_for_timeout(300)
        ok('Ctrl+Shift+Z also redoes', (await ev("("+CUR+").customer")).endswith(' ABC XYZ'))
        # drag the title on the page by mistake, then undo
        await ev("document.activeElement.blur()")
        await pg.wait_for_timeout(800)
        await ev("document.querySelector('.est-host .pv').scrollTop=0"); key0=await ev("[...document.querySelectorAll('.est-host .ex-mv')].filter(x=>x.getClientRects().length).map(x=>x.dataset.mv)"); print('MV',key0); el=pg.locator(H+' .ex-mv[data-mv=rt]').first; key=await el.get_attribute('data-mv')
        lay0=await ev("JSON.stringify((()=>{const S=EST.ed.getState(),e="+CUR+",t=S.templates.find(t=>t.id===e.templateId);return t.layout||{}})())")
        bb=await el.bounding_box()
        await pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.mouse.down(); await pg.mouse.move(bb['x']+bb['width']/2-140,bb['y']+bb['height']/2+90,steps=8); await pg.mouse.up(); await pg.wait_for_timeout(300)
        lay1=await ev("JSON.stringify((()=>{const S=EST.ed.getState(),e="+CUR+",t=S.templates.find(t=>t.id===e.templateId);return t.layout||{}})())")
        bb2=await el.bounding_box()
        ok('Drag moves a part of the page', lay1!=lay0 and abs(bb2['x']-bb['x'])>50, (key,lay1,bb,bb2))
        await pg.mouse.click(5,300)  # click elsewhere in the window (not a field)
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(400)
        lay2=await ev("JSON.stringify((()=>{const S=EST.ed.getState(),e="+CUR+",t=S.templates.find(t=>t.id===e.templateId);return t.layout||{}})())")
        bb3=await el.bounding_box()
        ok('Ctrl+Z puts the dragged part back exactly', lay2==lay0 and abs(bb3['x']-bb['x'])<1 and abs(bb3['y']-bb['y'])<1, (lay0,lay2))
        ok('…and the customer typing is still there (only one step undone)', (await ev("("+CUR+").customer")).endswith(' ABC XYZ'))
        # bigger text via the little bar, then undo
        await el.click(); await pg.wait_for_timeout(200); await pg.locator(H+' .mvbar:not(.sigbar) [data-m=up]').click(); await pg.locator(H+' .mvbar:not(.sigbar) [data-m=up]').click(); await pg.wait_for_timeout(800)
        s1=await ev("(()=>{const S=EST.ed.getState(),e="+CUR+",t=S.templates.find(t=>t.id===e.templateId);return (t.layout['"+key+"']||{}).s})()")
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(300)
        s2=await ev("(()=>{const S=EST.ed.getState(),e="+CUR+",t=S.templates.find(t=>t.id===e.templateId);return (t.layout['"+key+"']||{}).s})()")
        ok('Two quick A+ clicks are one step; Ctrl+Z undoes both', s1==1.2 and s2 in (None,1), (s1,s2))
        # delete an item, undo brings it back
        n0=await ev("("+CUR+").sections[0].items.length")
        await ev("document.querySelector('.est-host details[data-p=rep]').open=true")
        await pg.wait_for_timeout(200)
        # use the real remove button
        await ev("(()=>{const S=EST.ed.getState(),e="+CUR+";return 1})()")
        it=pg.locator(H+' .rep').first.locator('.it').first
        n1=await ev("("+CUR+").sections[0].items.length")
        await it.locator('[data-a=imenu]').first.click(); await pg.wait_for_timeout(200)
        await pg.locator(H+' [data-a=idel]').first.click(); await pg.wait_for_timeout(300)
        if await ev("!!document.querySelector('.est-host .modal.on')"): await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(300)
        n2=await ev("("+CUR+").sections[0].items.length")
        await pg.mouse.click(5,300); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(400)
        n3=await ev("("+CUR+").sections[0].items.length")
        ok('Deleting an item by mistake: Ctrl+Z brings it back', n2==n1-1 and n3==n1, (n1,n2,n3))
        # the undo is saved
        await pg.wait_for_timeout(2500)
        sv=await ev("(()=>{const S=JSON.parse(JSON.stringify(EST.ed.getState()));const st=db.estList||[];return 1})()")
        st=await ev("document.querySelector('.est-host .sbar, .est-host .sst')?.innerText||document.querySelector('.est-host').innerText.match(/Saved[^\\n]*/)?.[0]")
        ok('The result of an undo is saved like any change', st and 'Saved' in st, st)
        # signature name keeps the normal text undo
        await ev("(()=>{const d=document.querySelector('.est-host details[data-p=note]');d.open=true;return 1})()")
        if not await ev("document.querySelector('.est-host [data-k=\"settings.sig\"]').checked"): await pg.locator(H+' [data-k="settings.sig"]').evaluate("e=>e.click()")
        await pg.wait_for_timeout(300)
        before=await ev("("+CUR+").customer")
        nm=pg.locator(H+' #sg-name')
        if await nm.count():
            await nm.click(); await pg.keyboard.type('Sam Doe'); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(200)
            ok('In the signature name box Ctrl+Z is normal text undo (estimate untouched)', await ev("("+CUR+").customer")==before and await nm.input_value()!='Sam Doe', await nm.input_value())
        # history is per estimate
        await ev("(()=>{const S=EST.ed.getState(),o=S.estimates.find(x=>x.id!==S.current);S.current=o.id;EST.ui.mode='edit';estMount(true);return 1})()"); await pg.wait_for_timeout(800)
        c=await ev("("+CUR+").customer")
        await pg.mouse.click(5,300); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(300)
        ok('Another estimate has its own history (nothing to undo there yet)', await ev("("+CUR+").customer")==c and 'Nothing to undo' in await ev("document.querySelector('.est-host .utoast')?.textContent||''"))
        # view-only: no undo
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/work/shots937/8 Undo note dark.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:6])
        print('SUMMARY',sum(R.values()),'/',len(R))
        await b.close()
if __name__=="__main__": asyncio.run(main())
