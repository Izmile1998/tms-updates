import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev("setRibbon('fleet')"); await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(800)
        await ev("TMSV33M.view('maintreports','expense')"); await pg.wait_for_timeout(300)
        await ev("TMSV33H.bar('x')"); await pg.wait_for_timeout(600)
        print('CH',await ev("[...document.querySelectorAll('.mdi-child[data-mdi-key=maintreports] .v33-chip')].map(b=>b.textContent).join('|')"), await ev("v31State('maintreports').xbar"))
        await pg.locator('.mdi-child[data-mdi-key=maintreports]').screenshot(path='/tmp/mr2.png')
        print([e for e in errs if 'Failed' not in e and 'unload' not in e][:4]); await b.close()
asyncio.run(main())
