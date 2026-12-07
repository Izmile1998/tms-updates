import asyncio, sys, tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=80, echo_delay=300)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br)
        B = await T.PC('B','izzy','uid-izzy',admin=True).start(br, ctx=A.ctx)   # a second tab on the same computer
        await A.ev("(()=>{aaaRecPut('cls:one',{t:'cls',cat:'',party:'owner'},'first');return 1})()"); await A.pg.wait_for_timeout(3000)
        await A.ev("(()=>{aaaRecPut('cls:two',{t:'cls',cat:'',party:'owner'},'second');return 1})()"); await A.pg.wait_for_timeout(1500)
        print('A after save:', await A.ev("(db.aaaRec||[]).filter(r=>!r.off).map(r=>r.id)"), 'server:', [ [x.get('id') for x in r['value'] if not x.get('off')] for r in T.http('/dump')['rows'] if r['key']=='db:aaaRec'])
        # the other tab saves something unrelated (like the regular truck mileage save)
        await B.ev("(()=>{db.truckLast=db.truckLast||{};db.truckLast['x']={odom:Math.random()};save();cloudFlushNow();return 1})()"); await B.pg.wait_for_timeout(3000)
        await A.ev("(()=>{db.truckLast=db.truckLast||{};db.truckLast['y']={odom:Math.random()};save();cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(3000)
        await A.ev("cloud.uiData=true;cloudRefreshUi()"); await A.pg.wait_for_timeout(800)
        a=await A.ev("(db.aaaRec||[]).filter(r=>!r.off).map(r=>r.id)"); s=[ [x.get('id') for x in r['value'] if not x.get('off')] for r in T.http('/dump')['rows'] if r['key']=='db:aaaRec']
        print('A later:', a, 'server:', s)
        T.ok('A decision survives another tab of the same computer saving', 'cls:two' in a and s and 'cls:two' in s[0], (a,s))
        # an outdated copy of the list is saved (what made a decision vanish before): nothing is taken away
        await A.ev("(()=>{db.aaaRec=db.aaaRec.filter(r=>r.id!=='cls:two');save();cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(3000)
        s=[ [x.get('id') for x in r['value'] if not x.get('off')] for r in T.http('/dump')['rows'] if r['key']=='db:aaaRec']
        a=await A.ev("(db.aaaRec||[]).filter(r=>!r.off).map(r=>r.id)")
        T.ok('An outdated copy saved later does not remove the decision (server keeps it, the computer gets it back)', 'cls:two' in s[0] and 'cls:two' in a, (s,a))
        # a real removal (Undo) still reaches the other side
        await A.ev("(()=>{aaaRecPut('cls:one',null,'undo');return 1})()"); await A.pg.wait_for_timeout(3000)
        b=await B.ev("(db.aaaRec||[]).filter(r=>!r.off).map(r=>r.id)"); s=[ [x.get('id') for x in r['value'] if not x.get('off')] for r in T.http('/dump')['rows'] if r['key']=='db:aaaRec']
        T.ok('Undo (a removal) still reaches the server and the other tab', 'cls:one' not in s[0] and 'cls:one' not in b, (s,b))
        await br.close()
asyncio.run(main())
