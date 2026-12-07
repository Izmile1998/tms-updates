import asyncio, json
from base import *
from aaaseed import SEED
from invmin import MK
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev(MK)
        await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='All';LI.openI('liRYD1')},400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{mdiSetRect(mdiWindows.get('leaseinv'),{left:20,top:100,width:1350,height:700});return 1})()"); await pg.wait_for_timeout(400)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        gap=lambda: ev("(()=>{const b=document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-ibtn').getBoundingClientRect(),m=document.getElementById('liIM').getBoundingClientRect();return JSON.stringify([Math.round(b.top-m.bottom),Math.round(m.top-b.bottom)])})()")
        g0=json.loads(await gap()); print('open',g0)
        for txt in ['d','df','x','']:
            await pg.fill('#liIM .li-imq',txt); await pg.wait_for_timeout(100)
            g=json.loads(await gap()); em=await ev("(document.querySelector('#liIM .li-ime')||{}).textContent||''")
            ok(f'typing “{txt}”: list stays on its button',any(0<=v<=6 for v in g),(g,em))
        await pg.fill('#liIM .li-imq','df'); await pg.wait_for_timeout(100)
        ok('says when nothing matches','No invoices match' in await ev("(document.querySelector('#liIM .li-ime')||{}).textContent||''"))
        await pg.screenshot(path='C:/Users/USER/Desktop/PCS/work/shots953/5 Typing in invoice search.png',clip={'x':700,'y':500,'width':900,'height':330})
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
