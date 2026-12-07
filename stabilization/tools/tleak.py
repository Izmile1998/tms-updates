"""Which windows leave DOM nodes / event listeners behind after closing (CDP metrics after forced GC)."""
import asyncio, json
from apop import boot, closeall
MODS=[('fleet','leaseinv'),('fleet','aaarep'),('fleet','maintreports'),('fleet','workorders'),('fleet','estimates'),('lists','vendors'),('hr','drivers'),('safety','citations'),('fleet','fleetdb')]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); cdp=await pg.context.new_cdp_session(pg); await cdp.send('Performance.enable'); await cdp.send('HeapProfiler.enable')
        async def m():
            await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(300)
            x={i['name']:i['value'] for i in (await cdp.send('Performance.getMetrics'))['metrics']}; return x['Nodes'],x['JSEventListeners'],round(x['JSHeapUsedSize']/1e6,2)
        out={}
        for tab,k in MODS:
            await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(700); await closeall(pg,ev)
            a=await m()
            for i in range(10):
                await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(500); await closeall(pg,ev)
            z=await m()
            out[k]={'nodes_before':a[0],'nodes_after_10_cycles':z[0],'nodes_per_cycle':round((z[0]-a[0])/10,1),'listeners_before':a[1],'listeners_after':z[1],'listeners_per_cycle':round((z[1]-a[1])/10,1),'heap_mb_before':a[2],'heap_mb_after':z[2]}
            print(k,out[k],flush=True)
        json.dump(out,open('C:/Users/USER/Desktop/PCS/audit/leak.json','w'),indent=1)
        await b.close()
asyncio.run(main())
