import asyncio, tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=120, echo_delay=500)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br); B = await T.PC('B','wade','uid-wade').start(br)
        if __import__('os').environ.get('SEED'):
            await A.ev("(()=>{aaaRecPut('note:seed',{t:'note',text:'x'},'seed');return 1})()"); await A.pg.wait_for_timeout(4000)
            print('B has seed', await B.ev("(db.aaaRec||[]).map(r=>r.id)"))
        # both computers make decisions / expenses at the same moment
        await asyncio.gather(
          A.ev("(()=>{aaaRecPut('dup:inv:x:0|wo:400',{t:'dup',act:'dup',keep:'wo:400'},'test A');return 1})()"),
          B.ev("(()=>{aaaRecPut('cls:inv:y:0',{t:'cls',cat:'truck',party:'owner'},'test B');return 1})()"),
          A.ev("(()=>{(db.aaaExp||(db.aaaExp=[])).push({id:aaaUid(),truck:'590184',date:'2026-11-05',cat:'Parking',desc:'Parking',amount:40,party:'DILMUROD AKA',note:'',ref:'',by:activeUser,at:new Date().toISOString()});save();cloudFlushNow();return 1})()"),
          B.ev("(()=>{(db.aaaExp||(db.aaaExp=[])).push({id:aaaUid(),truck:'555742',date:'2026-11-06',cat:'Towing',desc:'Tow',amount:350,party:'SHORUSTAM',note:'',ref:'',by:activeUser,at:new Date().toISOString()});save();cloudFlushNow();return 1})()"))
        await A.pg.wait_for_timeout(6000); await B.pg.wait_for_timeout(500)
        evs=T.http('/ev?since=0')
        evs=evs['ev']
        for e in evs:
            n=e.get('new') or {}
            if n.get('key')=='db:aaaRec': print('EV',n.get('updated_by'),n.get('updated_at'),[x.get('id') for x in n.get('value') or []])
        print('SERVER',[ (r['key'],[x.get('id') for x in r['value']]) for r in T.http('/dump')['rows'] if r['key'] in ('db:aaaRec','db:aaaAudit')])
        print('LOGA',await A.ev("JSON.stringify((window.cloudSyncLogs||[]).slice(-5))"))
        ra=await A.ev("(db.aaaRec||[]).map(r=>r.id).sort()"); rb=await B.ev("(db.aaaRec||[]).map(r=>r.id).sort()")
        ea=await A.ev("(db.aaaExp||[]).map(x=>x.truck+':'+x.amount).sort()"); eb=await B.ev("(db.aaaExp||[]).map(x=>x.truck+':'+x.amount).sort()")
        T.ok('Review decisions made at the same time on two computers are both kept on both', ra==rb and 'cls:inv:y:0' in ra and 'dup:inv:x:0|wo:400' in ra, (ra,rb))
        T.ok('Hand-added expenses added at the same time are both kept on both', ea==eb==['555742:350','590184:40'], (ea,eb))
        aa=await A.ev("(db.aaaAudit||[]).map(x=>x.t).sort()"); ab=await B.ev("(db.aaaAudit||[]).map(x=>x.t).sort()")
        T.ok('History entries from both computers are kept', aa==ab and 'test A' in aa and 'test B' in aa, (aa,ab))
        # B open report recalculates when A's change arrives
        await B.ev("setRibbon('fleet');mdiOpen('aaarep')"); await B.pg.wait_for_timeout(1500)
        await B.ev("TMSV42.preset('lastmonth')"); await B.pg.wait_for_timeout(800)
        b0=await B.ev("aaaRepD.total")
        await A.ev("(()=>{db.aaaExp.push({id:aaaUid(),truck:'590184',date:'2026-11-07',cat:'Parking',desc:'Parking 2',amount:25,party:'DILMUROD AKA',by:activeUser,at:new Date().toISOString()});save();cloudFlushNow();return 1})()")
        await B.pg.wait_for_timeout(5000)
        b1=await B.ev("aaaRepD.total")
        T.ok("An open report on another computer updates by itself when a change arrives (+$25.00)", round(b1-b0,2)==25, (b0,b1))
        # settings change on A shows on B
        await A.ev("(()=>{const c=JSON.parse(JSON.stringify(aaaCfg()));c.trucks.push({truck:'207324',owner:'shorustam',from:'2026-12-01'});aaaSaveCfg(c);return 1})()")
        await B.pg.wait_for_timeout(4000)
        T.ok('A settings change (truck added from Dec 1) reaches the other computer', '207324' in await B.ev("aaaTrucks('2026-12-01','2026-12-31')") and '207324' not in await B.ev("aaaTrucks('2026-11-01','2026-11-30')"))
        # unrelated changes from another computer do not redraw the report; Refresh asks the server once per data row
        w0=await B.ev("window.__aaaStat.write")
        for i in range(5):
            await A.ev("(()=>{db.v943Unrelated=[{id:'u'+Date.now(),x:Math.random()}];save();cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(700)
        await B.pg.wait_for_timeout(2500)
        T.ok('Unrelated saves on another computer: the open report is not redrawn', await B.ev("window.__aaaStat.write")==w0, (w0,await B.ev("window.__aaaStat.write")))
        q0=T.http('/dump')['stats']['q']
        await B.ev("TMSV42.refresh(document.querySelector('.mdi-child[data-mdi-key=aaarep] [title=\"Refresh data\"]'))"); await B.pg.wait_for_timeout(3000)
        print('DB requests for one Refresh:', T.http('/dump')['stats']['q']-q0, '(rows on server:', T.http('/dump')['events'] and len(T.http('/dump')['rows']),')')
        print('errors', A.errs[:3], B.errs[:3])
        print('SUMMARY', sum(T.R.values()), '/', len(T.R))
        await br.close()
asyncio.run(main())
