import asyncio, json, os
from base import *
from aaaseed import SEED
O='C:/Users/USER/Desktop/PCS/work/shots944/'; os.makedirs(O,exist_ok=True)
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''),flush=True)
W='.mdi-child[data-mdi-key=aaarep]'
LAY="""(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaarep]'),b=w.querySelector('.aaa-body');
 const secs=[...b.querySelectorAll('.aaa-sec,.aaa-sum')].map(s=>{const h=s.querySelector('.aaa-cap').getBoundingClientRect(),t=s.querySelector('table').getBoundingClientRect();return [Math.round(h.left-t.left),Math.round(h.right-t.right)];});
 const tot=[...b.querySelectorAll('.aaa-sec thead th:last-child')].map(x=>Math.round(x.getBoundingClientRect().left));
 const cut=[...b.querySelectorAll('.aaa-t td')].filter(td=>td.scrollWidth>td.clientWidth+1).length;
 return {hs:b.scrollWidth-b.clientWidth,secs,tot,cut,grand:!!b.querySelector('.aaa-grand'),w:Math.round(w.getBoundingClientRect().width)};})()"""
async def main():
    async with async_playwright() as p:
        for (vw,vh) in [(1280,720),(1366,768),(1920,1080)]:
            b,pg,ev,errs=await start(p,vw,vh); await clean(pg)
            await ev(SEED()); await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
            await ev("mdiMaximize('aaarep')"); await pg.wait_for_timeout(400)
            for view in ['detailed','summary']:
                await ev(f"TMSV42.set('view','{view}')"); await pg.wait_for_timeout(500)
                L=await ev(LAY)
                ok(f'{vw}×{vh} {view}: no sideways scrolling, nothing cut off, band = table width'+(', Total columns line up' if view=='detailed' else ''), L['hs']<=0 and L['cut']==0 and all(a==0 and c==0 for a,c in L['secs']) and (view=='summary' or len(set(L['tot']))==1) and not L['grand'], L)
                await pg.locator(W).screenshot(path=O+f'{vw}x{vh} {view}.png')
            # restored, then a narrow window: sensible minimum, scrolls instead of cutting
            await ev("mdiMaximize('aaarep')"); await ev("mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:820,height:500})"); await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(500)
            L=await ev(LAY)
            if vw==1280: ok('Very narrow window (820 px): nothing is cut; the table keeps a minimum width and scrolls sideways', L['cut']==0 and L['hs']>0 and all(a==0 and c==0 for a,c in L['secs']), L)
            await b.close()
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
        await ev("mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:1580,height:770});TMSV42.set('view','detailed')"); await pg.wait_for_timeout(600)
        al=await ev(f"(()=>{{const c=[...document.querySelectorAll('{W} td.aaa-is')],a=[...document.querySelectorAll('{W} td.aaa-am')];return c.length===a.length&&c.every((x,i)=>Math.abs(x.getBoundingClientRect().top-a[i].getBoundingClientRect().top)<1)&&a.every(x=>x.querySelector('.n')&&x.querySelector('.v'))}})()")
        ok('Amounts: numbered like the issues, each on the line of its issue', al)
        # selection
        sel=lambda: ev(f"[[...document.querySelectorAll('{W} tr.aaa-pick')].map(r=>r.dataset.t)[0]||'',[...document.querySelectorAll('{W} td.aaa-pick')].map(t=>t.dataset.key)[0]||'']")
        await pg.locator(W+' tr[data-t="dilmurod:587198"] td').nth(2).click(); await pg.wait_for_timeout(350); s1=await sel()
        await pg.locator(W+' tr[data-t="dilmurod:587198"] td').nth(2).click(); await pg.wait_for_timeout(400); s2=await sel()
        ok('Click a truck row selects it; clicking it again clears it', s1[0]=='dilmurod:587198' and s2==['',''], (s1,s2))
        await pg.locator(W+' td.aaa-is[data-key="wo:059"]').click(); await pg.wait_for_timeout(350); s3=await sel()
        await pg.locator(W+' td.aaa-is[data-key="wo:060"]').click(); await pg.wait_for_timeout(350); s4=await sel()
        ok('Click an expense selects it with its truck; another click moves the selection', s3==['dilmurod:587198','wo:059'] and s4==['dilmurod:585512','wo:060'], (s3,s4))
        await pg.locator(W+' .aaa-cap').first.click(); await pg.wait_for_timeout(350); s5=await sel()
        ok('Click an empty spot clears the selection', s5==['',''], s5)
        await pg.locator(W+' td.aaa-is[data-key="wo:059"]').click(); await pg.wait_for_timeout(350)
        n0=await ev("mdiWindows.size"); await pg.locator(W+' td.aaa-is[data-key="wo:059"]').dblclick(); await pg.wait_for_timeout(800); s6=await sel()
        ok('Double-click opens the work order and does not flip the selection', await ev("mdiWindows.has('wo-detail:059')") and s6==['dilmurod:587198','wo:059'], s6)
        await ev("mdiTryClose('wo-detail:059',true);mdiFocus('aaarep')"); await pg.wait_for_timeout(400)
        # classification window
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(300)
        await ev(f"document.querySelector('{W} .aaa-body').scrollTop=60"); st0=await ev(f"document.querySelector('{W} .aaa-body').scrollTop")
        await pg.locator(W+' td.aaa-is .aaa-tags.fix').first.click(); await pg.wait_for_timeout(600)
        C=await ev("""(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaa-dlg]');if(!w)return null;const r=w.getBoundingClientRect(),db=w.querySelector('.aaa-db'),bt=[...w.querySelectorAll('.aaa-btns button')].map(b=>b.getBoundingClientRect()),s=[...w.querySelectorAll('select')].map(x=>x.getBoundingClientRect());
          return {title:w.querySelector('.mdi-title-text').innerText.trim(),x:!!w.querySelector('[data-action=close]'),hs:db.scrollWidth-db.clientWidth,ws:w.querySelector('.aaa-dw').scrollWidth-w.querySelector('.aaa-dw').clientWidth,btns:bt.every(b=>b.right<=r.right&&b.bottom<=r.bottom&&b.width>0),sel:s.every(x=>x.right<=r.right-8)&&s.length===2&&s[1].top>s[0].bottom,backdrop:!!document.querySelector('.aaa-ov'),active:mdiActive,kv:w.querySelector('.aaa-kv').innerText}})()""")
        ok('Category and Responsibility: a PCS window with ✕, no backdrop, no sideways scrollbar, both lists one under the other, buttons visible', C and C['title']=='Category and Responsibility' and C['x'] and C['hs']<=0 and C['ws']<=0 and C['btns'] and C['sel'] and not C['backdrop'] and C['active']=='aaa-dlg', C)
        ok('…shows truck, invoice #, lessor, date, description and amount', C and all(k in C['kv'] for k in ['Truck','Invoice #','Lessor','Expense date','Original description','Amount']), C and C['kv'])
        await pg.screenshot(path=O+'Category and Responsibility.png')
        r0=await ev("mdiRect(mdiWindows.get('aaa-dlg'))")
        tb=pg.locator('.mdi-child[data-mdi-key=aaa-dlg] .mdi-title'); bb=await tb.bounding_box()
        w0=await ev("window.__aaaStat.write")
        await pg.mouse.move(bb['x']+60,bb['y']+10); await pg.mouse.down(); await pg.mouse.move(bb['x']+260,bb['y']+110,steps=8); await pg.mouse.up(); await pg.wait_for_timeout(300)
        r1=await ev("mdiRect(mdiWindows.get('aaa-dlg'))")
        ok('…can be dragged by its title bar; the report underneath is not redrawn', r1['left']-r0['left']>150 and r1['top']-r0['top']>60 and await ev("window.__aaaStat.write")==w0, (r0,r1))
        await pg.select_option('#ax-cp','other'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        ok('…ESC with a change asks first', await ev("mdiWindows.has('aaa-dlg')") and await ev("[...document.querySelectorAll('.mdi-confirm-shade,#v11ConfirmShade')].some(x=>x.getClientRects().length)"))
        await ev("(()=>{const b=[...document.querySelectorAll('.mdi-confirm-shade button,#v11ConfirmShade button')].find(x=>/no|cancel|keep|stay/i.test(x.textContent));b&&b.click();return 1})()"); await pg.wait_for_timeout(300)
        await pg.locator('.mdi-child[data-mdi-key=aaa-dlg] [data-action=close]').click(); await pg.wait_for_timeout(400)
        ok('…✕ with a change asks first too', await ev("mdiWindows.has('aaa-dlg')"))
        await ev("(()=>{const b=[...document.querySelectorAll('.mdi-confirm-shade button,#v11ConfirmShade button')].find(x=>/no|cancel|keep|stay/i.test(x.textContent));b&&b.click();return 1})()"); await pg.wait_for_timeout(300)
        await pg.locator('#aaaDlg button:has-text("Cancel")').click(); await pg.wait_for_timeout(400)
        ok('…Cancel closes it without saving; the report is active again', not await ev("mdiWindows.has('aaa-dlg')") and await ev("mdiActive")=='aaarep' and not await ev("(db.aaaRec||[]).some(r=>r.id.indexOf('cls:')===0)"))
        await pg.locator(W+' td.aaa-is .aaa-tags.fix').first.click(); await pg.wait_for_timeout(500)
        await pg.select_option('#ax-cp','owner'); n1=await ev("(db.aaaAudit||[]).length")
        await pg.locator('#aaaDlg [data-save]').dblclick(); await pg.wait_for_timeout(1000)
        st1=await ev(f"document.querySelector('{W} .aaa-body').scrollTop")
        ok('…Save (even double-clicked) saves once, closes, returns to the report at the same scroll position', not await ev("mdiWindows.has('aaa-dlg')") and await ev("mdiActive")=='aaarep' and await ev("(db.aaaAudit||[]).length")==n1+1 and st1==st0, (n1,await ev("(db.aaaAudit||[]).length"),st0,st1))
        # other dialogs are windows too
        await ev("mdiFocus('aaarep');TMSV42.settings()"); await pg.wait_for_timeout(500)
        S=await ev("(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaa-dlg]');const db=w.querySelector('.aaa-db');return [w.querySelector('.mdi-title-text').innerText.trim(),db.scrollWidth-db.clientWidth,!!document.querySelector('.aaa-ov')]})()")
        ok('Report settings is a window too (no backdrop, no sideways scroll)', S[0].startswith('AAA Lease') and S[1]<=0 and not S[2], S)
        await pg.screenshot(path=O+'Report settings.png'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        await ev("TMSV42.add()"); await pg.wait_for_timeout(500)
        S=await ev("(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaa-dlg]');const db=w.querySelector('.aaa-db');return [w.querySelector('.mdi-title-text').innerText.trim(),db.scrollWidth-db.clientWidth]})()")
        ok('Add expense is a window too', S[0]=='Add AAA Lease expense' and S[1]<=0, S)
        await pg.screenshot(path=O+'Add expense.png'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        ok('ESC closed it and the report is still open', not await ev("mdiWindows.has('aaa-dlg')") and await ev("mdiWindows.has('aaarep')"))
        # dark
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(200)
        await pg.locator(W+' td.aaa-is[data-key="wo:059"]').click(); await pg.wait_for_timeout(350)
        await pg.locator(W).screenshot(path=O+'Detailed - dark.png')
        k2=await ev("[...aaaRepD.R.L].find(e=>e.src==='inv').key"); await ev(f"TMSV42.cls('{k2}')"); await pg.wait_for_timeout(600)
        await pg.screenshot(path=O+'Category and Responsibility - dark.png'); await pg.locator('#aaaDlg button:has-text("Cancel")').click()
        await ev("document.body.classList.remove('v14-dark')")
        bad=[e for e in errs if 'Failed to load' not in e and 'unload' not in e and 'ERR_' not in e]
        ok('No script errors', not bad, bad[:5])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
asyncio.run(main())
