import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p)
        print('signed',await ev("signedIn"),await ev("typeof v9IsAdm==='function'&&v9IsAdm()"))
        await openEst(pg,ev)
        await pg.screenshot(path='C:/Users/USER/Desktop/PCS/tools/b1.png')
        # start an estimate with sample-like data
        await ev("""(()=>{const S=EST.ed.getState();const e=EstimateCore.sampleEstimate();e.templateId=S.templates.find(t=>!t.hidden).id;S.estimates.push(e);S.current=e.id;return 1})()""")
        await pg.click('.est-host [data-g=back]') if False else None
        await ev("EST.ed.render()")
        print(await ev("[EST.ed.mode(), EstimateCore.totals(EST.ed.getState().estimates.slice(-1)[0],EST.ed.getState().settings).grand]"))
        print(errs[:5])
        await b.close()
asyncio.run(main())
