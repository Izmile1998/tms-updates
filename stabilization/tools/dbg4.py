import asyncio, tmulti as T
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br); await A.use()
        print(await A.ev("[...document.querySelectorAll('.est-host details[data-p=co] [data-k]')].map(x=>x.dataset.k)"))
        await br.close()
asyncio.run(main())
