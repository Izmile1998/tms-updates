"""Open/close each window N times; DOM nodes and listeners before/after with forced garbage collection."""
import asyncio, json, sys
from apop import boot, closeall
N=int(sys.argv[1]); OUT=sys.argv[2]
MODS=[(m.split(':')[0],m.split(':')[1]) for m in (sys.argv[3] if len(sys.argv)>3 else 'fleet:estimates,fleet:aaarep,fleet:leaseinv,fleet:workorders,fleet:maintreports,fleet:chains,hr:drivers').split(',')]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); cdp=await pg.context.new_cdp_session(pg); await cdp.send('Performance.enable'); await cdp.send('HeapProfiler.enable')
        async def m():
            await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(300); await cdp.send('HeapProfiler.collectGarbage')
            x={i['name']:i['value'] for i in (await cdp.send('Performance.getMetrics'))['metrics']}; return x['Nodes'],x['JSEventListeners'],round(x['JSHeapUsedSize']/1e6,2)
        out={}
        for tab,k in MODS:
            await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(700); await closeall(pg,ev)
            a=await m(); series=[]
            for i in range(N):
                await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(450); await closeall(pg,ev)
                if (i+1)%10==0: series.append((i+1,)+await m())
            z=await m()
            out[k]={'cycles':N,'nodes_before':a[0],'nodes_after':z[0],'nodes_per_cycle':round((z[0]-a[0])/N,1),'listeners_before':a[1],'listeners_after':z[1],'listeners_per_cycle':round((z[1]-a[1])/N,1),'heap_mb_before':a[2],'heap_mb_after':z[2],'every_10':series}
            print(k,json.dumps(out[k]),flush=True)
        out['_page_errors']=errs[-15:]
        json.dump(out,open(OUT,'w'),indent=1)
        await b.close()
asyncio.run(main())
