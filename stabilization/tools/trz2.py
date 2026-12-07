import asyncio, json
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        print(await ev("JSON.stringify([...document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] table.li-tb thead th')].slice(0,6).map(t=>t.outerHTML.slice(0,200)))"))
        print(await ev("JSON.stringify(getEventListeners?1:0)") if False else '')
        await b.close()
asyncio.run(main())
