import asyncio, json
from base import *
from aaaseed import SEED
from invmin import MK
O='C:/Users/USER/Desktop/PCS/work/shots953/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev(MK)
        await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='Ryder';LI.openI('liRYD1')},400);return 1})()"); await pg.wait_for_timeout(1500)
        snap=await ev("JSON.stringify(LI.aaaSrc.INV().find(x=>x.id==='liRYD1'))")
        # sizes
        bad=[]
        for wd in range(700,1600,37):
            await ev(f"(()=>{{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{{left:5,top:5,width:{wd},height:420}});return 1}})()"); await pg.wait_for_timeout(120)
            r=json.loads(await ev("""(()=>{const w=mdiWindows.get('leaseinv'),p=w.pane,sc=p.querySelector('.li-sc'),tb=p.querySelector('table.li-tb'),ths=[...tb.tHead.rows[0].cells];
              const cut=[...tb.tBodies[0].rows].flatMap(r=>[...r.cells].map((c,i)=>c.scrollWidth>c.clientWidth+1&&!c.classList.contains('li-dsc')?ths[i].innerText:null)).filter(Boolean);
              const t=p.querySelector('.li-top'),f=p.querySelector('.li-foot');const rows=el=>{const ys=[...el.children].filter(c=>c.getClientRects().length&&getComputedStyle(c).display!=='none').map(c=>Math.round(c.getBoundingClientRect().top+c.getBoundingClientRect().height/2));return Math.max(...ys)-Math.min(...ys);};
              const edb=p.querySelector('.li-edb').getBoundingClientRect(),fr=f.getBoundingClientRect();
              return JSON.stringify({w:w.el.offsetWidth,h:sc.scrollWidth>sc.clientWidth+1,cut:[...new Set(cut)],topSpread:rows(t),footSpread:rows(f),edbIn:edb.top>=fr.top-1&&edb.bottom<=fr.bottom+1&&edb.right<=fr.right+1,ths:ths.map(t=>Math.round(t.getBoundingClientRect().left)),tds:[...tb.tBodies[0].rows[0].cells].map(t=>Math.round(t.getBoundingClientRect().left))})})()"""))
            if r['h'] or r['cut'] or r['footSpread']>12 or r['topSpread']>14 or not r['edbIn'] or r['ths']!=r['tds']: bad.append(r)
        ok('700–1600px wide: no sideways scrolling, no cut amounts, toolbars on one line, headers line up, pencil in place',not bad,bad[:2])
        mw=await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:5,top:5,width:300,height:150});return 1})()"); await pg.wait_for_timeout(400)
        mn=json.loads(await ev("JSON.stringify([mdiWindows.get('leaseinv').el.offsetWidth,mdiWindows.get('leaseinv').el.offsetHeight,LI.minW,LI.minH])")); print('minimum window',mn)
        ok('window cannot be made smaller than its layout needs',mn[0]>=mn[2]-1 and mn[1]>=mn[3]-1 and mn[0]<760,mn)
        # interactive resize via the corner grip
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:20,top:20,width:900,height:480});return 1})()"); await pg.wait_for_timeout(300)
        g=await pg.locator(".mdi-child[data-mdi-key=leaseinv] .mdi-resize.se").bounding_box(); print("grip",g)
        await pg.mouse.move(g['x']+g['width']/2,g['y']+g['height']/2); await pg.mouse.down(); await pg.mouse.move(g['x']-100,g['y']-60,steps=6); await pg.wait_for_timeout(100); mid=json.loads(await ev("JSON.stringify([mdiWindows.get('leaseinv').el.offsetWidth,mdiWindows.get('leaseinv').el.offsetHeight])")); print('part way',mid); await pg.mouse.move(g['x']-600,g['y']-400,steps=12); await pg.mouse.up(); await pg.wait_for_timeout(400)
        gw=json.loads(await ev("JSON.stringify([mdiWindows.get('leaseinv').el.offsetWidth,mdiWindows.get('leaseinv').el.offsetHeight])"))
        ok('dragging the corner stops at the minimum size',abs(gw[0]-mn[2])<=3 and abs(gw[1]-mn[3])<=3,gw)
        await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path=O+'1 Minimum size.png')
        # invoice list anchored
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:20,top:20,width:900,height:480});return 1})()"); await pg.wait_for_timeout(300)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        rel=lambda: ev("(()=>{const b=document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-ibtn').getBoundingClientRect(),m=document.getElementById('liIM');if(!m)return null;const r=m.getBoundingClientRect();return JSON.stringify([Math.round(r.right-b.right),Math.round(b.top-r.bottom),Math.round(r.top-b.bottom)])})()")
        r0=await rel(); print('list vs button',r0)
        t=await pg.locator(".mdi-child[data-mdi-key=leaseinv] .mdi-title").bounding_box()
        await pg.mouse.move(t['x']+100,t['y']+10); await pg.mouse.down()
        moved=[]
        for i in range(1,9):
            await pg.mouse.move(t['x']+100+30*i,t['y']+10+25*i); await ev("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))")
            moved.append(await rel())
        await pg.mouse.up(); await pg.wait_for_timeout(200)
        print('while moving',moved)
        ok('invoice list stays with its button while the window is dragged',r0 is not None and all(json.loads(m)[0]==0 and any(0<=v<=6 for v in json.loads(m)[1:]) for m in moved),moved)
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:200,top:150,width:1000,height:520});return 1})()"); await pg.wait_for_timeout(200)
        r1=await rel(); ok('…and when the window is resized',r1 is not None and json.loads(r1)[0]==0,r1)
        await pg.screenshot(path=O+'2 Invoice list anchored.png')
        # opens below when there is room below
        await ev("(()=>{document.getElementById('liIM')&&document.getElementById('liIM').remove();const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:20,top:-1,width:900,height:200});return 1})()"); await pg.wait_for_timeout(300)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        dirn=json.loads(await rel()); ok('opens below the button when there is more room below',dirn[2]>=0 and dirn[2]<=8,dirn)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150); ok('Esc closes it (and only it)',await ev("!document.getElementById('liIM')&&mdiWindows.has('leaseinv')"),await ev("JSON.stringify([!!document.getElementById('liIM'),mdiWindows.has('leaseinv'),document.activeElement&&document.activeElement.className])"))
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:20,top:300,width:900,height:420});return 1})()"); await pg.wait_for_timeout(200)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        dirn=json.loads(await rel()); ok('opens above when there is more room above',dirn[1]>=0 and dirn[1]<=8,dirn)
        await pg.mouse.click(1500,900); await pg.wait_for_timeout(150); ok('clicking outside closes it',await ev("!document.getElementById('liIM')"))
        # minimize / other window / close
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(200)
        await pg.click(".mdi-child[data-mdi-key=leaseinv] .mdi-title-actions button[data-action=min]"); await pg.wait_for_timeout(300)
        ok('minimizing the window closes it',await ev("!document.getElementById('liIM')"))
        await ev("(()=>{mdiOpen('leaseinv');return 1})()"); await pg.wait_for_timeout(500)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(200)
        await ev("(()=>{mdiOpen('maintreports');return 1})()"); await pg.wait_for_timeout(600)
        ok('another window becoming active closes it',await ev("!document.getElementById('liIM')"))
        await ev("(()=>{mdiOpen('leaseinv');return 1})()"); await pg.wait_for_timeout(500)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(200)
        await pg.click(".mdi-child[data-mdi-key=leaseinv] .mdi-title-actions button[data-action=close]"); await pg.wait_for_timeout(500)
        ok('closing the window removes it (nothing left floating)',await ev("!document.getElementById('liIM')&&document.querySelectorAll('.li-im').length===0"))
        ok('invoice data unchanged',await ev("JSON.stringify(LI.aaaSrc.INV().find(x=>x.id==='liRYD1'))")==snap)
        # dark mode
        await ev("(()=>{document.body.classList.add('v14-dark');setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='Ryder';LI.openI('liRYD1')},300);return 1})()"); await pg.wait_for_timeout(1200)
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:20,top:20,width:760,height:420});return 1})()"); await pg.wait_for_timeout(400)
        await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path=O+'3 Dark mode narrow.png')
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
