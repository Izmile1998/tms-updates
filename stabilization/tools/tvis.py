"""Same window, same data, same size: screenshot of every ribbon module in light and dark, for before/after comparison."""
import asyncio, json, sys, os, re
from apop import boot, closeall
LABEL=sys.argv[1]; D=f'C:/Users/USER/Desktop/PCS/up/evidence/visual_{LABEL}/'; os.makedirs(D,exist_ok=True)
rib=json.load(open('C:/Users/USER/Desktop/PCS/ribbon.json'))
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p,1920,1080)
        await pg.add_style_tag(content='*{caret-color:transparent!important}')
        await ev("(()=>{Date.prototype.__n=1;return 1})()")
        for theme in ['light','dark']:
            await ev(f"(()=>{{v14ApplyTheme('{theme}');return 1}})()"); await pg.wait_for_timeout(300)
            for t in rib:
                if not t['vis']: continue
                await ev(f"(()=>{{setRibbon('{t['tab']}');return 1}})()"); await pg.wait_for_timeout(250)
                for g in t['groups']:
                    for ii,label in enumerate(g['items']):
                        before=set(json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")))
                        await ev(f"""(()=>{{const it=[...document.querySelectorAll('.ribbon-item')].find(x=>x.offsetParent&&x.innerText.replace(/\\s+/g,' ').trim()==={json.dumps(label)});it&&it.click();return 1}})()""")
                        await pg.wait_for_timeout(1300)
                        new=[k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k not in before]
                        fn=D+f"{theme}_{t['label']}_{re.sub('[^A-Za-z0-9]+','_',label)}.png"
                        if new:
                            k=new[0]
                            await ev(f"(()=>{{const w=mdiWindows.get({json.dumps(k)});if(w&&!w.maximized)mdiSetRect(w,{{left:40,top:160,width:1400,height:780}});return 1}})()"); await pg.wait_for_timeout(900)
                            r=json.loads(await ev(f"(()=>{{const w=mdiWindows.get({json.dumps(k)});const b=w.el.getBoundingClientRect();return JSON.stringify([b.x,b.y,b.width,b.height])}})()"))
                            await pg.screenshot(path=fn,clip={'x':max(0,r[0]),'y':max(0,r[1]),'width':min(1920-r[0],r[2]),'height':min(1080-r[1],r[3])})
                        else:
                            await pg.screenshot(path=fn)
                        await closeall(pg,ev); await ev("(()=>{document.querySelectorAll('.dd-ov').forEach(o=>o.remove());return 1})()")
        await b.close()
asyncio.run(main())
