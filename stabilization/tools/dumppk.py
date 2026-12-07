import asyncio,json
from apop import boot
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        r=await ev("JSON.stringify(db.leaseInv.filter(x=>x.lessor==='Penske'))")
        open('/tmp/pk.json','w').write(r); print(len(r)); await b.close()
asyncio.run(main())
