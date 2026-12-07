import asyncio, json
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>liIsNC(x.kind));setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("""(()=>{const d=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');window.__st=[];Object.defineProperty(Element.prototype,'innerHTML',{set(v){if(this.classList&&this.classList.contains('dept-panel')&&this.closest('[data-mdi-key=leaseinv]'))window.__st.push(performance.now().toFixed(0)+' '+new Error().stack.split('\\n').slice(2,9).map(s=>s.trim().replace(/\\(http.*index.html:/,'(').slice(0,80)).join(' < '));d.set.call(this,v);},get(){return d.get.call(this);},configurable:true});return 1})()""")
        W='.mdi-child[data-mdi-key=leaseinv] table.li-tb thead th'
        names=json.loads(await ev(f"JSON.stringify([...document.querySelectorAll('{W}')].map(t=>t.innerText.trim()))"))
        for nm in names[:6]:
            idx=names.index(nm)+1
            h=pg.locator(f"{W}:nth-child({idx}) .li-rz"); bb=await h.bounding_box(); x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
            await pg.mouse.move(x,y); await pg.mouse.down()
            for i in range(1,11): await pg.mouse.move(x+9*i,y)
            await pg.mouse.up(); await pg.wait_for_timeout(250)
            print(nm, json.loads(await ev("JSON.stringify(window.__st.splice(0))")))
        print('\n'.join(json.loads(await ev("JSON.stringify(window.__st)"))))
        await b.close()
asyncio.run(main())
