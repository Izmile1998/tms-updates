import asyncio,json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1920,1080)
        print(await ev("JSON.stringify([...document.querySelectorAll('button,[role=button]')].filter(x=>{const r=x.getBoundingClientRect();return r.top<60&&r.left>1700&&r.width>0}).map(x=>[x.id,x.className,x.title||x.getAttribute('aria-label')||'',x.outerHTML.slice(0,120)]))"))
        await b.close()
asyncio.run(main())
