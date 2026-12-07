import asyncio, json
from base import *
from aaaseed import SEED
from invmin import MK
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev(MK)
        await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='Ryder';LI.openI('liRYD1')},400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("""(()=>{window.__k=[];['keydown'].forEach(t=>{window.addEventListener(t,e=>{if(e.key==='Escape')window.__k.push('win-cap-first')},true);});const o=Event.prototype.stopImmediatePropagation,o2=Event.prototype.stopPropagation;Event.prototype.stopImmediatePropagation=function(){if(this.key==='Escape')window.__k.push('stopImm '+new Error().stack.split('\\n')[2].trim().slice(0,90));return o.call(this)};Event.prototype.stopPropagation=function(){if(this.key==='Escape')window.__k.push('stop '+new Error().stack.split('\\n')[2].trim().slice(0,90));return o2.call(this)};return 1})()""")
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        print(await ev("JSON.stringify(window.__k)"), await ev("JSON.stringify([!!document.getElementById('liIM'),mdiWindows.has('leaseinv')])"))
        await b.close()
asyncio.run(main())
