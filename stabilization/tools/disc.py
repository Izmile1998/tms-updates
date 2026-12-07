import asyncio, json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1920,1080); await clean(pg)
        r=await ev("""(()=>{const tabs=[...document.querySelectorAll('[data-ribbon],[data-tab]')].filter(e=>e.offsetParent&&e.closest('.ribbon-tabs,.menu-bar,.tabs,.ribbon-head,header,nav')).map(e=>[e.tagName,e.className,e.dataset.ribbon||e.dataset.tab,e.innerText.trim()]);return JSON.stringify(tabs.slice(0,40))})()""")
        print(r)
        print(await ev("typeof setRibbon"), await ev("JSON.stringify(Object.keys(window).filter(k=>/ribbon/i.test(k)).slice(0,20))"))
        await b.close()
asyncio.run(main())
