import asyncio,sys
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p)
        await openEst(pg,ev)
        print(await seed(pg,ev))
        await pg.screenshot(path='C:/Users/USER/Desktop/PCS/tools/b2.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        await b.close()
asyncio.run(main())
