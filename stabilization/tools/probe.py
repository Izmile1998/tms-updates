import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p)
        await openEst(pg,ev)
        print(await pg.evaluate("""[...document.body.children].filter(e=>e.getClientRects().length&&getComputedStyle(e).position=='fixed').map(e=>e.tagName+'#'+e.id+'.'+e.className+' z'+getComputedStyle(e).zIndex+' '+(e.textContent||'').trim().slice(0,40))"""))
        print(await pg.evaluate("[...document.querySelectorAll('.mdi-child')].map(e=>e.dataset.mdiKey+' '+e.getBoundingClientRect().width)"))
        await b.close()
asyncio.run(main())
