import asyncio, json
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("setRibbon('fleet');mdiOpen('maintreports')"); await pg.wait_for_timeout(1500)
        await ev("(()=>{const c=document.querySelectorAll('#v33eTbl col')[2];c.style.width='30px';return 1})()"); await pg.wait_for_timeout(200)
        h=pg.locator('#v33eTbl thead th:nth-child(3) .rz'); bb=await h.bounding_box()
        w0=await ev("document.querySelector('#v33eTbl thead th:nth-child(3)').getBoundingClientRect().width")
        await pg.mouse.dblclick(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(400)
        w1=await ev("document.querySelector('#v33eTbl thead th:nth-child(3)').getBoundingClientRect().width")
        cut=await ev("[...document.querySelectorAll('#v33eTbl tbody tr')].map(r=>r.cells[2]).filter(c=>c&&c.scrollWidth>c.clientWidth+1).length")
        print('Maintenance Reports column 3:',round(w0),'→',round(w1),'cells cut off:',cut)
        await b.close()
asyncio.run(main())
