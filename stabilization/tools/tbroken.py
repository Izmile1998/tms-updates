import asyncio,json,time
from apop import boot,openm
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await ev("""(()=>{window.__bad=Date.now();(async()=>{const f=new File([new Blob(['not a pdf'])],'broken.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};try{await LI.upGo();window.__badDone=Date.now();}catch(e){window.__badErr=String(e);}})();return 1})()""")
        for i in range(30):
            await pg.wait_for_timeout(1000)
            s=await ev("JSON.stringify({t:Date.now()-window.__bad,busy:!!LI.busy,shade:!!document.querySelector('#v11ConfirmShade:not([hidden])'),ov:[...document.querySelectorAll('.wod-ov,[id$=Shade]:not([hidden])')].filter(e=>e.offsetParent||getComputedStyle(e).display!=='none').map(e=>e.id||e.className).slice(0,4),title:(document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmTitle')||{}).textContent||''})")
            print(s)
            if 'Claude' in s: break
        await b.close()
asyncio.run(main())
