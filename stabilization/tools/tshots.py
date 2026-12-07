import asyncio, tmulti as T
from playwright.async_api import async_playwright
O='C:/Users/USER/Desktop/PCS/work/shots937/'
async def main():
    T.cfg(reset=1, delay=0, echo_delay=0)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','wade','uid-wade').start(br)
        print('sample total', await A.ev("EstimateCore.totals(EstimateCore.sampleEstimate(),EstimateCore.defaultState().settings).grand"))
        ia = await A.use(); await A.type('Straight Line Freight'); await A.settle()
        M = await T.PC('M','izzy','uid-izzy',admin=True).start(br)
        await M.ev("(()=>{EST.ui.mode='preview';estMount(true);return 1})()"); await M.pg.wait_for_timeout(400)
        await M.pg.locator('.est-host [data-z=saved]').click(); await M.pg.locator('.est-host .svp [data-sv="1"]').click(); await M.pg.wait_for_timeout(300)
        await M.pg.locator('.mdi-child[data-mdi-key=estimates]').screenshot(path=O+'11 Admin saved list shows who saved each.png')
        await M.pg.keyboard.press('Escape'); await M.open(ia)
        await M.pg.locator('.mdi-child[data-mdi-key=estimates]').screenshot(path=O+'12 Someone elses estimate - read-only light.png')
        A3 = await T.PC('A3','wade','uid-wade').start(br); await A3.open(ia)
        await A3.ev("document.body.classList.add('v14-dark')"); await A3.pg.wait_for_timeout(300)
        await A3.pg.locator('.mdi-child[data-mdi-key=estimates]').screenshot(path=O+'13 Open on another computer - read-only dark.png')
        await br.close()
asyncio.run(main())
