import asyncio, json
from base import *
from aaaseed import SEED
W=".mdi-child[data-mdi-key=leaseinv] table.li-tb thead th"
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{LI.cw['inv.desc']=900;mdiSetRect(mdiWindows.get('leaseinv'),{left:0,top:0,width:700,height:520});const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));LI.openI(iv.id);return 1})()"); await pg.wait_for_timeout(800)
        names=json.loads(await ev(f"JSON.stringify([...document.querySelectorAll('{W}')].map(t=>t.innerText.trim()))"))
        await ev("(()=>{const sc=document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-sc');sc.scrollLeft=sc.scrollWidth;return sc.scrollLeft})()"); await pg.wait_for_timeout(300)
        for nm,dx in [('AMOUNT',-60),('AMOUNT',60),('TAX',-50),('TOTAL',-40),('STATUS',-30)]:
            if nm not in names: continue
            idx=names.index(nm)+1
            h=pg.locator(f"{W}:nth-child({idx}) .li-rz"); bb=await h.bounding_box()
            if not bb or bb['x']>700: print(nm,'offscreen');continue
            x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
            await ev(f"window.__t=document.querySelector('{W}:nth-child({idx})');1")
            await pg.mouse.move(x,y); await pg.mouse.down(); er=[]
            for i in range(1,7):
                await pg.mouse.move(x+dx*i/6,y); await ev("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))")
                er.append(round(abs(await ev("window.__t.getBoundingClientRect().right")-(x+dx*i/6)),1))
            await pg.mouse.up(); await pg.wait_for_timeout(200)
            print(nm,dx,'distance edge↔mouse',er)
        await b.close()
asyncio.run(main())
