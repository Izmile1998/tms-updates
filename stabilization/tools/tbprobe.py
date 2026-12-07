import asyncio, json
from apop import boot, closeall
W=[('fleet','aaarep'),('fleet','tollreports'),('hr','drivers'),('fleet','invreports'),('management','mgmt_companies'),('management','mgmt_users'),('management','mgmt_datatools')]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        keys=await ev("JSON.stringify([...document.querySelectorAll('.ribbon-item')].map(x=>x.innerText.trim()))")
        for tab,k in W:
            await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(900)
            r=await ev(f"""(()=>{{const w=mdiWindows.get('{k}');if(!w)return JSON.stringify({{k:'{k}',missing:[...mdiWindows.keys()]}});mdiSetRect(w,{{left:40,top:160,width:300,height:200}});
              const R=w.el.getBoundingClientRect();const cs=[...w.el.querySelectorAll('button,input,select,a')].filter(x=>x.offsetParent&&x.getBoundingClientRect().right>R.right+1);
              const anc=x=>{{const out=[];for(let e=x.parentElement;e&&e!==w.el;e=e.parentElement)out.push((e.className||e.tagName)+'');return out.slice(0,4).join(' < ');}};
              return JSON.stringify({{k:'{k}',minw:Math.round(R.width),hidden:cs.length,anc:[...new Set(cs.map(anc))].slice(0,3)}})}})()""")
            print(r,flush=True); await closeall(pg,ev)
        await b.close()
asyncio.run(main())
