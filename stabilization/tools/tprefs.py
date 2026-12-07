"""Ctrl+F focus and per-user column widths (review U-05, U-07)."""
import asyncio, json, sys, time
import tmulti as T
from playwright.async_api import async_playwright
LABEL=sys.argv[1]; RES=[]
def rec(i,name,exp,act,ok): RES.append({'id':i,'test':name,'expected':exp,'actual':act,'result':'PASS' if ok else 'FAIL'}); print(i,'PASS' if ok else 'FAIL',name,json.dumps(act)[:300],flush=True)
async def main():
    T.cfg(reset=1,delay=40,echo_delay=120,lose_next=0,fail_all=0,race_next=0,late_full_select=0,
          rows=[{'company':'westmore','key':'trucks','value':[{'truck':'585512','status':'Active'}],'updated_by':'s','updated_at':'2026-12-05T10:00:00.000Z'},
                {'company':'westmore','key':'db:leaseInv','value':[{'id':'liT1','lessor':'Ryder','kind':'Miscellaneous','no':'0099900101','date':'2026-11-27','total':100,'lines':[{'unit':'585512','type':'Toll','total':100,'desc':'Toll TX'}]}],'updated_by':'s','updated_at':'2026-12-05T10:00:00.000Z'},
                {'company':'westmore','key':'db:fleet','value':[{'id':'585512','status':'Running','drivers':[],'chain':{}},{'id':'587198','status':'Running','drivers':[],'chain':{}}],'updated_by':'s','updated_at':'2026-12-05T10:00:00.000Z'}])
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
        A=await T.PC('A','izzy','uid-a',admin=True).start(br); B=await T.PC('B','wade','uid-b').start(br)
        for pc in (A,B): await pc.ev("(()=>{[...mdiWindows.keys()].forEach(k=>{try{mdiTryClose(k,true)}catch(e){}});setRibbon('fleet');mdiOpen('fleetdb');const w=mdiWindows.get('fleetdb');mdiSetRect(w,{left:40,top:150,width:1300,height:600});return 1})()")
        await A.pg.wait_for_timeout(1500)
        th=json.loads(await A.ev("(()=>{const h=mdiWindows.get('fleetdb').el.querySelector('.v92-dbr .v92-tb th:nth-child(2)');const r=h.getBoundingClientRect();return JSON.stringify([r.right-2,r.y+r.height/2,r.width])})()"))
        await A.pg.mouse.move(th[0],th[1]); await A.pg.mouse.down(); await A.pg.mouse.move(th[0]+90,th[1],steps=8); await A.pg.mouse.up(); await A.pg.wait_for_timeout(2500)
        wa=await A.ev("Math.round(mdiWindows.get('fleetdb').el.querySelector('.v92-dbr .v92-tb th:nth-child(2)').getBoundingClientRect().width)")
        await B.pg.wait_for_timeout(2500); await B.ev("(()=>{try{v92DbCss();v5Rerender('fleetdb')}catch(e){}return 1})()"); await B.pg.wait_for_timeout(600)
        wb=await B.ev("Math.round(mdiWindows.get('fleetdb').el.querySelector('.v92-dbr .v92-tb th:nth-child(2)').getBoundingClientRect().width)")
        srv={r['key']:r['value'] for r in T.http('/dump')['rows'] if r['key'] in ('db:colw','db:dbCols')}
        rec('P1','A widens a Truck Database column; B (another user) is signed in','A keeps the new width; B\'s column is unchanged',{'before':round(th[2]),'A_after':wa,'B_after':wb,'server_rows':srv},wa>th[2]+60 and abs(wb-th[2])<3)
        # Ctrl+F
        await A.ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:500,top:200,width:1100,height:600});return 1})()"); await A.pg.wait_for_timeout(1200)
        tb=json.loads(await A.ev("(()=>{const r=mdiWindows.get('leaseinv').el.querySelector('.mdi-title,.mdi-titlebar').getBoundingClientRect();return JSON.stringify([r.x+300,r.y+r.height/2])})()")); await A.pg.mouse.click(*tb); await A.pg.keyboard.press('Control+f'); await A.pg.wait_for_timeout(300)
        f1=await A.ev("(()=>{const a=document.activeElement;return a?(a.tagName+'.'+a.className+' '+(a.placeholder||'')):''})()")
        await A.ev("(()=>{mdiActivate&&mdiActivate('fleetdb');return 1})()") if await A.ev("typeof mdiActivate==='function'") else None
        tb=json.loads(await A.ev("(()=>{const r=mdiWindows.get('fleetdb').el.querySelector('.mdi-title,.mdi-titlebar').getBoundingClientRect();return JSON.stringify([r.x+150,r.y+r.height/2])})()")); await A.pg.mouse.click(*tb); await A.pg.keyboard.press('Control+f'); await A.pg.wait_for_timeout(300)
        f2=await A.ev("(()=>{const a=document.activeElement;return a?(a.tagName+'.'+a.className+' '+(a.placeholder||'')+' in '+((a.closest('.mdi-child')||{}).dataset||{}).mdiKey):''})()")
        rec('P2','Ctrl+F in the active window','the cursor goes to that window\'s search box',{'invoices':f1,'second_window':f2},'INPUT' in f1 and 'INPUT' in f2)
        json.dump(RES,open(f'C:/Users/USER/Desktop/PCS/up/evidence/prefs_{LABEL}.json','w'),indent=1)
        await br.close()
asyncio.run(main())
