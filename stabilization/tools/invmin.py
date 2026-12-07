import asyncio, json, sys
from base import *
from aaaseed import SEED
O='C:/Users/USER/Desktop/PCS/work/shots953/'
TAG=sys.argv[1] if len(sys.argv)>1 else 'before'
MK="""(()=>{const L=[];const d=['RATL -A- 094614 - CITATION# VID.8875512 - RED LIGHT CAMERA VIOLATION ADMINISTRATIVE FEE','RATL -A- 094614 - CITATION# VID.8875512 - LATE PAYMENT PENALTY'];
 L.push({unit:'785036',type:'Misc',from:'2026-11-24',to:'2026-11-24',desc:d[0],other:190,tax:0,total:190,nc:1});
 L.push({unit:'785036',type:'Misc',from:'2026-11-24',to:'2026-11-24',desc:d[1],other:70,tax:0,total:70,nc:1});
 for(let i=0;i<12;i++)L.push({unit:i%5?'404814':'207410',type:'Toll',from:'2026-11-2'+(i%9),to:'2026-11-2'+(i%9),time:(i%12+1)+':0'+(i%6)+' PM',desc:'Toll TX',other:14.37,tax:i===3?1.15:0,total:14.37+(i===3?1.15:0),nc:1});
 const iv={id:'liRYD1',lessor:'Ryder',kind:'Miscellaneous',no:'1239873',date:'2026-11-27',due:'2026-12-27',total:Math.round(L.reduce((a,l)=>a+l.total,0)*100)/100,lines:L,uploaded:new Date().toISOString(),file:'ryder.pdf'};
 db.leaseInv=(db.leaseInv||[]).filter(x=>x.id!=='liRYD1');db.leaseInv.unshift(iv);save();LI.hid=LI.hid||{};LI.hid.inv=Object.assign({},LI.hid.inv,{ref:1,chk:1});return 1})()"""
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev(MK)
        await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');setTimeout(()=>{LI.lessor='Ryder';LI.openI('liRYD1')},400);return 1})()"); await pg.wait_for_timeout(1500)
        for nm,wd,ht in [('min',200,200),('mid',900,480),('max',1580,880)]:
            await ev(f"(()=>{{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{{left:10,top:10,width:{wd},height:{ht}}});return 1}})()"); await pg.wait_for_timeout(700)
            info=json.loads(await ev("""(()=>{const w=mdiWindows.get('leaseinv'),p=w.pane,sc=p.querySelector('.li-sc'),tb=p.querySelector('table.li-tb');const ths=[...tb.tHead.rows[0].cells];
              const cut=[...tb.tBodies[0].rows].flatMap(r=>[...r.cells].map((c,i)=>c.scrollWidth>c.clientWidth+1&&!c.classList.contains('li-dsc')?ths[i].innerText:null)).filter(Boolean);
              const top=p.querySelector('.li-top'),ft=p.querySelector('.li-foot,.li-ft,.li-bot');
              return JSON.stringify({win:[w.el.offsetWidth,w.el.offsetHeight],hscroll:sc.scrollWidth>sc.clientWidth+1,cols:ths.map(t=>t.innerText+':'+Math.round(t.getBoundingClientRect().width)),cut:[...new Set(cut)],topH:top.offsetHeight})})()"""))
            print(nm,info)
            await pg.locator('.mdi-child[data-mdi-key=leaseinv]').screenshot(path=O+f'{TAG} {nm}.png')
        await b.close()
if __name__=="__main__": asyncio.run(main())
