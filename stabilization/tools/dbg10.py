import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev("setRibbon('fleet')"); await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(700)
        await ev("TMSV33M.view('maintreports','expense')"); await pg.wait_for_timeout(300)
        print(await ev("[...document.querySelectorAll('.mdi-child[data-mdi-key=maintreports] .v33tl button, .mdi-child[data-mdi-key=maintreports] .v33tl [onclick]')].map(b=>(b.title||b.textContent.trim())+' => '+b.getAttribute('onclick')).join('\\n')"))
        print(await ev("(()=>{const t=document.querySelector('.mdi-child[data-mdi-key=maintreports] .v33tl');return t?t.className+' / '+t.parentElement.className:'none'})()"))
        await b.close()
asyncio.run(main())
