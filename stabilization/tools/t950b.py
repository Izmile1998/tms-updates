import asyncio, json
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,500));return 1})()""")
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>x.no==='0034531196');setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await pg.click(".li-root table.li-tb tbody tr:has(.li-myu) td:first-child >> nth=0"); await pg.wait_for_timeout(300)
        r=await ev("""(()=>{const e=document.querySelector('.li-root table.li-tb tbody tr.li-sel .li-myu');const out=[];for(const sh of document.styleSheets){let rs;try{rs=sh.cssRules}catch(x){continue}for(const r of rs){if(r.selectorText&&r.style&&(r.style.color||r.style.getPropertyValue('-webkit-text-fill-color'))){try{if(e.matches(r.selectorText))out.push(r.selectorText.slice(0,900)+' => '+r.style.color+' '+r.style.getPropertyPriority('color')+' fill:'+r.style.getPropertyValue('-webkit-text-fill-color'))}catch(x){}}}}return out.join('\\n')})()""")
        print(r)
        await b.close()
asyncio.run(main())
