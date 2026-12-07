import asyncio,json,re
from apop import *
import apop
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        await ev("(()=>{setRibbon('fleet');return 1})()")
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(700)
        # selection states on invoices table
        class R:
            async def box(s): return json.loads(await ev("(()=>{const r=document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] table.li-tb tbody tr')[1];if(!r)return 'null';const b=r.getBoundingClientRect();return JSON.stringify([b.x+b.width/3,b.y+b.height/2])})()"))
            async def count(s): return 1 if await s.box() else 0
            async def hover(s): x,y=await s.box(); await pg.mouse.move(x,y)
            async def click(s): x,y=await s.box(); await pg.mouse.click(x,y)
            async def dblclick(s): x,y=await s.box(); await pg.mouse.dblclick(x,y)
        r=R()
        if await r.count():
            await r.hover(); await pg.wait_for_timeout(200)
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_Hover.png','FLEET','Invoices','Invoices','Row hover')
            await r.click(); await pg.wait_for_timeout(300)
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_Selected.png','FLEET','Invoices','Invoices','Row selected')
            await r.click(); await pg.wait_for_timeout(500)
            sel=await ev("document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] tr.li-sel').length")
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_ClickAgain.png','FLEET','Invoices','Invoices','Clicked selected row again',desc=f'selected rows after second click: {sel}')
            note('Interaction','Click a selected row again (deselect)','Tested',f'selected rows after second click: {sel}')
            await r.click(); await pg.wait_for_timeout(300); await pg.mouse.click(700,560); await pg.wait_for_timeout(300)
            sel2=await ev("document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] tr.li-sel').length")
            note('Interaction','Click empty space under the table to clear the selection','Tested',f'selected rows after: {sel2}')
            await r.dblclick(); await pg.wait_for_timeout(800)
            note('Interaction','Double-click an invoice line','Tested','active window after: '+str(await ev("typeof mdiActive!=='undefined'?mdiActive:''")))
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_DoubleClick.png','FLEET','Invoices','Invoices','After double-click on a line')
            await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(200)
            note('Interaction','Arrow keys in Invoices','Tested','selected rows: '+str(await ev("JSON.stringify([...document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] tr.li-sel')].map(r=>r.dataset.k))")))
        # focus state of search
        await safe('focus',pg.click('.mdi-child[data-mdi-key=leaseinv] input.li-q')); await pg.wait_for_timeout(200)
        await shot(pg,'06_Interaction_States','FLEET_Invoices_Search_Focused.png','FLEET','Invoices','Invoices','Search field focused')
        await pg.keyboard.type('585'); await pg.wait_for_timeout(600)
        await shot(pg,'06_Interaction_States','FLEET_Invoices_Search_Typed.png','FLEET','Invoices','Invoices','Search "585"')
        await closeall(pg,ev)
        # multiple windows + minimize/restore
        for k,x in [('leaseinv',40),('aaarep',260),('maintreports',480),('workorders',700)]:
            await openm(pg,ev,'fleet',k,1000,560,x,160+x//4)
        await shot(pg,'06_Interaction_States','MAIN_Multiple_Windows_Open.png','FLEET','(several)','4 windows','Several windows open at once')
        await pg.click(".mdi-child[data-mdi-key=aaarep] .mdi-title-actions button[data-action=min]"); await pg.wait_for_timeout(500)
        await shot(pg,'06_Interaction_States','MAIN_Window_Minimized.png','FLEET','AAA Lease Reports','Minimized','AAA Lease Reports minimized (where does it go?)')
        note('Window management','Minimize','Tested','minimized window element visible: '+str(await ev("(()=>{const w=mdiWindows.get('aaarep');return w?getComputedStyle(w.el).display+' '+w.el.className:'none'})()")))
        await closeall(pg,ev)
        # dark mode popups
        await ev("(()=>{v14ApplyTheme('dark');return 1})()"); await pg.wait_for_timeout(400)
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(700)
        await safe('r',r.click()); await pg.wait_for_timeout(200)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(400)
        await shot(pg,'05_Dark_Mode','FLEET_Invoices_Dark_SelectedRow_Dropdown.png','FLEET','Invoices','Invoices','Dark: selected row + invoice dropdown',theme='Dark')
        await pg.keyboard.press('Escape'); await closeall(pg,ev)
        await openm(pg,ev,'fleet','aaarep',1500,820,40,160)
        await ev("(()=>{TMSV42.set('view','detailed');TMSV42.set('tab','all');return 1})()"); await pg.wait_for_timeout(700)
        await shot(pg,'05_Dark_Mode','FLEET_AAALease_Dark_Detailed_AllOwners.png','FLEET','AAA Lease Reports','AAA Lease Reports','Dark: detailed, all owners',theme='Dark')
        k=await ev("(()=>{const e=[...aaaRepD.idx.values()].find(e=>e.src==='wo');return e?e.key:''})()")
        if k:
            await ev(f"(()=>{{TMSV42.cls('{k}');return 1}})()"); await pg.wait_for_timeout(700)
            await shot(pg,'05_Dark_Mode','FLEET_AAALease_Dark_Classification.png','FLEET','AAA Lease Reports','Classify expense dialog','Dark dialog',theme='Dark')
            await pg.keyboard.press('Escape')
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','workorders',1400,700,60,170)
        wid=await ev("(db.workorders[0]||{}).id||''")
        if wid:
            await ev(f"(()=>{{v9OpenWO('{wid}');return 1}})()"); await pg.wait_for_timeout(900)
            await shot(pg,'05_Dark_Mode','FLEET_WorkOrders_Dark_Record_Form.png','FLEET','Work Orders','Work order record','Dark: form',theme='Dark')
        await closeall(pg,ev)
        await safe('bell dark',pg.click('#v65Bell',timeout=2000)); await pg.wait_for_timeout(600)
        await shot(pg,'05_Dark_Mode','MAIN_Reminders_Dark.png','(top bar)','Reminders','Reminders panel','Dark',theme='Dark')
        await pg.keyboard.press('Escape'); await closeall(pg,ev)
        await safe('quit dark',ev("(()=>{TMSV11.requestQuit();return 1})()")); await pg.wait_for_timeout(500)
        await shot(pg,'05_Dark_Mode','MAIN_Quit_Confirmation_Dark.png','(top bar)','Quit','Confirmation dialog','Dark',theme='Dark')
        await safe('quitno',ev("(()=>{const b=document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmNo');b&&b.click();return 1})()"))
        note('Not testable here','Native date pickers, native <select> lists, native tooltips (title attributes), browser print preview','Not captured','These are drawn by the browser/OS outside the page and do not appear in page screenshots in headless Chrome.')
        json.dump({'notes':apop.NOTES,'errors':errs[-40:]},open('C:/Users/USER/Desktop/PCS/audit/popups_log2.json','w'),indent=1)
        await b.close()
        # ---------- resolutions and scaling ----------
        for (w,h,dsf,lab) in [(1280,720,1,'1280x720'),(1366,768,1,'1366x768'),(1920,1080,1,'1920x1080'),(2560,1440,1,'2560x1440'),(1536,864,1.25,'1920x1080_at_125pct'),(1280,720,1.5,'1920x1080_at_150pct')]:
            b,pg,ev,errs=await boot(p,w,h,dsf)
            await ev("(()=>{setRibbon('fleet');return 1})()"); await pg.wait_for_timeout(300)
            await shot(pg,'04_Window_Resizing/Resolutions',f'MAIN_Fleet_{lab}.png','FLEET','(ribbon)','Main window','Fleet ribbon',res=lab,desc=f'viewport {w}x{h} css px, device scale {dsf}')
            for k in ['leaseinv','aaarep','maintreports','workorders']:
                await ev(f"(()=>{{mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(1000)
                m=json.loads(await ev(f"""(()=>{{const w=mdiWindows.get('{k}');if(!w)return 'null';const r=w.el.getBoundingClientRect(),d=mdiDesktop().getBoundingClientRect();return JSON.stringify([Math.round(r.width),Math.round(r.height),Math.round(r.right-d.right),Math.round(r.bottom-d.bottom)])}})()"""))
                await shot(pg,'04_Window_Resizing/Resolutions',f'FLEET_{k}_{lab}.png','FLEET',k,k,'Default open size',res=lab,desc=f'window {m[0]}x{m[1]}; overflow past workspace right/bottom: {m[2]}/{m[3]} px')
                note('Resolution',f'{k} at {lab}','Captured',f'window {m[0]}x{m[1]}, past workspace right={m[2]} bottom={m[3]}')
                await ev(f"(()=>{{const w=mdiWindows.get('{k}');w&&w.el.querySelector('.mdi-title-actions button[data-action=close]').click();return 1}})()"); await pg.wait_for_timeout(300)
            await b.close()
        json.dump({'notes':apop.NOTES},open('C:/Users/USER/Desktop/PCS/audit/popups_log2.json','w'),indent=1)
asyncio.run(main())
