import asyncio, json
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,500));return 1})()""")
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>x.no==='0034531196');setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{mdiSetRect(mdiWindows.get('leaseinv'),{left:0,top:0,width:1450,height:520});return 1})()"); await pg.wait_for_timeout(500)
        for u in ['265318','588295']:
            await pg.click(f".li-root table.li-tb tbody tr:has(.li-myu) td:first-child >> nth={0 if u=='265318' else 2}"); await pg.wait_for_timeout(300)
            r=await ev("JSON.stringify([...document.querySelectorAll('.li-root table.li-tb tbody tr.li-sel .li-myu, .li-root table.li-tb tbody tr.v114-ms .li-myu, .li-root table.li-tb tbody tr.li-sel .li-st')].map(e=>{const c=getComputedStyle(e);return [e.textContent,c.color,c.backgroundColor]}))")
            print(u,r)
        await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path='C:/Users/USER/Desktop/PCS/work/shots950/Selected row tags.png')
        await b.close()
asyncio.run(main())
