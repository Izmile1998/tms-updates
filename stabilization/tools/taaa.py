import asyncio, json
from base import *
O='C:/Users/USER/Desktop/PCS/work/shots937/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
AAA=['555742','585512','585615','587198','588187','590184','643291']; OTHER=['159','702','431']
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        d=await ev("v31Range('lastmonth')")
        await ev(f"""(()=>{{const U={json.dumps(AAA+OTHER)},dt='{d[0]}'.slice(0,8)+'15';db.workorders=db.workorders||[];
          U.forEach((u,i)=>db.workorders.push({{id:String(900+i),unit:u,unitType:'Truck',status:'Completed',opened:dt,completedDate:dt,vendor:'Shop '+i,problem:'Brakes',lines:[{{d:'part',qty:1,rate:100+i}}],responsibleParty:'Company'}}));
          db.workorders.push({{id:'950',unit:'T5512',unitType:'Trailer',status:'Completed',opened:dt,completedDate:dt,vendor:'Shop',problem:'Lights',lines:[{{d:'x',amount:50,total:50}}]}});
          db.leaseInv=db.leaseInv||[];db.leaseInv.push({{id:'liX1',lessor:'Ryder',no:'R1001',date:dt,kind:'Miscellaneous',total:1000,lines:U.map((u,i)=>({{unit:u,type:'Miscellaneous',desc:'charge',from:dt,other:10*(i+1),tax:0,total:10*(i+1)}}))}});
          db.leaseInv.push({{id:'liX2',lessor:'Ryder',no:'R0900',date:'2025-01-10',kind:'Miscellaneous',total:5,lines:[{{unit:'555742',type:'Miscellaneous',desc:'old',from:'2025-01-10',other:5,tax:0,total:5}}]}});
          save();return 1}})()""")
        # ---- Maintenance Reports
        await ev("setRibbon('fleet')"); await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(800)
        await ev("TMSV33M.view('maintreports','expense')"); await pg.wait_for_timeout(300)
        clk=await ev("[...document.querySelectorAll('.mdi-child[data-mdi-key=maintreports] .v33tl .v33e-ic')].map(b=>b.title)")
        ok('Maintenance Reports: Period and filters (clock) button is there', 'Period and filters' in clk, clk)
        await ev("(()=>{if(!v31State('maintreports').xbar)TMSV33H.bar('x');return 1})()"); await pg.wait_for_timeout(300)
        await ev("TMSV33E.chip('lastmonth')"); await pg.wait_for_timeout(300)
        W='.mdi-child[data-mdi-key=maintreports]'
        n0=await ev(f"document.querySelectorAll('{W} #v33eTbl tbody tr').length")
        has=await ev(f"[...document.querySelectorAll('{W} .v33-chip')].map(b=>b.textContent)")
        ok('Maintenance Reports: AAA Lease button next to the periods', 'AAA Lease' in has and has.index('AAA Lease')==has.index('Last month')+1, has)
        await pg.locator(W+' .v33-chip:has-text("AAA Lease")').click(); await pg.wait_for_timeout(400)
        trucks=await ev("[...document.querySelectorAll('.mdi-child[data-mdi-key=maintreports] .aaa-t tbody td.b:first-child')].map(t=>t.textContent)")
        ok('…pressed: only the 7 AAA Lease trucks, all of them', sorted(trucks)==sorted(AAA), (n0,trucks))
        ok('…the AAA Lease report layout is shown', await ev("!!document.querySelector('.mdi-child[data-mdi-key=maintreports] .aaa-wrap')"))
        tot=await ev("document.querySelector('.mdi-child[data-mdi-key=maintreports] .aaa-grand b').textContent"); ok('…total is the AAA trucks only', tot=='$721.00', tot)
        await pg.locator(W).screenshot(path=O+'14 Maintenance Reports - AAA Lease.png')
        await ev("TMSV33E.eq('Trailer')"); await pg.wait_for_timeout(300)
        ok('…Trailers: no AAA Lease button, trailers still listed', 'AAA Lease' not in await ev(f"[...document.querySelectorAll('{W} .v33-chip')].map(b=>b.textContent).join()") and await ev(f"document.querySelectorAll('{W} #v33eTbl tbody tr').length")==1)
        await ev("TMSV33E.eq('Truck')"); await pg.locator(W+' .v33-chip:has-text("AAA Lease")').click(); await pg.wait_for_timeout(300)
        ok('…pressed again: all trucks back', await ev(f"document.querySelectorAll('{W} #v33eTbl tbody tr').length")==n0, n0)
        # ---- Invoice Reports
        await ev("mdiOpen('invreports')"); await pg.wait_for_timeout(900)
        W2='.mdi-child[data-mdi-key=invreports]'
        rows=lambda: ev(f"document.querySelectorAll('{W2} .irp-t tbody tr').length")
        a0=await rows()
        ok('Invoice Reports: has the Period and filters (clock) button', await ev(f"!!document.querySelector('{W2} [title=\"Period and filters\"]')"))
        await pg.locator(W2+' [title="Period and filters"]').click(); await pg.wait_for_timeout(300)
        ok('…pressing it opens the period bar (periods, AAA Lease, From, To)', await ev(f"(()=>{{const b=document.querySelector('{W2} .irp-pbar');return !!b&&b.innerText.includes('Last month')&&b.innerText.includes('AAA Lease')&&b.querySelectorAll('.irp-d').length===2}})()"))
        await pg.locator(W2+' .v33-chip:has-text("Last month")').click(); await pg.wait_for_timeout(300)
        fr=await ev(f"[...document.querySelectorAll('{W2} .irp-d')].map(i=>i.value)")
        ok('Invoice Reports: Last month fills From/To', fr[0]==d[0][5:7]+'/'+d[0][8:10]+'/'+d[0][:4] and fr[1]==d[1][5:7]+'/'+d[1][8:10]+'/'+d[1][:4], (fr,d))
        a1=await rows(); ok('…and leaves out the older invoice', a1==10 and a0==10, (a0,a1))
        await pg.locator(W2+' .v33-chip:has-text("AAA Lease")').click(); await pg.wait_for_timeout(300)
        units=await ev(f"[...document.querySelectorAll('{W2} .irp-t tbody tr')].map(r=>r.children[0].textContent.trim())")
        ok('…AAA Lease: only the 7 AAA trucks', sorted(units)==sorted(AAA), units)
        await pg.locator(W2).screenshot(path=O+'15 Invoice Reports - AAA Lease last month.png')
        await pg.locator(W2+' .v33-chip:has-text("Last month")').click(); await pg.wait_for_timeout(300)
        ok('…Last month pressed again: all dates (AAA still on)', await ev(f"[...document.querySelectorAll('{W2} .irp-d')].map(i=>i.value).join('')")=='' and await rows()==7)
        await ev(f"(()=>{{const i=document.querySelector('{W2} .irp-d');i.value='01/01/2025';i.dispatchEvent(new Event('change'));return 1}})()"); await pg.wait_for_timeout(300)
        ok('…typing a date by hand turns the period button off', 'on' not in await ev(f"[...document.querySelectorAll('{W2} .v33-chip')].filter(b=>/week|month/i.test(b.textContent)).map(b=>b.className).join(' ')"))
        await ev("document.body.classList.add('v14-dark')"); await pg.locator(W2+' .v33-chip:has-text("This month")').click(); await pg.wait_for_timeout(300)
        await pg.locator(W2).screenshot(path=O+'16 Invoice Reports - dark.png')
        await pg.locator(W2+' [title="Period and filters"]').click(); await pg.wait_for_timeout(300)
        pon=await ev(f"document.querySelector('{W2} .irp-pon')?.textContent||''")
        ok('…bar closed: a label shows the filters still in use', pon=='This month · AAA Lease' and not await ev(f"!!document.querySelector('{W2} .irp-pbar')"), pon)
        await pg.locator(W2).screenshot(path=O+'17 Invoice Reports - bar closed, filters shown.png')
        await ev("document.body.classList.remove('v14-dark')"); await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(500)
        await pg.locator('.mdi-child[data-mdi-key=maintreports]').screenshot(path=O+'18 Maintenance Reports - light.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
asyncio.run(main())
