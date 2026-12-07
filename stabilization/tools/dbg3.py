import asyncio,json
import tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=50, echo_delay=100)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','wade','uid-wade').start(br)
        ia = await A.use(); await A.type(' first'); await A.settle()
        A3 = await T.PC('A3','wade','uid-wade').start(br)
        await A3.open(ia)
        print(await A3.ev("(()=>{const b=document.querySelector('.est-host [data-ro=take]');if(!b)return 'none';const r=b.getBoundingClientRect();const el=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {dis:b.disabled,r:[r.x,r.y,r.width,r.height],top:el&&el.outerHTML.slice(0,150),inert:!!b.closest('[inert]')}})()"))
        await A3.pg.screenshot(path='/tmp/a3.png')
        await br.close()
asyncio.run(main())
