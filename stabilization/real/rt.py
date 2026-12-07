import asyncio,json,os
from playwright.async_api import async_playwright
E=json.load(open('C:/Users/USER/Desktop/PCS/real/env.json'))
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
        pg=await br.new_page(); await pg.goto('http://localhost:8790/rt.html')
        print(json.dumps(await pg.evaluate("E=>window.run(E)",E))); await br.close()
asyncio.run(main())
