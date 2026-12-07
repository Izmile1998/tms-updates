import asyncio,json
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
O='C:/Users/USER/Desktop/PCS/work/shots949/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); await pg.wait_for_timeout(800)
        # make one estimate, give it a customer, go back
        await pg.click(H+' .top .use'); await pg.wait_for_timeout(700)
        num=await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);e.customer='PEEK TEST CUSTOMER';return e.number})()")
        await ev("(()=>{estAdapter().save(EST.ed.getState());return 1})()")
        await pg.click(H+' .top .back'); await pg.wait_for_timeout(600)
        cnt0=await ev("EST.ed.getState().estimates.length")
        await pg.click(H+' .svb'); await pg.wait_for_timeout(400)
        await pg.click(H+" .svp [data-open]"); await pg.wait_for_timeout(700)
        st=json.loads(await ev("JSON.stringify({ed:document.querySelector('.est-host').classList.contains('est-edit'),pv:document.querySelector('.est-host').classList.contains('est-preview'),btn:document.querySelector('.est-host .top .use').textContent,vis:getComputedStyle(document.querySelector('.est-host .top .use')).display,pgn:document.querySelector('.est-host .pgn').innerText,inputs:document.querySelectorAll('.est-host .ed input:not([disabled])').length,edv:getComputedStyle(document.querySelector('.est-host .ed')).display})"))
        print(st)
        ok('choosing a saved estimate does not open the editor',not st['ed'] and st['pv'])
        ok('it shows that estimate in preview','#'+str(num) in st['pgn'] and 'Preview' in st['pgn'],st['pgn'])
        ok('button reads Edit This Estimate',st['btn']=='Edit This Estimate' and st['vis']!='none')
        ok('nothing new was created',await ev("EST.ed.getState().estimates.length")==cnt0)
        await pg.locator(W).screenshot(path=O+'1 Saved estimate preview.png')
        await pg.click(H+' .top .use'); await pg.wait_for_timeout(700)
        st2=json.loads(await ev("JSON.stringify({ed:document.querySelector('.est-host').classList.contains('est-edit'),cur:EST.ed.getState().current,n:EST.ed.getState().estimates.length})"))
        ok('Edit This Estimate opens it for editing (same estimate, no copy)',st2['ed'] and st2['n']==cnt0,st2)
        await pg.click(H+' .top .back'); await pg.wait_for_timeout(500)
        b2=await ev("document.querySelector('.est-host .top .use').textContent")
        ok('back from editing shows the invoice type with Use This Invoice',b2=='Use This Invoice',b2)
        # back from the preview returns to the invoice type, the window stays open
        await pg.click(H+' .svb'); await pg.wait_for_timeout(300); await pg.click(H+" .svp [data-open]"); await pg.wait_for_timeout(500)
        await pg.click(H+' .top .back'); await pg.wait_for_timeout(500)
        ok('Back from the preview returns to the invoice type',await ev("mdiWindows.has('estimates')&&document.querySelector('.est-host .top .use').textContent==='Use This Invoice'"))
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
