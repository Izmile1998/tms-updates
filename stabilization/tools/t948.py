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
        st=json.loads(await ev("""(()=>{const is=document.querySelector('.aaa-w .aaa-t td.aaa-is'),am=document.querySelector('.aaa-w .aaa-t td.aaa-am');const a=getComputedStyle(is),c=getComputedStyle(am);
          const rows=[...document.querySelectorAll('.aaa-w .aaa-t td.aaa-is .n')].map(n=>Math.round(n.getBoundingClientRect().left));const amn=[...document.querySelectorAll('.aaa-w .aaa-t td.aaa-am .n')].map(n=>Math.round(n.getBoundingClientRect().left));
          const vr=[...document.querySelectorAll('.aaa-w .aaa-t td.aaa-am .v')].map(n=>Math.round(n.getBoundingClientRect().right));
          return JSON.stringify({ia:a.textAlign,aa:c.textAlign,bt:a.borderTopStyle+' '+a.borderTopWidth,bb:a.borderBottomStyle,abt:c.borderTopStyle,nums:[...new Set(rows)],amn:[...new Set(amn)],vr:[...new Set(vr)]})})()"""))
        print(st)
        ok('Issue and Amount left aligned',st['ia']=='left' and st['aa']=='left')
        ok('every issue has top and bottom lines',st['bt'].startswith('solid') and st['bb']=='solid' and st['abt']=='solid')
        ok('issue numbers line up (one left edge per table)',len(st['nums'])<=2,st['nums'])
        ok('amount numbers and amounts line up',len(st['amn'])<=2 and len(st['vr'])<=2,(st['amn'],st['vr']))
        await pg.locator(W).screenshot(path=O+'1 Detailed left aligned with lines.png')
        # eye menu under the eye
        await pg.click('#aaaEye .v33e-ic'); await pg.wait_for_timeout(300)
        pos=json.loads(await ev("(()=>{const b=document.querySelector('#aaaEye .v33e-ic').getBoundingClientRect(),m=document.querySelector('body>.aaa-eyem').getBoundingClientRect();return JSON.stringify({bx:b.left+b.width/2,by:b.bottom,ml:m.left,mr:m.right,mt:m.top})})()"))
        ok('column list opens right under the eye',pos['ml']<=pos['bx']<=pos['mr'] and 0<=pos['mt']-pos['by']<=8,pos)
        await pg.screenshot(path=O+'2 Column list under the eye.png',clip={'x':1100,'y':0,'width':500,'height':420})
        await pg.click('body>.aaa-eyem label:nth-of-type(1) input'); await pg.wait_for_timeout(400)
        vin=await ev("[...document.querySelectorAll('.aaa-w .aaa-t thead th')].some(t=>/VIN/.test(t.innerText))")
        ok('unticking VIN# hides it, list stays open',not vin and await ev("!!document.querySelector('body>.aaa-eyem')"))
        await pg.click('body>.aaa-eyem label:nth-of-type(1) input'); await pg.wait_for_timeout(300)
        await pg.mouse.click(700,600); await pg.wait_for_timeout(200)
        ok('clicking elsewhere closes the list',await ev("!document.querySelector('body>.aaa-eyem')"))
        # refresh: toolbar and title bar
        await ev("cloud.on=false;1")
        await pg.click(W+" button[title='Refresh data']"); await pg.wait_for_timeout(150)
        sp=await ev("!!document.querySelector(\".mdi-child[data-mdi-key=aaarep] button[title='Refresh data'].spin\")&&!!document.querySelector('.mdi-child[data-mdi-key=aaarep] .v7-refresh-flash')")
        await pg.wait_for_timeout(900)
        s1=await ev("document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-status').innerText")
        ok('toolbar Refresh turns and reports',sp and 'Refreshed' in s1,s1[:60])
        tb=await ev("(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaarep]');const b=[...w.querySelectorAll('button')].filter(x=>!x.closest('.aaa-body')&&!x.closest('.aaa-tb,.aaa-bar,.aaa-ibs')&&((x.title||'').toLowerCase()==='refresh'||x.querySelector('use[href=\"#pcs-refresh\"]')));return b.length})()")
        print('title-bar refresh buttons',tb)
        if tb:
            await ev("(()=>{TMSV42._ref=0;document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-status').innerHTML='';return 1})()")
            await ev("(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaarep]');const b=[...w.querySelectorAll('button')].find(x=>!x.closest('.aaa-body')&&((x.title||'').toLowerCase()==='refresh'||x.querySelector('use[href=\"#pcs-refresh\"]')));b.click();return 1})()")
            await pg.wait_for_timeout(1100)
            s2=await ev("document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-status').innerText")
            ok('title-bar refresh works',('Refreshed' in s2) and await ev("mdiWindows.has('aaarep')"),s2[:60])
        # keyboard
        await ev("mdiFocus('aaarep');1")
        first=await ev("document.querySelector('.aaa-w .aaa-t td.aaa-is[data-key]').dataset.key")
        await pg.click(".aaa-w .aaa-t td.aaa-is[data-key='%s']"%first); await pg.wait_for_timeout(350)
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(150)
        k=json.loads(await ev("JSON.stringify(aaaSel)"))
        L=json.loads(await ev("JSON.stringify([...document.querySelectorAll('.aaa-w .aaa-t td.aaa-is[data-key]')].map(t=>t.dataset.key))"))
        ok('Arrow Down moves to the next expenses',k['e']==L[2],k['e'])
        await pg.keyboard.press('Shift+ArrowDown'); await pg.wait_for_timeout(100)
        k=json.loads(await ev("JSON.stringify(aaaSel)"))
        ok('Shift+Arrow extends the selection',k['E']==L[2:4],k['E'])
        await pg.keyboard.press('ArrowUp'); await pg.wait_for_timeout(100)
        k=json.loads(await ev("JSON.stringify(aaaSel)"))
        ok('Arrow Up moves back (one selected)',len(k['E'])==1)
        tr=await ev("document.querySelectorAll('.aaa-w .aaa-t tr.aaa-pick').length")
        ok('the truck row is selected with the expense',tr>0,tr)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(700)
        act=await ev("mdiActive")
        ok('Enter opens the selected item',act!='aaarep',act)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(500)
        act2=await ev("mdiActive")
        ok('Esc closes the opened window and returns to the report',act2=='aaarep' and await ev("!mdiWindows.has('%s')"%act),act2)
        # drag selection
        a=await pg.locator(".aaa-w .aaa-t td.aaa-is[data-key='%s']"%L[0]).bounding_box(); z=await pg.locator(".aaa-w .aaa-t td.aaa-is[data-key='%s']"%L[5]).bounding_box()
        await pg.mouse.move(a['x']+40,a['y']+a['height']/2); await pg.mouse.down()
        for i in range(1,9): await pg.mouse.move(a['x']+40,a['y']+a['height']/2+(z['y']-a['y'])*i/8); await pg.wait_for_timeout(30)
        await pg.mouse.up(); await pg.wait_for_timeout(400)
        k=json.loads(await ev("JSON.stringify(aaaSel)"))
        ok('drag down selects 6 expenses and their trucks',k['E']==L[0:6] and len(k['T'])>=2,(len(k['E']),k['T']))
        await pg.locator(W).screenshot(path=O+'3 Drag selection.png')
        # summary: truck drag + arrows
        await ev("TMSV42.set('view','summary');1"); await pg.wait_for_timeout(600)
        await pg.click(".aaa-w tr[data-t] td:nth-child(2)"); await pg.wait_for_timeout(350); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(100)
        k=json.loads(await ev("JSON.stringify(aaaSel)")); T=json.loads(await ev("JSON.stringify([...new Set([...document.querySelectorAll('.aaa-w tr[data-t]')].map(t=>t.dataset.t))])"))
        ok('Summary: arrows move between trucks',k['t']==T[1],k['t'])
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        ok('Esc clears the selection first',await ev("mdiWindows.has('aaarep')&&!aaaSel.t"))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        ok('second Esc closes AAA Lease Reports',await ev("!mdiWindows.has('aaarep')"))
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
