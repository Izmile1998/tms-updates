"""Stage D: large tables, measured in the page (performance.now), local test copy with test data.
Work Orders with 5,000 records and an invoice with 1,000 lines: time to build the list, time to put it on screen (incl. layout),
time of a redraw while scrolled (as after a sync), rows in the page, DOM nodes, JS heap; scrolling to the end; sort; filter; print.
usage: TMS_URL=... python3 tDtables.py <label>"""
import asyncio, json, sys, statistics as st
from playwright.async_api import async_playwright
from apop import boot, openm, closeall
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tDtables_{LABEL}.json'; RES = {}
WO = """(()=>{db.workorders=(db.workorders||[]).filter(w=>!/^PERF-/.test(w.id));for(let i=0;i<5000;i++)db.workorders.push({id:'PERF-'+String(i).padStart(4,'0'),unit:String(400000+i%300),truck:String(400000+i%300),status:i%3?'Completed':'Open',date:'2026-1'+(i%2)+'-0'+(1+i%9),opened:'2026-1'+(i%2)+'-0'+(1+i%9),vendor:'Synthetic vendor '+(i%17),problem:'Synthetic problem '+i,lines:[{code:'X',description:'Part',qty:1,rate:50}]});return db.workorders.length})()"""
from t961 import INV
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p); cdp = await pg.context.new_cdp_session(pg); await cdp.send('Performance.enable'); await cdp.send('HeapProfiler.enable')
        async def mem():
            for _ in range(2): await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(200)
            x = {i['name']: i['value'] for i in (await cdp.send('Performance.getMetrics'))['metrics']}; return {'nodes': int(x['Nodes']), 'heap_mb': round(x['JSHeapUsedSize'] / 1e6, 2)}
        m0 = await mem()
        await ev(WO); await ev("(()=>{v8WOFilter='All';return 1})()")
        PANE = "mdiWindows.get('workorders').pane"
        ROWS = f"{PANE}.querySelectorAll('tbody tr[data-wo]').length"
        # open: time until the window shows rows (synchronous part incl. layout), then rows after 1.5 s
        t = json.loads(await ev("JSON.stringify((()=>{setRibbon('fleet');const t0=performance.now();mdiOpen('workorders');const w=mdiWindows.get('workorders');w.el.offsetHeight;return {open_ms:Math.round(performance.now()-t0),rows:w.pane.querySelectorAll('tbody tr[data-wo]').length}})())"))
        await pg.wait_for_timeout(1500); await ev("(()=>{const x=mdiWindows.get('workorders');mdiSetRect(x,{left:60,top:170,width:1400,height:760});return 1})()"); await pg.wait_for_timeout(300)
        t['rows_after_1.5s'] = await ev(ROWS); t.update({'after_open_' + k: v for k, v in (await mem()).items()})
        gen = []; red = []; reds = []
        for i in range(5):
            gen.append(await ev("(()=>{module='workorders';const t0=performance.now();workorders();return Math.round(performance.now()-t0)})()"))
            red.append(await ev(f"(()=>{{module='workorders';const t0=performance.now();render();{PANE}.offsetHeight;return Math.round(performance.now()-t0)}})()")); await pg.wait_for_timeout(800)
        SC = f"(()=>{{const t={PANE}.querySelector('tbody');let n=t.parentElement;while(n&&n.scrollHeight<=n.clientHeight+2)n=n.parentElement;return n}})()"
        await ev(f"(()=>{{const n={SC};n.scrollTop=n.scrollHeight;return 1}})()"); await pg.wait_for_timeout(500)
        for i in range(5):
            reds.append(await ev(f"(()=>{{module='workorders';const t0=performance.now();render();{PANE}.offsetHeight;return Math.round(performance.now()-t0)}})()")); await pg.wait_for_timeout(500)
        last = await ev(f"(()=>{{const n={SC};const r=n.getBoundingClientRect();const rows=[...{PANE}.querySelectorAll('tbody tr[data-wo]')].filter(x=>{{const b=x.getBoundingClientRect();return b.bottom>r.top&&b.top<r.bottom}});return rows.length?rows[rows.length-1].dataset.wo:''}})()")
        t.update({'build_list_ms': {'median': st.median(gen), 'all': gen}, 'redraw_at_top_ms': {'median': st.median(red), 'all': red},
                  'redraw_scrolled_to_end_ms': {'median': st.median(reds), 'all': reds}, 'last_visible_row_at_end': last,
                  'rows_in_page': await ev(ROWS), 'records': await ev("v9WOEntries().length")})
        pr = await ev(f"(()=>{{window.dispatchEvent(new Event('beforeprint'));return {ROWS}}})()"); await ev("(()=>{window.dispatchEvent(new Event('afterprint'));return 1})()")
        t['rows_when_printing'] = pr
        RES['workorders_5000'] = t; print('WO', json.dumps(t), flush=True)
        await closeall(pg, ev); await ev("(()=>{db.workorders=db.workorders.filter(w=>!/^PERF-/.test(w.id));return 1})()")
        # invoice 1,000 lines
        await ev(INV); await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
        IR = "mdiWindows.get('leaseinv').el.querySelectorAll('.li-sc tbody tr[data-k]').length"
        o = []; rs = []
        for i in range(3):
            o.append(await ev("(()=>{LI.lessor='Ryder';const t0=performance.now();LI.openI('liPERF');mdiWindows.get('leaseinv').el.offsetHeight;return Math.round(performance.now()-t0)})()")); await pg.wait_for_timeout(800)
        await ev("(()=>{const sc=mdiWindows.get('leaseinv').el.querySelector('.li-sc');sc.scrollTop=sc.scrollHeight;return 1})()"); await pg.wait_for_timeout(300)
        for i in range(5):
            rs.append(await ev("(()=>{module='leaseinv';const t0=performance.now();render();mdiWindows.get('leaseinv').el.offsetHeight;return Math.round(performance.now()-t0)})()")); await pg.wait_for_timeout(500)
        RES['invoice_1000'] = {'open_ms': {'median': st.median(o), 'all': o}, 'redraw_scrolled_ms': {'median': st.median(rs), 'all': rs}, 'rows_in_page': await ev(IR), **(await mem())}
        print('INV', json.dumps(RES['invoice_1000']), flush=True)
        await closeall(pg, ev); RES['baseline_mem'] = m0
        RES['page_errors'] = [e for e in errs if 'ERR_FAILED' not in e and 'penske' not in e and '404' not in e][-8:]
        json.dump(RES, open(OUT, 'w'), indent=1); await b.close()
if __name__=="__main__": asyncio.run(main())
