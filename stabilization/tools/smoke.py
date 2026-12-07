import asyncio,os,sys
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p)
        r=await ev("JSON.stringify({b:APP_BUILD,paint:typeof cloudStatusPaint,merge:typeof cloudMergeMap,save:window.TMS.saveWO===saveWO,signed:signedIn})")
        print(r); print('errors',errs[:8]); await b.close()
asyncio.run(main())
