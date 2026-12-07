import asyncio, json
import tmulti as T
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
        T.cfg(reset=1,delay=40,echo_delay=120,fail_all=0,rows=[{'company':'westmore','key':'db:workorders','value':[{'id':'W1','notes':'a','unit':'585512','po':''}],'updated_by':'seed','updated_at':'2026-12-05T10:00:00.000Z'}])
        A=await T.PC('A','izzy','uid-a',admin=True).start(br); await A.pg.wait_for_timeout(3000)
        await A.ev("(()=>{[...mdiWindows.values()].forEach(w=>{try{w.el.querySelector('.mdi-title-actions button[data-action=close]').click()}catch(e){}});return 1})()")
        await A.pg.click('#cloudStat'); await A.pg.wait_for_timeout(600)
        await A.pg.screenshot(path='C:/Users/USER/Desktop/PCS/up/evidence/sd_1_saved.png',clip={'x':0,'y':380,'width':760,'height':520})
        T.cfg(fail_all=1); await A.ev("(()=>{db.workorders[0].notes='x';save();cloudFlushNow();for(let i=0;i<5;i++)cloudFlush();return 1})()"); await A.pg.wait_for_timeout(1500)
        await A.ev("(()=>{cloud.fails['westmore/db:workorders']=4;(cloud.errBy||(cloud.errBy={}))['westmore/db:workorders']='server refused (test)';cloudStatusPaint();return 1})()"); await A.pg.wait_for_timeout(600)
        await A.pg.screenshot(path='C:/Users/USER/Desktop/PCS/up/evidence/sd_2_failed.png',clip={'x':0,'y':300,'width':760,'height':600})
        T.cfg(fail_all=0); await A.ev("(()=>{cloud.fails={};cloud.failN=0;cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(3000)
        await A.ev("(()=>{cloudConflictKeep('db:leaseInv',{id:'li00',fields:['total'],mine:{total:777.77},theirs:{total:555.55},need:true},'field');cloudConflictKeep('db:workorders',{id:'W1',fields:['po'],mine:{po:'PO-OLD'},theirs:{po:'PO-NEW'},ref:true,need:false},'field');cloudStatusPaint();return 1})()"); await A.pg.wait_for_timeout(800)
        await A.pg.screenshot(path='C:/Users/USER/Desktop/PCS/up/evidence/sd_3_review.png',clip={'x':0,'y':200,'width':760,'height':700})
        print(A.errs); await br.close()
asyncio.run(main())
