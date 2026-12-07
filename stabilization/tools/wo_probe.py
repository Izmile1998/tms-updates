import asyncio,json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1200,800)
        print(await ev("JSON.stringify(db.workorders[0]||null).slice(0,900)"))
        print(await ev("woTotal.toString().slice(0,300)"))
        await b.close()
asyncio.run(main())
