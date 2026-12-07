"""Open every ribbon module (light) and collect JavaScript errors."""
import asyncio, json, sys
from apop import boot, closeall
rib=json.load(open('C:/Users/USER/Desktop/PCS/ribbon.json'))
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); res={}
        for t in rib:
            if not t['vis']: continue
            await ev(f"(()=>{{setRibbon('{t['tab']}');return 1}})()"); await pg.wait_for_timeout(200)
            for g in t['groups']:
                for label in g['items']:
                    n=len(errs)
                    await ev(f"""(()=>{{const it=[...document.querySelectorAll('.ribbon-item')].find(x=>x.offsetParent&&x.innerText.replace(/\\s+/g,' ').trim()==={json.dumps(label)});it&&it.click();return 1}})()""")
                    await pg.wait_for_timeout(900)
                    e=[x for x in errs[n:] if 'ERR_FAILED' not in x and 'Permissions policy' not in x and 'net::' not in x]
                    if e: res[t['label']+'/'+label]=e[:3]
                    await closeall(pg,ev); await ev("(()=>{document.querySelectorAll('.dd-ov').forEach(o=>o.remove());return 1})()")
        print(json.dumps(res,indent=0)); json.dump(res,open(sys.argv[1],'w'),indent=1); await b.close()
asyncio.run(main())
