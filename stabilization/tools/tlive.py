"""Sync details follows the status live and opens above it (1.0.963)."""
import asyncio, json, sys, time
import tmulti as T
from playwright.async_api import async_playwright
OUT='C:/Users/USER/Desktop/PCS/up/evidence/tlive_963.json'; RES=[]
def rec(i,name,exp,act,ok):
    RES.append({'id':i,'test':name,'expected':exp,'actual':act,'result':'PASS' if ok else 'FAIL'});print(i,'PASS' if ok else 'FAIL',name,'|',json.dumps(act)[:300],flush=True);json.dump(RES,open(OUT,'w'),indent=1)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
        T.cfg(reset=1,delay=40,echo_delay=120,fail_all=0,rows=[{'company':'westmore','key':'db:workorders','value':[{'id':'W1','notes':'a','unit':'585512'}],'updated_by':'seed','updated_at':'2026-12-05T10:00:00.000Z'}])
        A=await T.PC('A','izzy','uid-a',admin=True).start(br); await A.pg.wait_for_timeout(1500)
        await A.pg.click('#cloudStat'); await A.pg.wait_for_timeout(500)
        geo=await A.ev("(()=>{const s=document.getElementById('cloudStat').getBoundingClientRect(),b=document.querySelector('#v955Sync .v955-box').getBoundingClientRect();return {status_left:Math.round(s.left),status_top:Math.round(s.top),box_left:Math.round(b.left),box_bottom:Math.round(b.bottom)}})()")
        rec('V1','Click the status: Sync details opens right above it','box left edge at the status, box bottom just above the status',geo,abs(geo['box_left']-geo['status_left'])<=8 and 0<=geo['status_top']-geo['box_bottom']<=12)
        T.cfg(delay=3000)
        await A.ev("(()=>{db.workorders[0].notes='b';save();cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(900)
        d1=await A.ev("document.querySelector('#v955Sync').innerText.match(/Being uploaded|Uploading|Saved/)?.[0]||''"); s1=await A.ev("document.getElementById('cloudStat').textContent")
        T.cfg(delay=40)
        for _ in range(90):
            if 'All changes saved' in await A.ev("document.getElementById('cloudStat').textContent"): break
            await A.pg.wait_for_timeout(1000)
        await A.pg.wait_for_timeout(800)
        d2=await A.ev("document.querySelector('#v955Sync')?document.querySelector('#v955Sync').innerText.includes('All confirmed by the database'):null"); s2=await A.ev("document.getElementById('cloudStat').textContent")
        rec('V2','Sync details left open while a change is saved','window shows "Uploading" while the status does, then "Saved / All confirmed" by itself, without reopening',{'status_during':s1,'window_during':d1,'status_after':s2,'window_after_says_confirmed':d2},'Uploading' in s1 and d1 in ('Being uploaded','Uploading') and 'All changes saved' in s2 and d2 is True)
        await A.pg.screenshot(path='C:/Users/USER/Desktop/PCS/up/evidence/sync_details_live_963.png')
        await A.pg.click('#cloudStat'); await A.pg.wait_for_timeout(300)
        rec('V3','Click the status again','window closes',{'open':await A.ev("!!document.getElementById('v955Sync')")},not await A.ev("!!document.getElementById('v955Sync')"))
        rec('V9','Page errors','none',A.errs,not A.errs); await br.close()
asyncio.run(main())
