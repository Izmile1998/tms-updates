import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); print(await seed(pg,ev))
        sid=await ev("EST.ed.getState().estimates[0].id")
        await ev("(()=>{window.__au=activeUser;activeUser='wade';v9IsAdm=()=>true;estMount(true);return 1})()"); await pg.wait_for_timeout(1500)
        print(await ev("({ed:!!EST.ed,loaded:EST.loadedCo,user:EST.user,n:EST.ed&&EST.ed.getState().estimates.length,html:document.querySelector('.mdi-child[data-mdi-key=estimates] .est-host')?.className, txt:document.querySelector('.mdi-child[data-mdi-key=estimates]')?.innerText.slice(0,200)})"))
        await ev("(()=>{const S=EST.ed.getState();S.current='"+sid+"';EST.ui.mode='edit';estMount(true);return 1})()"); await pg.wait_for_timeout(900)
        print(await ev("({mode:EST.ed.mode(),cur:EST.ed.current(),ro:EST.ed.readOnly(),bar:document.querySelector('.est-host .robar')?.innerText})"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
