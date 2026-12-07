import asyncio, json
from base import *
from aaaseed import SEED
O='C:/Users/USER/Desktop/PCS/work/shots946/'
W='.mdi-child[data-mdi-key=aaarep]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED())
        up="""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,500));return 1})()"""
        await ev(up)
        print(await ev("JSON.stringify([aaaP().preset,aaaRange()])"))
        await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1200)
        await ev("(()=>{const p=aaaP();p.preset='lastmonth';try{aaaSaveP&&aaaSaveP(p)}catch(e){};return 1})()")
        print(await ev("JSON.stringify(aaaRange())"))
        await ev("(()=>{mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:1580,height:770});TMSV42.set('view','summary');return 1})()"); await pg.wait_for_timeout(900)
        tip=await ev("(()=>{const td=[...document.querySelectorAll('.mdi-child[data-mdi-key=aaarep] td[title]')].find(t=>/substitute/.test(t.title));return td?td.title+' | '+td.innerText:''})()")
        print('SUMMARY TOOLTIP:',tip)
        el=await pg.query_selector(".mdi-child[data-mdi-key=aaarep] td[title*='substitute']")
        if el: await el.hover(); await pg.wait_for_timeout(300)
        await pg.locator(W).screenshot(path=O+'1 AAA Summary - 585512 lease includes substitutes.png')
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(700)
        row=await ev("(()=>{const r=[...document.querySelectorAll('.mdi-child[data-mdi-key=aaarep] .aaa-is')].find(t=>/including substitutes/.test(t.innerText));return r?r.innerText+' || '+r.title:''})()")
        print('DETAILED:',row)
        await pg.locator(W).screenshot(path=O+'2 AAA Detailed - Truck monthly payment including substitutes.png')
        k=await ev("[...aaaRepD.idx.values()].find(e=>e.src==='comb'&&e.cat==='lease'&&e.truck==='585512').key")
        await ev(f"TMSV42.leaseDlg('{k}')"); await pg.wait_for_timeout(700)
        print('BREAKDOWN:\n'+await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-lease]').innerText"))
        await pg.locator('.mdi-child[data-mdi-key=aaa-lease]').screenshot(path=O+'3 Payment breakdown 585512.png')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        # Invoices window with the Penske invoice
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>x.no==='0034531196');setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1200)
        has=await ev("!!document.querySelector('.mdi-child[data-mdi-key=leaseinv]')")
        if has:
            await ev("(()=>{mdiSetRect(mdiWindows.get('leaseinv'),{left:0,top:0,width:1580,height:700});return 1})()"); await pg.wait_for_timeout(600)
            await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path=O+'4 Invoices - billed units with My unit tags.png')
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
asyncio.run(main())
