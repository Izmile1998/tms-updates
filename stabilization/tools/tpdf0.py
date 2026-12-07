import asyncio, json, sys
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        r=await pg.evaluate("""async()=>{const buf=await (await fetch('/penske.pdf')).arrayBuffer();const pages=await window.LI.read(buf);return pages;}""")
        for i,pgl in enumerate(r):
            print('--- page',i+1)
            for l in pgl: print(repr(l))
        inv=await ev("(async()=>{const buf=await (await fetch('/penske.pdf')).arrayBuffer();const pages=await window.LI.read(buf);return JSON.stringify(liParse(pages,'Auto'))})()")
        print(inv)
        await b.close()
asyncio.run(main())
