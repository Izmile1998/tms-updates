"""Open/close timing, 20 runs per window, for one build (same method as aperf: call -> two painted frames)."""
import asyncio, json, sys, statistics as st
from apop import boot, closeall
OUT=sys.argv[1]
T="""(async(code)=>{const t0=performance.now();window.__ev(code);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return performance.now()-t0})"""
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); res={}
        for tab,k in [('fleet','workorders'),('fleet','estimates'),('fleet','leaseinv'),('fleet','aaarep'),('hr','drivers')]:
            xs=[]
            for i in range(22):
                xs.append(await pg.evaluate(T+"("+json.dumps(f"setRibbon('{tab}');mdiOpen('{k}')")+")")); await pg.wait_for_timeout(500); await closeall(pg,ev); await pg.wait_for_timeout(250)
            xs=xs[2:]; xs.sort()
            res[k]={'n':len(xs),'median_ms':round(st.median(xs),1),'p95_ms':round(xs[int(len(xs)*0.95)-1],1),'min_ms':round(xs[0],1)}
            print(k,res[k],flush=True)
        json.dump(res,open(OUT,'w'),indent=1); await b.close()
asyncio.run(main())
