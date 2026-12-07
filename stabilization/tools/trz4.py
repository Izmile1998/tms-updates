import asyncio, json
from base import *
from aaaseed import SEED
W=".mdi-child[data-mdi-key=leaseinv] table.li-tb thead th"
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{mdiSetRect(mdiWindows.get('leaseinv'),{left:0,top:0,width:1450,height:520});return 1})()"); await pg.wait_for_timeout(500)
        rects=lambda: ev(f"JSON.stringify([...document.querySelectorAll('{W}')].map(t=>Math.round(t.getBoundingClientRect().right)))")
        sortS=lambda: ev(f"[...document.querySelectorAll('{W}')].map(t=>t.innerText).join('|')")
        s0=await sortS(); r0=json.loads(await rects()); print('before',r0)
        h=pg.locator(W+":nth-child(5) .li-rz"); bb=await h.bounding_box(); x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
        await pg.mouse.move(x,y); await pg.mouse.down()
        for i in range(1,7): await pg.mouse.move(x-20*i,y); await pg.wait_for_timeout(20)
        await pg.mouse.up(); await pg.wait_for_timeout(300)
        r1=json.loads(await rects()); print('after drag',r1)
        print('sorted by the drag?', (await sortS())!=s0)
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));LI.openI(iv.id);return 1})()") ; await pg.wait_for_timeout(400)
        r2=json.loads(await rects()); print('after redraw',r2)
        print('columns jump after redraw?', r1!=r2)
        print('DESCRIPTION edge followed the mouse:',abs(r1[4]-(x-120))<=6, r1[4], x-120)
        await b.close()
asyncio.run(main())
