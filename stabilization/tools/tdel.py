import asyncio, json
from base import *
from aaaseed import SEED
O='C:/Users/USER/Desktop/PCS/work/shots948/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
W='.mdi-child[data-mdi-key=aaarep]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED())
        await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1200)
        await ev("(()=>{const p=aaaP();p.preset='lastmonth';aaaPSave();mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:1580,height:800});TMSV42.set('view','detailed');TMSV42.set('tab','dilmurod');return 1})()"); await pg.wait_for_timeout(900)
        tot0=await ev("aaaRepData('dilmurod').owners[0].cents")
        k=await ev("(()=>{const td=[...document.querySelectorAll('.aaa-w .aaa-t td.aaa-is[data-key]')].find(t=>/^wo:/.test(t.dataset.key));return td.dataset.key})()")
        e=json.loads(await ev(f"JSON.stringify((()=>{{const e=aaaRepD.idx.get('{k}');return {{truck:e.truck,issue:e.issue,c:e.cents}}}})())"))
        print('removing',k,e)
        await pg.click(f".aaa-w .aaa-t td.aaa-is[data-key='{k}']",button='right'); await pg.wait_for_timeout(300)
        m=await ev("document.getElementById('aaaPop')?.innerText||''")
        ok('right-click shows Open / Remove from the report','Remove from the report' in m,m.replace('\n',' | '))
        await pg.screenshot(path=O+'4 Right-click remove.png',clip={'x':300,'y':150,'width':900,'height':450})
        await pg.click("#aaaPop button[data-a=del]"); await pg.wait_for_timeout(300)
        q=await ev("document.getElementById('v11ConfirmText').textContent")
        ok('asks first, says nothing else is changed','not changed' in q,q[:90])
        await pg.click('#v11ConfirmYes'); await pg.wait_for_timeout(900)
        tot1=await ev("aaaRepData('dilmurod').owners[0].cents")
        ok('total goes down by that amount',tot0-tot1==e['c'],(tot0,tot1))
        gone=await ev(f"!document.querySelector(\".aaa-w .aaa-t td.aaa-is[data-key='{k}']\")")
        nit=await ev("document.querySelector('.aaa-w .aaa-nit')?.innerText||''")
        ok('gone from the truck, listed under Found but not in the totals with Put back',gone and 'Removed from the report' in nit and 'Put back' in nit, nit[:200].replace('\n',' | '))
        ok('the work order itself is unchanged',await ev(f"!!db.workorders.find(w=>'wo:'+w.id==='{k}')"))
        ok('history records it',await ev("JSON.stringify(db.aaaAudit||[]).includes('Removed from the report')"))
        await pg.locator(W).screenshot(path=O+'5 Removed - Put back.png')
        await pg.click(".aaa-w .aaa-nit button:has-text('Put back')"); await pg.wait_for_timeout(900)
        ok('Put back restores it',await ev("aaaRepData('dilmurod').owners[0].cents")==tot0)
        # Delete key with two selected
        L=json.loads(await ev("JSON.stringify([...document.querySelectorAll('.aaa-w .aaa-t td.aaa-is[data-key]')].map(t=>t.dataset.key).filter(k=>/^wo:/.test(k)).slice(0,2))"))
        await pg.click(f".aaa-w .aaa-t td.aaa-is[data-key='{L[0]}']"); await pg.wait_for_timeout(350)
        await pg.click(f".aaa-w .aaa-t td.aaa-is[data-key='{L[1]}']",modifiers=['Control']); await pg.wait_for_timeout(200)
        await pg.keyboard.press('Delete'); await pg.wait_for_timeout(300)
        q=await ev("document.getElementById('v11ConfirmText').textContent"); ok('Delete key asks to remove 2','Remove 2 expenses' in q,q[:60])
        await pg.click('#v11ConfirmNo'); await pg.wait_for_timeout(300)
        ok('No keeps them',await ev("aaaRepData('dilmurod').owners[0].cents")==tot0)
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
