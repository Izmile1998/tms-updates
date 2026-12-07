import asyncio, tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=200, echo_delay=1500)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br); B = await T.PC('B','wade','uid-wade').start(br)
        for pc in (A,B): await pc.ev("mdiOpen('leaseinv')")
        await B.ev("(()=>{(db.leaseInv||(db.leaseInv=[])).unshift({id:'liB1',lessor:'Ryder',no:'777',date:'2026-11-25',kind:'Miscellaneous',total:5,lines:[]});save();cloudFlushNow();return 1})()")
        await A.pg.wait_for_timeout(6000)
        a=await A.ev("(db.leaseInv||[]).map(x=>x.no)")
        await A.ev("(()=>{db.leaseInv.unshift({id:'liA1',lessor:'Ryder',no:'888',date:'2026-11-26',kind:'Miscellaneous',total:6,lines:[]});save();cloudFlushNow();return 1})()")
        await B.pg.wait_for_timeout(6000); await A.pg.wait_for_timeout(500)
        b=await B.ev("(db.leaseInv||[]).map(x=>x.no)"); a2=await A.ev("(db.leaseInv||[]).map(x=>x.no)")
        print('A sees B upload:', '777' in a, '| B sees A upload:', '888' in b, '| A keeps both:', sorted(a2))
        await br.close()
asyncio.run(main())
