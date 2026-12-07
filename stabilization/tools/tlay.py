import asyncio, json
from base import *
O='C:/Users/USER/Desktop/PCS/work/shots937/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1400,900); await clean(pg)
        d=await ev("v31Range('lastmonth')")
        await ev("""(()=>{db.leaseInv=[{id:'liX1',lessor:'Ryder',no:'YZ0267',date:'2026-11-30',kind:'Contract',total:1000,lines:['207324','207327','207406','207410','555742','585512'].map((u,i)=>({unit:u,type:'Contract',desc:'x',from:'2026-11-22',to:'2026-11-28',miles:1803,fixed:866.94,mileage:129.46,other:0,tax:0,total:996.40}))}];save();return 1})()""")
        await ev("setRibbon('fleet')"); await ev("mdiOpen('invreports')"); await pg.wait_for_timeout(800)
        W='.mdi-child[data-mdi-key=invreports]'
        async def geo(sel):
            return await ev(f"""(()=>{{const b=document.querySelector('{W} {sel}');const r=b.getBoundingClientRect();const kids=[...b.children].filter(x=>x.getClientRects().length).map(x=>x.getBoundingClientRect());
              return {{h:Math.round(r.height),rows:(Math.max(...kids.map(k=>k.top))<Math.min(...kids.map(k=>k.bottom)))?1:2,over:b.scrollWidth>b.clientWidth+1}}}})()""")
        for wd in (1376,1100,900):
            await ev(f"(()=>{{mdiSetRect(mdiWindows.get('invreports'),{{left:0,top:0,width:{wd},height:560}});return 1}})()"); await pg.wait_for_timeout(250)
            await ev("LI.irSet('show','lines')"); await pg.wait_for_timeout(200)
            g0=await geo('.irp-bar')
            await pg.locator(W+' .irp-t tbody tr').nth(1).click(); await pg.wait_for_timeout(300)
            g1=await geo('.irp-bar'); sel=await ev(f"document.querySelector('{W} #irpSel')?.innerText||''")
            ok(f'Invoice Reports {wd}px: selecting a row keeps the toolbar on one line', g1['rows']==1 and g1['h']==g0['h'] and 'selected' in sel, (g0,g1,sel))
            if wd==1376: await pg.locator(W).screenshot(path=O+'19 Invoice Reports - row selected, one line.png')
            await pg.locator(W+' .irp-t tbody tr').nth(1).click(); await pg.wait_for_timeout(150)
        await ev(f"(()=>{{mdiSetRect(mdiWindows.get('invreports'),{{left:0,top:0,width:1376,height:560}});return 1}})()")
        await pg.locator(W+' [title="Period and filters"]').click(); await pg.wait_for_timeout(300)
        await pg.locator(W+' .v33-chip:has-text("Last month")').click(); await pg.wait_for_timeout(300)
        g=await geo('.irp-pbar')
        ok('Invoice Reports: period bar (periods, AAA Lease, From, To) on one line', g['rows']==1 and not g['over'], g)
        await pg.locator(W).screenshot(path=O+'20 Invoice Reports - period bar one line.png')
        # Maintenance Reports at the width in your screenshot
        await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(600)
        await ev("(()=>{mdiSetRect(mdiWindows.get('maintreports'),{left:0,top:0,width:852,height:560});return 1})()")
        await ev("TMSV33M.view('maintreports','expense')"); await ev("(()=>{if(!v31State('maintreports').xbar)TMSV33H.bar('x');return 1})()"); await ev("TMSV33E.chip('lastmonth')"); await pg.wait_for_timeout(400)
        W='.mdi-child[data-mdi-key=maintreports]'
        bars=await ev(f"[...document.querySelectorAll('{W} .v33e-bar')].filter(b=>b.querySelector(':scope>.v33-chips')).length")
        g=await ev(f"""(()=>{{const b=[...document.querySelectorAll('{W} .v33e-bar')].find(b=>b.querySelector(':scope>.v33-chips'));const kids=[...b.querySelectorAll('.v33-chip,input[type=date]')].filter(x=>x.getClientRects().length).map(x=>x.getBoundingClientRect());return {{rows:(Math.max(...kids.map(k=>k.top))<Math.min(...kids.map(k=>k.bottom)))?1:2,h:Math.round(b.getBoundingClientRect().height),over:b.scrollWidth>b.clientWidth+1,sw:b.scrollWidth,cw:b.clientWidth}}}})()""")
        ok('Maintenance Reports 852px: periods, AAA Lease, From and To on one line', bars==1 and g['rows']==1, g)
        ok('…and it all fits without scrolling at that width', not g['over'], g)
        await pg.locator(W).screenshot(path=O+'21 Maintenance Reports - one line.png')
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path=O+'22 Maintenance Reports - one line dark.png')
        for k in ('mileage','maint'):
            try:
                await ev(f"TMSV33M.view('maintreports','{k}')"); await pg.wait_for_timeout(300)
            except Exception as e: pass
        await pg.locator(W).screenshot(path='/tmp/mr_other.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:4])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
asyncio.run(main())
