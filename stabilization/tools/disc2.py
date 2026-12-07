import asyncio, json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1920,1080); await clean(pg)
        r=await ev("""(()=>{const tabs=[...document.querySelectorAll('.express-tab')].map(t=>({tab:t.dataset.tab,label:t.innerText.trim(),vis:!!t.offsetParent}));const out=[];tabs.forEach(t=>{const g=(ribbonDefs[t.tab]||[]).map(g=>({group:g.label,items:g.items.map(i=>String(i[0]).replace(/<br>/g,' '))}));out.push(Object.assign(t,{groups:g}));});return JSON.stringify(out)})()""")
        d=json.loads(r)
        n=0
        for t in d:
            c=sum(len(g['items']) for g in t['groups']);n+=c
            print(t['tab'],t['label'],t['vis'],c,[ (g['group'],g['items']) for g in t['groups']])
        print('total items',n)
        json.dump(d,open('C:/Users/USER/Desktop/PCS/ribbon.json','w'))
        await b.close()
asyncio.run(main())
