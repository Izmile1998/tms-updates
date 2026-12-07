"""Extra checks: Chains page error stack; Esc behaviour in Invoices; AAA classification Esc."""
import asyncio, json
from apop import boot, openm, closeall, shot, note
import apop
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        st=[]; pg.on('pageerror',lambda e:st.append(getattr(e,'stack',None) or str(e)))
        try: await ev("(()=>{setRibbon('fleet');mdiOpen('chains');return 1})()")
        except Exception as ex: st.append(str(ex)[:1500])
        await pg.wait_for_timeout(2500)
        await shot(pg,'10_Known_Bugs','BUG_Chains_PageError_OnOpen.png','FLEET','Chains','Chains','After opening Chains',bug='BUG-008')
        note('Bug','Chains page error stack','Captured',json.dumps(st[:3])[:1500])
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(800)
        x=json.loads(await ev("(()=>{const r=mdiWindows.get('leaseinv').el.querySelector('table.li-tb tbody tr:nth-child(3)').getBoundingClientRect();return JSON.stringify([r.x+100,r.y+r.height/2])})()"))
        await pg.mouse.click(*x); await pg.wait_for_timeout(300)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(600)
        a=await ev("mdiWindows.has('leaseinv')")
        await shot(pg,'10_Known_Bugs','BUG_Invoices_Esc_Closes_Window.png','FLEET','Invoices','Invoices','After pressing Esc with a row selected and no popup open',bug='BUG-004')
        note('Interaction','Esc with a row selected in Invoices (no popup open)','Tested','Invoices window still open after Esc: '+str(a))
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','workorders',1300,700,60,170)
        await pg.mouse.click(700,500); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(600)
        note('Interaction','Esc in Work Orders list','Tested','Work Orders still open after Esc: '+str(await ev("mdiWindows.has('workorders')")))
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','aaarep',1500,820,40,160)
        await ev("(()=>{TMSV42.set('view','detailed');TMSV42.set('tab','all');return 1})()"); await pg.wait_for_timeout(700)
        k=await ev("(()=>{const e=[...aaaRepD.idx.values()].find(e=>e.src==='wo');return e?e.key:''})()")
        if k:
            await ev(f"(()=>{{TMSV42.cls('{k}');return 1}})()"); await pg.wait_for_timeout(800)
            before=await ev("document.querySelectorAll('.mdi-child').length")
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(600)
            after=await ev("document.querySelectorAll('.mdi-child').length")
            note('Interaction','Esc on AAA classification window','Tested',f'windows before Esc {before}, after {after}; aaarep open: '+str(await ev("mdiWindows.has('aaarep')")))
        json.dump({'notes':apop.NOTES,'errors':errs[-20:]},open('C:/Users/USER/Desktop/PCS/audit/extra_log.json','w'),indent=1)
        await b.close()
asyncio.run(main())
