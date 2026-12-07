import asyncio, sys, time, json
import t964 as X
from playwright.async_api import async_playwright
URL = sys.argv[1]; LIM = int(sys.argv[2])
def say(*a): print(time.strftime('%X'), *a, flush=True)
async def main():
    async with async_playwright() as p:
        X.br = br = await p.chromium.launch(executable_path=X.CHROME, headless=True)
        X.seed(n_wo=3); ctx = await X.newctx(br); say('junk', await X.fill_junk(ctx, leave=0))
        pc = await X.start(br, ctx, URL); say('signed in', await X.ev(pc, "return APP_BUILD"))
        cdp = await ctx.new_cdp_session(pc.pg)
        async def heap(): h = await cdp.send('Runtime.getHeapUsage'); return round(h['usedSize'] / 1048576, 1)
        say('heap', await heap())
        LB = "lim=>{const t0=performance.now();let v='',n=0,err='';for(let k=0;k<400&&performance.now()-t0<lim;k++){v+='y'.repeat(65536);try{localStorage.setItem('__grow',v);n++}catch(e){err=e.name;break}}return {accepted:n,len:v.length,err,ms:Math.round(performance.now()-t0)}}"
        say('loop B', await asyncio.wait_for(pc.pg.evaluate(LB, LIM), 60)); say('heap', await heap())
        LA = "lim=>{const t0=performance.now();let i=0,threw=0;const big='x'.repeat(1<<20);for(;performance.now()-t0<lim;i++){try{localStorage.setItem('__run'+i,big)}catch(e){threw++;break}}return {writes:i,threw,ms:Math.round(performance.now()-t0),overKeys:V964.over.size}}"
        say('loop A', await asyncio.wait_for(pc.pg.evaluate(LA, LIM), 60)); say('heap', await heap())
        for k in range(4):
            await asyncio.sleep(5)
            try: say('after', 5 * (k + 1), 's heap', await asyncio.wait_for(heap(), 20), 'ev ok', await asyncio.wait_for(X.ev(pc, "return 1"), 20))
            except Exception as e: say('page not answering', type(e).__name__)
        await br.close()
asyncio.run(main())
