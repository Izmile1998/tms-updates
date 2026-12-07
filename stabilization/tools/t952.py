import asyncio, json
from base import *
from aaaseed import SEED
W=".mdi-child[data-mdi-key=leaseinv] table.li-tb thead th"
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        # the user's state: DESCRIPTION and TOTAL resized before
        await ev("(()=>{LI.cw['inv.desc']=220;LI.cw['inv.tot']=40;const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{mdiSetRect(mdiWindows.get('leaseinv'),{left:0,top:0,width:1450,height:520});return 1})()"); await pg.wait_for_timeout(600)
        wid=lambda: ev(f"JSON.stringify(Object.fromEntries([...document.querySelectorAll('{W}')].map(t=>[t.innerText.trim(),Math.round(t.getBoundingClientRect().width)])))")
        w=json.loads(await wid()); print(w)
        ok('STATUS keeps its own size, DESCRIPTION takes the spare room',w.get('STATUS',999)<120 and w['DESCRIPTION']>500, (w.get('STATUS'),w['DESCRIPTION']))
        names=list(w.keys()); tot=[n for n in names if n.startswith('T') and n not in('TAX','TIME','TYPE')][0] if any(n.startswith('TOT') or n=='T...' for n in names) else None
        idx=[i for i,n in enumerate(names) if n in('TOTAL','AMOUNT') or n.startswith('T…') or n.startswith('T...')]
        # double-click the AMOUNT/TOTAL edge
        k='tot'; i=await ev(f"[...document.querySelectorAll('{W} .li-rz')].findIndex(h=>h.dataset.c==='inv.tot')")
        s0=await ev("JSON.stringify(LI.sort||null)")
        h=pg.locator(f"{W} .li-rz[data-c='inv.tot']"); bb=await h.bounding_box()
        await pg.mouse.dblclick(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(600)
        w2=json.loads(await wid()); print(w2)
        name=[n for n in w2 if n not in w or True][i]
        fit=await ev(f"(()=>{{const th=document.querySelectorAll('{W}')[{i}],tb=th.closest('table');const cells=[...tb.tBodies[0].rows].map(r=>r.cells[{i}]).filter(Boolean);return JSON.stringify(cells.map(c=>[c.scrollWidth,c.clientWidth]).filter(x=>x[0]>x[1]+1).length)}})()")
        ok('double-click fits the column to its text (nothing cut off)',fit=='0' and w2[name]>w[list(w.keys())[i]],(name,w[list(w.keys())[i]],'→',w2[name]))
        ok('double-click does not sort',await ev("JSON.stringify(LI.sort||null)")==s0)
        ok('fitted width kept',await ev("LI.cw['inv.tot']")==w2[name] or abs(await ev("LI.cw['inv.tot']")-w2[name])<=2, await ev("LI.cw['inv.tot']"))
        # drag DESCRIPTION wider then narrower: edge follows, and afterwards STATUS still small
        h=pg.locator(f"{W} .li-rz[data-c='inv.desc']"); bb=await h.bounding_box(); x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
        di=await ev(f"[...document.querySelectorAll('{W} .li-rz')].findIndex(h=>h.dataset.c==='inv.desc')")
        await ev(f"window.__t=document.querySelectorAll('{W}')[{di}];1")
        await pg.mouse.move(x,y); await pg.mouse.down(); er=[]
        for j in range(1,7):
            await pg.mouse.move(x-25*j,y); await ev("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))")
            er.append(round(abs(await ev("window.__t.getBoundingClientRect().right")-(x-25*j)),1))
        await pg.mouse.up(); await pg.wait_for_timeout(500)
        ok('DESCRIPTION edge follows the mouse while dragging',max(er)<=6,er)
        w3=json.loads(await wid()); print(w3)
        ok('after letting go STATUS is still its own size',w3.get('STATUS',999)<120,w3.get('STATUS'))
        await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path='C:/Users/USER/Desktop/PCS/work/shots950/Invoices columns 952.png')
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
