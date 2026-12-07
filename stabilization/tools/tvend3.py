import asyncio, tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=200, echo_delay=800)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br); await A.pg.wait_for_timeout(3000)
        await A.ev("(()=>{v5Aux.vendorslist=(v5Aux.vendorslist||[]).concat([{name:'ZZ Test Shop'}]);v5AuxSave();return 1})()"); await A.pg.wait_for_timeout(4000)
        B = await T.PC('B','wade','uid-wade').start(br); await B.pg.wait_for_timeout(5000)
        await B.ev("setRibbon('lists');mdiOpen('vendorslist')");await B.pg.wait_for_timeout(800)
        t=await B.ev("document.querySelector('.mdi-child[data-mdi-key=vendorslist]').innerText")
        print('B sees vendor added by A:', 'ZZ Test Shop' in t, await B.ev("(v5Aux.vendorslist||[]).length"))
        await br.close()
asyncio.run(main())
