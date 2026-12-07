import asyncio, json
from base import *
from aaaseed import SEED
from invmin import MK
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev(MK)
        await ev("""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,500));return 1})()""")
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>x.no==='0034531196');setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='Penske';LI.openI(iv.id)},400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:5,top:5,width:300,height:200});return 1})()"); await pg.wait_for_timeout(500)
        print('Penske invoice minimum',await ev("JSON.stringify([mdiWindows.get('leaseinv').el.offsetWidth,LI.minW,[...document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] table.li-tb thead th')].length])"))
        # re-render count while resizing
        await ev("""(()=>{window.__n=0;const d=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');Object.defineProperty(Element.prototype,'innerHTML',{set(v){if(this.classList&&this.classList.contains('dept-panel'))window.__n++;d.set.call(this,v);},get(){return d.get.call(this)},configurable:true});return 1})()""")
        for wd in range(900,1500,20):
            await ev(f"(()=>{{mdiSetRect(mdiWindows.get('leaseinv'),{{left:5,top:5,width:{wd},height:500}});return 1}})()"); await pg.wait_for_timeout(30)
        await pg.wait_for_timeout(300)
        print('full redraws during 30 resizes:',await ev('window.__n'))
        await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path='C:/Users/USER/Desktop/PCS/work/shots953/4 Penske invoice.png')
        await b.close()
asyncio.run(main())
