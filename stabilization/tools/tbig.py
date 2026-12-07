"""Large-table timing + CPU profile (U-08). Same fixtures as the 1.0.954 audit (aperf.py):
invoice with N toll lines (Ryder Miscellaneous), work order list with N synthetic records.
usage: TMS_URL=... python3 tbig.py <label> [profile]"""
import asyncio, json, os, sys, statistics as st
from playwright.async_api import async_playwright
sys.argv += [''] * 2
from apop import boot, openm, closeall
LABEL = sys.argv[1]; PROF = sys.argv[2] == 'profile'
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tbig_{LABEL}.json'; R = {}
TIMED = """(async(code)=>{const t0=performance.now();window.__ev(code);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return performance.now()-t0})"""
# first frame on screen, then until every row is in (1.0.961 draws in batches; older builds draw all at once)
TIMED2 = """(async(code)=>{const t0=performance.now();window.__ev(code);await new Promise(r=>requestAnimationFrame(r));const t1=performance.now();
 const busy=()=>{try{return window.__ev('typeof V961!=="undefined"&&V961.pending.size>0')}catch(e){return false}};
 while(busy())await new Promise(r=>setTimeout(r,4));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return [t1-t0,performance.now()-t0]})"""
def stats(a): return {'n': len(a), 'median_ms': round(st.median(a), 1), 'best_ms': round(min(a), 1), 'worst_ms': round(max(a), 1), 'all_ms': [round(x, 1) for x in a]}
def put(k, v): R[k] = v; print(k, json.dumps(v)[:300], flush=True); json.dump(R, open(OUT, 'w'), indent=1)
INV = """(()=>{{const L=[];for(let i=0;i<{n};i++)L.push({{unit:String(400000+i%40),type:'Toll',from:'2026-11-0'+(1+i%9),to:'2026-11-0'+(1+i%9),desc:'Toll synthetic '+i,other:10+i%7,tax:0,total:10+i%7,nc:1}});
 db.leaseInv=(db.leaseInv||[]).filter(x=>x.id!=='liPERF');db.leaseInv.unshift({{id:'liPERF',lessor:'Ryder',kind:'Miscellaneous',no:'PERF{n}',date:'2026-11-27',due:'2026-12-27',total:L.reduce((a,l)=>a+l.total,0),lines:L,uploaded:new Date().toISOString(),file:'x.pdf'}});save();return 1}})()"""
WOS = """(()=>{{db.workorders=(db.workorders||[]).filter(w=>!/^PERF-/.test(w.id));for(let i=0;i<{n};i++)db.workorders.push({{id:'PERF-'+i,unit:String(400000+i%300),truck:String(400000+i%300),status:i%3?'Completed':'Open',date:'2026-1'+(i%2)+'-0'+(1+i%9),opened:'2026-11-01',notes:'',po:'',vendor:'Synthetic vendor',lines:[{{code:'L',description:'synthetic',qty:1,rate:50}}],services:[],files:[]}});return 1}})()"""
async def profile(cdp, pg, code):
    await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', {'interval': 200}); await cdp.send('Profiler.start')
    await pg.evaluate(TIMED + "(" + json.dumps(code) + ")")
    prof = (await cdp.send('Profiler.stop'))['profile']; await cdp.send('Profiler.disable')
    nodes = {n['id']: n for n in prof['nodes']}; self_t = {}
    dt = prof['timeDeltas']; samples = prof['samples']
    for i, sid in enumerate(samples):
        n = nodes[sid]; cf = n['callFrame']; k = (cf['functionName'] or '(anon)') + ':' + str(cf['lineNumber'] + 1)
        self_t[k] = self_t.get(k, 0) + (dt[i] if i < len(dt) else 0) / 1000
    return sorted([[k, round(v, 1)] for k, v in self_t.items()], key=lambda x: -x[1])[:15]
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p)
        cdp = await pg.context.new_cdp_session(pg)
        for n in [1000, 5000]:
            await ev(INV.format(n=n)); await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
            tt = [await pg.evaluate(TIMED2 + "(" + json.dumps("LI.lessor='Ryder';LI.openI('liPERF')") + ")") for _ in range(5)]; t = [x[1] for x in tt]
            rows = await ev("mdiWindows.get('leaseinv').el.querySelectorAll('table.li-tb tbody tr').length")
            tot = await ev("(()=>{const el=mdiWindows.get('leaseinv').el;return (el.querySelector('.li-tot,.li-sum,tfoot')||{}).innerText||''})()")
            sc = {'first_frame': stats([x[0] for x in tt]), 'all_rows_in': stats(t), 'rows_in_dom': rows}
            if PROF: sc['profile_top_self_ms'] = await profile(cdp, pg, "LI.lessor='Ryder';LI.openI('liPERF')")
            put(f'invoice_{n}_lines', sc); await closeall(pg, ev)
        await ev("(()=>{db.leaseInv=db.leaseInv.filter(x=>x.id!=='liPERF');save();return 1})()")
        for n in [1000, 5000]:
            await ev(WOS.format(n=n)); t = []
            for _ in range(5):
                t.append(await pg.evaluate(TIMED2 + "(" + json.dumps("setRibbon('fleet');mdiOpen('workorders')") + ")")); await pg.wait_for_timeout(300)
                if _ < 4: await closeall(pg, ev)
            rows = await ev("mdiWindows.get('workorders').el.querySelectorAll('tbody tr').length")
            sc = {'first_frame': stats([x[0] for x in t]), 'all_rows_in': stats([x[1] for x in t]), 'rows_in_dom': rows}
            if PROF:
                await closeall(pg, ev); sc['profile_top_self_ms'] = await profile(cdp, pg, "setRibbon('fleet');mdiOpen('workorders')")
            put(f'work_orders_{n}', sc); await closeall(pg, ev)
        put('page_errors', errs[-10:]); await b.close()
asyncio.run(main())
