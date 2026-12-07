import asyncio, tmulti as T, sys
from playwright.async_api import async_playwright
async def main(url):
    T.URL=url; T.cfg(reset=1, delay=100, echo_delay=2500)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br)
        await A.use()
        await A.ev("(()=>{const d=document.querySelector('.est-host details[data-p=co]');if(d)d.open=true;return 1})()")
        await A.pg.wait_for_timeout(300); await A.ev("(()=>{const f=document.querySelector('.est-host input[data-k=\\'co.email\\']');f.scrollIntoView();f.focus();return 1})()")
        for w in ['sdf','sdf','sd','f@','$','x','y']:
            await A.pg.keyboard.type(w, delay=60); await A.pg.wait_for_timeout(1400)
        await A.pg.wait_for_timeout(4000)
        allp=await A.ev("window.__pops")
        print(url.split('/')[-1], 'popups:', allp[:2], flush=True)
        if allp: await A.pg.screenshot(path='C:/Users/USER/Desktop/PCS/work/shots937/0 Bug reproduced on 1.0.936.png')
        await br.close()
asyncio.run(main(sys.argv[1]))
