import asyncio, json
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        print(await ev("typeof tmsColDrag"))
        h=pg.locator(".mdi-child[data-mdi-key=leaseinv] table.li-tb thead th:nth-child(2) .li-rz")
        bb=await h.bounding_box(); x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
        w0=await ev("document.querySelector('.mdi-child[data-mdi-key=leaseinv] table.li-tb thead th:nth-child(2)').getBoundingClientRect().width")
        print('hit',await ev(f"document.elementFromPoint({x},{y}).className"))
        await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+30,y); await pg.wait_for_timeout(50); await pg.mouse.move(x+60,y); await pg.wait_for_timeout(50)
        w1=await ev("document.querySelector('.mdi-child[data-mdi-key=leaseinv] table.li-tb thead th:nth-child(2)').getBoundingClientRect().width")
        await pg.mouse.up()
        print(w0,w1,[e for e in errs if 'ERR_FAILED' not in e][:5])
        await b.close()
asyncio.run(main())
