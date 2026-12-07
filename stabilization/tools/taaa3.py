import asyncio, tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=120, echo_delay=500)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br); B = await T.PC('B','wade','uid-wade').start(br)
        add=lambda pc,t,amt,cat: pc.ev(f"(()=>{{(db.aaaExp||(db.aaaExp=[])).push({{id:aaaUid(),truck:'{t}',date:'2026-11-05',cat:'{cat}',desc:'',amount:{amt},party:'OWNER',note:'',by:activeUser,at:new Date().toISOString()}});save();cloudFlushNow();return 1}})()")
        await asyncio.gather(add(A,'590184',5119.69,'Truck monthly payment'), add(B,'555742',8589.97,'Truck monthly payment'))
        await A.pg.wait_for_timeout(5000); await B.pg.wait_for_timeout(500)
        a=await A.ev("(db.aaaExp||[]).map(x=>x.truck+':'+x.amount).sort()"); b=await B.ev("(db.aaaExp||[]).map(x=>x.truck+':'+x.amount).sort()")
        print('A sees',a,'| B sees',b, '| both kept on both:', a==b==sorted(['555742:8589.97','590184:5119.69']))
        # B changes the owner mapping; A sees it
        await B.ev("(()=>{const c=JSON.parse(JSON.stringify(aaaCfg()));c.trucks.push({truck:'207324',owner:'shorustam'});aaaSaveCfg(c);return 1})()")
        await A.pg.wait_for_timeout(4000)
        print('A sees new truck in mapping:', '207324' in await A.ev("aaaTrucks()"))
        await br.close()
asyncio.run(main())
