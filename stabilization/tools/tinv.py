import asyncio, json, tmulti as T, sys
from playwright.async_api import async_playwright
MK="""(no,n)=>({lessor:'Ryder',no:String(no),date:'2026-11-2'+n,kind:'Miscellaneous',total:100*n,lines:[{unit:'1'+n,type:'Miscellaneous',desc:'x',from:'2026-11-20',other:100*n,tax:0,total:100*n}]})"""
async def main(url, delay, echo):
    T.URL=url; T.cfg(reset=1, delay=delay, echo_delay=echo)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br)
        await A.ev("mdiOpen('leaseinv')"); await A.pg.wait_for_timeout(1500)
        for i in (1,2):
            await A.ev(f"(()=>{{const inv=({MK})('9000{i}',{i});inv.id='li'+Date.now().toString(36)+'{i}';inv.uploaded=new Date().toISOString();(db.leaseInv||(db.leaseInv=[])).unshift(inv);save();cloudFlushNow();try{{LI.cur=inv.id}}catch(e){{}};try{{paint&&paint()}}catch(e){{}}try{{v5Rerender('leaseinv')}}catch(e){{}};return 1}})()")
            await A.pg.wait_for_timeout(4000)
        await A.pg.wait_for_timeout(4000)
        print('before', await A.ev("(db.leaseInv||(db.leaseInv=[])).length"))
        await A.ev(f"(()=>{{const inv=({MK})('90003',3);inv.id='li'+Date.now().toString(36)+'3';inv.uploaded=new Date().toISOString();(db.leaseInv||(db.leaseInv=[])).unshift(inv);save();cloudFlushNow();try{{LI.cur=inv.id}}catch(e){{}};try{{v5Rerender('leaseinv')}}catch(e){{}};return 1}})()")
        seen=[]
        for t in range(80):
            n=await A.ev("(()=>[(db.leaseInv||[]).length,!!document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-empty')])()")
            seen.append((round(t*0.25,2),n[0],n[1]))
            await A.pg.wait_for_timeout(250)
        bad=[s for s in seen if s[1]<3 or s[2]]
        print(url.split('/')[-1],'delay',delay,'echo',echo,'-> moments with invoices missing:',len(bad), bad[:3], bad[-2:] if bad else '')
        await br.close()
asyncio.run(main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])))
