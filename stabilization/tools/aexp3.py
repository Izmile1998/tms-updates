"""Invoices export buttons, each with a freshly opened window (the earlier run's Esc closed the window between buttons)."""
import asyncio, json, os, re
from apop import boot, openm, closeall, shot
import apop, aexp
OUT=[]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); ctx=pg.context
        async def rt(route):
            u=route.request.url
            if 'html2canvas' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/html2canvas/dist/html2canvas.min.js',content_type='application/javascript')
            if 'jspdf' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/jspdf/dist/jspdf.umd.min.js',content_type='application/javascript')
            return await route.fallback()
        await pg.route('**/*{html2canvas,jspdf}*',rt)
        await ev(aexp.HOOK)
        for name in ['Export as PDF','Print']:
            await openm(pg,ev,'fleet','leaseinv',1500,800,40,160)
            await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(900)
            await ev("(()=>{window.__clip=[];window.__prints=0;return 1})()")
            got=[]
            try:
                async with pg.expect_download(timeout=8000) as dl:
                    await ev(f"""(()=>{{const b=[...mdiWindows.get('leaseinv').el.querySelectorAll('button')].find(b=>((b.title||'')+' '+b.innerText).includes('{name}'));b&&b.click();return !!b}})()""")
                d=await dl.value; fn='Invoices_Ryder_'+re.sub(r'[^A-Za-z0-9]+','_',name)+'__'+d.suggested_filename.replace(' ','_'); await d.save_as(f'{apop.PK}/07_Exports/Invoices/{fn}'); got.append(fn)
            except Exception as ex: pass
            await pg.wait_for_timeout(2500)
            fn='Invoices_Ryder_invoice_open_'+re.sub(r'[^A-Za-z0-9]+','_',name)+'_AfterClick.png'
            await shot(pg,'07_Exports/Invoices',fn,'FLEET','Invoices','Invoices',f'After clicking "{name}"')
            r={'module':'Invoices','button':name,'files':got,'print_called':await ev('window.__prints'),'dialogs':json.loads(await ev("JSON.stringify([...document.querySelectorAll('.dd-ov,.wod-ov,.mdi-child')].filter(o=>o.offsetWidth).map(o=>(o.dataset.mdiKey||o.className).slice(0,40)))"))}
            OUT.append(r); print(json.dumps(r),flush=True)
            await closeall(pg,ev)
        json.dump(OUT,open('C:/Users/USER/Desktop/PCS/audit/exports_log3.json','w'),indent=1)
        await b.close()
asyncio.run(main())
