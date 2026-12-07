"""Follow-up on export buttons that produced no file/clipboard in aexp.py: screenshot what each one shows and catch new windows."""
import asyncio, json, os, re
from apop import boot, openm, closeall, shot, note
import apop, aexp
OUT=[]
async def probe(pg,ev,ctx,key,label,pat,sub='',prep=None):
    pages=[]; ctx.on('page',lambda q:pages.append(q))
    btns=json.loads(await ev(f"""(()=>{{const w=mdiWindows.get('{key}');const p=w.pane||w.area||w.el;return JSON.stringify([...p.querySelectorAll('button,[role=button]')].filter(b=>b.offsetParent&&new RegExp({json.dumps(pat)},'i').test((b.title||'')+' '+(b.innerText||''))).map((b,i)=>{{b.dataset.auditP='p'+i;return (b.title||b.innerText||'').trim().slice(0,50)}}))}})()"""))
    for i,t in enumerate(btns):
        n0=len(pages); await ev("(()=>{window.__clip=[];window.__prints=0;return 1})()")
        await ev(f"(()=>{{const b=document.querySelector('[data-audit-p=p{i}]');b&&b.click();return 1}})()"); await pg.wait_for_timeout(3500)
        fn=re.sub(r'[^A-Za-z0-9]+','_',f'{label}_{sub}_{t}_AfterClick').strip('_')[:90]+'.png'
        await shot(pg,'07_Exports/'+label,fn,'FLEET',label.replace('_',' '),label.replace('_',' '),f'After clicking "{t}"')
        newp=pages[n0:]; extra=''
        for q in newp:
            try:
                await q.wait_for_load_state(timeout=5000); await q.set_viewport_size({'width':1400,'height':900})
                f2=fn.replace('_AfterClick','_NewWindow'); await q.screenshot(path=f'{apop.PK}/07_Exports/{label}/{f2}',full_page=False)
                apop.idx(file=f2,folder='07_Exports/'+label,tab='FLEET',module=label,window='New browser window',state=f'Opened by "{t}"',theme='Light',dims='',resolution='1400x900',bug='',desc=q.url[:80])
                extra+=f' new window {q.url[:60]} screenshot {f2};'; await q.close()
            except Exception as ex: extra+=' new window error '+str(ex)[:80]
        clip=json.loads(await ev("JSON.stringify(window.__clip.map(c=>c.type))")); pr=await ev("window.__prints")
        r={'module':label,'view':sub,'button':t,'screenshot':fn,'new_windows':len(newp),'clipboard_types':clip,'print_called':pr,'detail':extra}
        OUT.append(r); print(json.dumps(r),flush=True)
        for q in list(pg.context.pages):
            if q is not pg: await q.close()
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); ctx=pg.context
        await ctx.grant_permissions(['clipboard-read','clipboard-write'])
        async def rt(route):
            u=route.request.url
            if 'html2canvas' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/html2canvas/dist/html2canvas.min.js',content_type='application/javascript')
            if 'jspdf' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/jspdf/dist/jspdf.umd.min.js',content_type='application/javascript')
            return await route.fallback()
        await pg.route('**/*{html2canvas,jspdf}*',rt)
        await ev(aexp.HOOK)
        await openm(pg,ev,'fleet','aaarep',1500,820,40,160)
        await ev("(()=>{const p=aaaP();p.preset='lastmonth';aaaPSave();return 1})()"); await pg.wait_for_timeout(600)
        await probe(pg,ev,ctx,'aaarep','AAA_Lease_Reports','picture|print','summary_all')
        tabs=json.loads(await ev("JSON.stringify([...mdiWindows.get('aaarep').el.querySelectorAll('button,[role=tab]')].filter(b=>b.offsetParent).map(b=>(b.innerText||'').trim()).filter(Boolean).slice(0,40))"))
        OUT.append({'module':'AAA_Lease_Reports','visible_buttons':tabs}); print(tabs)
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','leaseinv',1500,800,40,160)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(800)
        await probe(pg,ev,ctx,'leaseinv','Invoices','pdf|print','Ryder_invoice_open')
        await closeall(pg,ev)
        for key,lab in [('maintreports','Maintenance_Reports'),('fuelreports','Fuel_Reports'),('safetyreports','Safety_Reports')]:
            await openm(pg,ev,'fleet',key,1500,800,40,160)
            if await ev(f"mdiWindows.has('{key}')"): await probe(pg,ev,ctx,key,lab,'print','default')
            await closeall(pg,ev)
        json.dump(OUT,open('C:/Users/USER/Desktop/PCS/audit/exports_log2.json','w'),indent=1)
        await b.close()
asyncio.run(main())
