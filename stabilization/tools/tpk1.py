import asyncio, json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        inv=await ev("(async()=>{const buf=await (await fetch('/penske.pdf')).arrayBuffer();const pages=await window.LI.read(buf);return JSON.stringify(liParse(pages,'Auto'))})()")
        inv=json.loads(inv)
        for k in ['no','date','due','total','sumTotal','parseWarn','parsed']: print(k,inv.get(k))
        for l in inv['lines']:
            print({k:l.get(k) for k in ['unit','myUnit','sub','subOk','cont','sect','page','per','miles','rate','variable','fixed','adjust','tax','total','ra','driver','begin','end','from','to','desc']})
        print('ERRS',errs)
        await b.close()
asyncio.run(main())
