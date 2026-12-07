import asyncio, json, sys
from base import *
from aaaseed import SEED
async def drag(pg,ev,hsel,label,dx=90):
    h=pg.locator(hsel).first
    if not await h.count(): print(label,'no handle'); return None
    bb=await h.bounding_box()
    if not bb: print(label,'hidden'); return None
    x=bb['x']+bb['width']/2; y=bb['y']+bb['height']/2
    await ev("(()=>{window.__th=null;window.__mut=0;const w=document.querySelector('.mdi-child[data-mdi-key=leaseinv]');if(window.__mo)window.__mo.disconnect();window.__mo=new MutationObserver(m=>{m.forEach(x=>{if(x.type==='childList'&&(x.addedNodes.length||x.removedNodes.length)){window.__mut++;(window.__ml=window.__ml||[]).push((x.target.className||x.target.tagName)+' +'+[...x.addedNodes].map(n=>n.className||n.nodeName).join(','));}})});window.__mo.observe(w,{childList:true,subtree:true});return 1})()")
    await pg.mouse.move(x,y); await pg.mouse.down()
    await ev(f"(()=>{{const e=document.elementFromPoint({x},{y});window.__th=e&&(e.closest('th')||e.parentElement);return !!window.__th}})()")
    errs=[];ts=[]
    for i in range(1,11):
        nx=x+dx*i/10
        t0=await ev("performance.now()")
        await pg.mouse.move(nx,y)
        t1=await ev("new Promise(r=>requestAnimationFrame(()=>r(performance.now())))")
        r=await ev("window.__th?window.__th.getBoundingClientRect().right:null")
        if r is not None: errs.append(round(abs(r-nx),1))
        ts.append(round(t1-t0,1))
    await pg.mouse.up(); await pg.wait_for_timeout(200)
    mu=await ev('JSON.stringify([window.__mut,(window.__ml||[]).slice(-3)])');await ev('window.__ml=[];1')
    print(f"{label}: re-renders during drag {mu}; max distance between header edge and mouse {max(errs) if errs else 'n/a'} px  ({errs}); slowest step {max(ts)} ms")
    return max(errs) if errs else None
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); await clean(pg)
        await ev(SEED())
        await ev("""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,500));return 1})()""")
        if len(sys.argv)>1: await ev('window.__NC=1;1')
        await ev("(()=>{const iv=window.__NC?LI.aaaSrc.INV().find(x=>liIsNC(x.kind)):LI.aaaSrc.INV().find(x=>x.no==='0034531196');setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>LI.openI(iv.id),400);return 1})()"); await pg.wait_for_timeout(1500)
        await ev("(()=>{mdiSetRect(mdiWindows.get('leaseinv'),{left:0,top:0,width:1450,height:520});return 1})()"); await pg.wait_for_timeout(500)
        ths=await ev("JSON.stringify([...document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] table.li-tb thead th')].map(t=>t.innerText.trim()))"); print(ths)
        names=json.loads(ths)
        for i,name in enumerate([n for n in names if n in ('STATUS','NOTES','AMOUNT')]):
            idx=json.loads(ths).index(name)+1
            await drag(pg,ev,f".mdi-child[data-mdi-key=leaseinv] table.li-tb thead th:nth-child({idx}) .li-rz",'Invoices '+name)
            await drag(pg,ev,f".mdi-child[data-mdi-key=leaseinv] table.li-tb thead th:nth-child({idx}) .li-rz",'Invoices '+name+' (shrink)',-60)
        await b.close()
asyncio.run(main())
