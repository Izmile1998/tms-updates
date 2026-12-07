import asyncio, json
from apop import boot
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');return 1})()"); await pg.wait_for_timeout(1200)
        print(await ev("JSON.stringify({t:typeof mdiActive,v:(typeof mdiActive!=='undefined'?String(mdiActive):'').slice(0,60),act:(document.querySelector('.mdi-child.active')||{}).dataset,inputs:[...mdiWindows.get('leaseinv').el.querySelectorAll('input')].map(i=>i.type+'|'+i.className+'|'+i.placeholder+'|'+!!i.offsetParent)})"))
        await ev("(()=>{window.__kd=[];document.addEventListener('keydown',e=>window.__kd.push('doc-bubble:'+e.key+':'+e.defaultPrevented),false);window.addEventListener('keydown',e=>window.__kd.push('win-cap:'+e.key),true);return 1})()")
        await pg.mouse.click(700,700); await pg.keyboard.press('Control+f'); await pg.wait_for_timeout(300)
        print(await ev("JSON.stringify({kd:window.__kd,a:document.activeElement.tagName})"))
        await b.close()
asyncio.run(main())
