import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1200)
        print(await ev("(()=>{const w=mdiWindows.get('aaarep');let e=document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-w'),o=[];while(e&&o.length<6){const cs=getComputedStyle(e);o.push(e.className+' h='+e.getBoundingClientRect().height+' d='+cs.display+' fd='+cs.flexDirection+' ov='+cs.overflow);e=e.parentElement;}return o.join('\\n')+'\\nPANE '+(w.pane===document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-w').parentElement)})()"))
        await b.close()
asyncio.run(main())
