import asyncio, json, os
from apop import boot, closeall
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); n0=len(errs)
        info=await ev("JSON.stringify({fleet:db.fleet.length,upcomingNoChain:db.fleet.filter(t=>t.status==='Upcoming'&&!t.chain).length,noChain:db.fleet.filter(t=>!t.chain).length})")
        try: t=await pg.evaluate("async()=>{const t0=performance.now();window.__ev(\"setRibbon('fleet');mdiOpen('chains')\");await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return performance.now()-t0}")
        except Exception as ex: t=-1; errs.append('THROWN: '+str(ex).split('\n')[0][:200])
        await pg.wait_for_timeout(800)
        rows=await ev("(mdiWindows.get('chains')&&mdiWindows.get('chains').el.querySelectorAll('tbody tr').length)||0")
        after=await ev("JSON.stringify({noChain:db.fleet.filter(t=>!t.chain).length})")
        shot=os.environ.get('SHOT')
        if shot: await pg.screenshot(path=shot)
        print(json.dumps({'data':json.loads(info),'open_ms':round(t,1),'rows':rows,'errors':[e for e in errs[n0:] if 'ERR_FAILED' not in e],'after':json.loads(after)}))
        await b.close()
asyncio.run(main())
