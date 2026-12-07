"""Performance measurements of TMS 1.0.954 in this test environment (headless Chrome, local server, no real Supabase).
Every number written here comes from a measurement taken by this script; nothing is estimated."""
import asyncio, json, os, statistics as st, time, platform
from apop import boot, openm, closeall, clean
from playwright.async_api import async_playwright
import tmulti as T
OUT = __import__("os").environ.get("PERF_OUT","C:/Users/USER/Desktop/PCS/audit/perf.json"); R = {}
def put(k, v): R[k] = v; print(k, json.dumps(v)[:400], flush=True); json.dump(R, open(OUT, 'w'), indent=1)
def stats(a): a = [x for x in a if x is not None]; return {'n': len(a), 'median_ms': round(st.median(a), 1), 'worst_ms': round(max(a), 1), 'best_ms': round(min(a), 1), 'all_ms': [round(x, 1) for x in a]} if a else {'n': 0}
TIMED = """(async(code)=>{const t0=performance.now();window.__ev(code);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return performance.now()-t0})"""
async def timed(pg, code): return await pg.evaluate(TIMED + "(" + json.dumps(code) + ")")
async def metrics(cdp):
    m = {x['name']: x['value'] for x in (await cdp.send('Performance.getMetrics'))['metrics']}
    return {k: m.get(k) for k in ['JSHeapUsedSize', 'JSHeapTotalSize', 'Nodes', 'JSEventListeners', 'Documents', 'Frames', 'LayoutCount', 'RecalcStyleCount', 'TaskDuration', 'ScriptDuration', 'LayoutDuration', 'RecalcStyleDuration']}
LT = """(()=>{window.__lt=[];try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({type:'longtask',buffered:false})}catch(e){window.__lt=null}return 1})()"""
MODS = [('fleet', 'workorders'), ('fleet', 'leaseinv'), ('fleet', 'aaarep'), ('fleet', 'maintreports'), ('fleet', 'estimates'), ('lists', 'vendors'), ('lists', 'trucks'), ('hr', 'drivers'), ('safety', 'citations')]
async def main():
    R['environment'] = {'os': platform.platform(), 'cpus': os.cpu_count(), 'ram_gb': round(os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 1e9, 1),
                        'browser': 'Google Chrome headless (Playwright)', 'gpu': 'none (headless, software rendering)', 'app_build': '1.0.954', 'served_from': 'http://localhost:8765 (local static server)',
                        'cloud': 'off for single-user measurements (local login); mock kv_store for network counts', 'note': 'Numbers are for this machine only; a Windows desktop with a GPU will differ.'}
    async with async_playwright() as p:
        # 1. cold start, 5 runs
        nav = []
        for i in range(5):
            b = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
            pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
            async def rt(route):
                u = route.request.url
                if u.startswith('http://localhost'): return await route.continue_()
                await route.abort()
            await pg.route('**/*', rt)
            t0 = time.time(); await pg.goto(__import__('os').environ.get('TMS_URL','http://localhost:8765/index.html'), wait_until='load'); wall = (time.time() - t0) * 1000
            await pg.wait_for_timeout(1500)
            n = await pg.evaluate("(()=>{const e=performance.getEntriesByType('navigation')[0];return {dcl:e.domContentLoadedEventEnd,load:e.loadEventEnd,transfer:e.transferSize,decoded:e.decodedBodySize,fcp:(performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime||null}})()")
            lg = await pg.evaluate("(async()=>{document.getElementById('loginCompany').value='westmore';document.getElementById('loginUser').value='izzy';document.getElementById('loginPassword').value='x';const t0=performance.now();window.__ev('cloudOldLogin({preventDefault(){}})');await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return performance.now()-t0})()")
            n['wall_goto_load_ms'] = round(wall); n['login_to_painted_ms'] = round(lg, 1); nav.append(n); await b.close()
        put('startup', {'runs': nav, 'domcontentloaded': stats([x['dcl'] for x in nav]), 'load': stats([x['load'] for x in nav]), 'first_contentful_paint': stats([x['fcp'] for x in nav]),
                        'login_click_to_main_screen_painted (local login, no cloud)': stats([x['login_to_painted_ms'] for x in nav]), 'html_bytes': nav[0]['decoded']})
        # 2. app with test data
        b, pg, ev, errs = await boot(p)
        cdp = await pg.context.new_cdp_session(pg); await cdp.send('Performance.enable')
        await pg.evaluate(LT)
        put('memory_after_login_with_test_data', await metrics(cdp))
        # tab switching
        tabs = ['home', 'lists', 'accounting', 'fleet', 'safety', 'hr', 'training', 'live', 'management']
        ts = {t: [] for t in tabs}
        for r in range(5):
            for t in tabs: ts[t].append(await timed(pg, f"setRibbon('{t}')"))
        put('tab_switch', {t: stats(v) for t, v in ts.items()} | {'all_tabs': stats(sum(ts.values(), []))})
        # module open/close x5
        mo = {}
        for tab, k in MODS:
            o, c = [], []
            for r in range(5):
                o.append(await timed(pg, f"setRibbon('{tab}');mdiOpen('{k}')")); await pg.wait_for_timeout(500)
                c.append(await timed(pg, f"(()=>{{const w=mdiWindows.get('{k}');w&&w.el.querySelector('.mdi-title-actions button[data-action=close]').click();document.querySelectorAll('#v11ConfirmShade:not([hidden]) #v11ConfirmYes').forEach(b=>b.click())}})()")); await pg.wait_for_timeout(300)
            mo[k] = {'open': stats(o), 'close': stats(c)}
        put('module_open_close_5_runs', mo)
        # memory after opening all, then closing all
        for tab, k in MODS: await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(400)
        await pg.wait_for_timeout(1500); m_open = await metrics(cdp)
        await closeall(pg, ev); await pg.wait_for_timeout(1500)
        await cdp.send('HeapProfiler.enable'); await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(500)
        put('memory_9_modules_open', m_open); put('memory_after_closing_all_and_gc', await metrics(cdp))
        # repeated open/close cycles: memory growth
        g = []
        for cyc in range(4):
            for _ in range(5):
                for tab, k in MODS[:4]:
                    await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(150)
                await closeall(pg, ev)
            await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(400)
            mm = await metrics(cdp); g.append({'cycle': (cyc + 1) * 5, 'heap_mb': round(mm['JSHeapUsedSize'] / 1e6, 2), 'nodes': mm['Nodes'], 'listeners': mm['JSEventListeners']})
        put('memory_growth_open_close_4_modules_x20', g)
        # idle CPU: nothing open, 30 s; then with Invoices + Work Orders + AAA open, 30 s
        async def idle(label):
            await pg.evaluate("window.__lt&&(window.__lt.length=0)")
            a = await metrics(cdp); await pg.wait_for_timeout(30000); z = await metrics(cdp)
            lt = await pg.evaluate("window.__lt")
            put('idle_30s_' + label, {'cpu_busy_pct_of_one_core': round((z['TaskDuration'] - a['TaskDuration']) / 30 * 100, 2), 'script_s': round(z['ScriptDuration'] - a['ScriptDuration'], 3),
                                      'layouts': z['LayoutCount'] - a['LayoutCount'], 'style_recalcs': z['RecalcStyleCount'] - a['RecalcStyleCount'], 'long_tasks_over_50ms': len(lt) if lt is not None else 'not supported', 'long_tasks': (lt or [])[:20]})
        await idle('no_windows_open')
        for tab, k in [('fleet', 'leaseinv'), ('fleet', 'workorders'), ('fleet', 'aaarep')]: await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(600)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(800)
        await idle('invoices_workorders_aaa_open')
        await closeall(pg, ev)
        # window drag + resize frame timing
        await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(800)
        FR = "(()=>{window.__fr=[];let l=performance.now();const f=t=>{window.__fr.push(t-l);l=t;if(window.__frOn)requestAnimationFrame(f)};window.__frOn=1;requestAnimationFrame(f);return 1})()"
        async def frames(label, path):
            await pg.evaluate("window.__lt&&(window.__lt.length=0)"); await pg.evaluate(FR)
            await pg.mouse.move(*path[0]); await pg.mouse.down()
            for x, y in path[1:]: await pg.mouse.move(x, y); await pg.wait_for_timeout(16)
            await pg.mouse.up(); await pg.evaluate("window.__frOn=0"); await pg.wait_for_timeout(100)
            fr = (await pg.evaluate("window.__fr"))[2:]; lt = await pg.evaluate("window.__lt")
            put('frames_' + label, {'frames': len(fr), 'median_frame_ms': round(st.median(fr), 1), 'p95_frame_ms': round(sorted(fr)[int(len(fr) * .95) - 1], 1), 'worst_frame_ms': round(max(fr), 1),
                                    'frames_over_33ms': sum(1 for x in fr if x > 33.4), 'long_tasks': len(lt or [])})
        tb = json.loads(await ev("(()=>{const b=mdiWindows.get('leaseinv').el.querySelector('.mdi-titlebar,.mdi-title').getBoundingClientRect();return JSON.stringify([b.x+200,b.y+b.height/2])})()"))
        await frames('drag_invoices_window_60_steps', [(tb[0] + i * 8, tb[1] + i * 3) for i in range(60)])
        gr = json.loads(await ev("(()=>{const r=mdiWindows.get('leaseinv').el.getBoundingClientRect();return JSON.stringify([r.right-4,r.bottom-4])})()"))
        await frames('resize_invoices_window_60_steps', [(gr[0] - i * 9, gr[1] - i * 4) for i in range(60)])
        th = json.loads(await ev("(()=>{const h=mdiWindows.get('leaseinv').el.querySelector('table.li-tb thead th:nth-child(3)');const r=h.getBoundingClientRect();return JSON.stringify([r.right-2,r.y+r.height/2])})()"))
        await frames('column_resize_invoices_desc_40_steps', [(th[0] + i * 4, th[1]) for i in range(40)])
        await closeall(pg, ev)
        # scaling: invoice with N lines; work orders list with N records
        sc = {}
        for n in [10, 100, 1000]:
            await ev(f"""(()=>{{const L=[];for(let i=0;i<{n};i++)L.push({{unit:String(400000+i%40),type:'Toll',from:'2026-11-0'+(1+i%9),to:'2026-11-0'+(1+i%9),desc:'Toll synthetic '+i,other:10+i%7,tax:0,total:10+i%7,nc:1}});
              db.leaseInv=(db.leaseInv||[]).filter(x=>x.id!=='liPERF');db.leaseInv.unshift({{id:'liPERF',lessor:'Ryder',kind:'Miscellaneous',no:'PERF{n}',date:'2026-11-27',due:'2026-12-27',total:L.reduce((a,l)=>a+l.total,0),lines:L,uploaded:new Date().toISOString(),file:'x.pdf'}});save();return 1}})()""")
            await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
            t = [await timed(pg, "LI.lessor='Ryder';LI.openI('liPERF')") for _ in range(3)]
            await pg.evaluate(FR); await pg.wait_for_timeout(50)
            sel = await timed(pg, "(()=>{const r=mdiWindows.get('leaseinv').el.querySelectorAll('table.li-tb tbody tr')[1];r&&r.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));r&&r.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}));r&&r.click()})()")
            sc[f'invoice_{n}_lines'] = {'open_invoice': stats(t), 'select_row_ms': round(sel, 1), 'rows_in_dom': await ev("mdiWindows.get('leaseinv').el.querySelectorAll('table.li-tb tbody tr').length")}
            await closeall(pg, ev)
        await ev("(()=>{db.leaseInv=db.leaseInv.filter(x=>x.id!=='liPERF');save();return 1})()")
        base = await ev("(db.workorders||[]).length")
        for n in [100, 1000, 5000]:
            await ev(f"""(()=>{{db.workorders=(db.workorders||[]).filter(w=>!/^PERF-/.test(w.id));for(let i=0;i<{n};i++)db.workorders.push({{id:'PERF-'+i,unit:String(400000+i%300),truck:String(400000+i%300),status:i%3?'Completed':'Open',date:'2026-1'+(i%2)+'-0'+(1+i%9),opened:'2026-11-01',notes:'',po:'',vendor:'Synthetic vendor',lines:[{{code:'L',description:'synthetic',qty:1,rate:50}}],services:[],files:[]}});return 1}})()""")
            t = []
            for _ in range(3):
                t.append(await timed(pg, "setRibbon('fleet');mdiOpen('workorders')")); await pg.wait_for_timeout(300); await closeall(pg, ev)
            sc[f'work_orders_list_{n}_synthetic_plus_{base}_test'] = {'open_window': stats(t)}
            put('scaling', sc)
        await ev("(()=>{db.workorders=db.workorders.filter(w=>!/^PERF-/.test(w.id));return 1})()")
        put('timers', {'setInterval_running': await ev("(()=>{const id=setTimeout(()=>{},0);clearTimeout(id);return id})()"), 'note': 'highest timer id at this point (rough count of timers created since load); static list of setInterval calls is in 08_Performance/TIMERS.csv'})
        put('page_errors_during_perf', errs[-20:])
        await b.close()
        # network: requests to the cloud stand-in while idle, signed in with cloud on (mock)
        T.cfg(reset=1, delay=0, echo_delay=0, lose_next=0, fail_all=0)
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A', 'izzy', 'uid-a', admin=True).start(br)
        q = []; A.pg.on('request', lambda r: q.append((time.time(), r.url)) if r.url.startswith('http://localhost:8766/q') else None)
        await A.ev("(()=>{[...mdiWindows.values()].forEach(w=>{try{w.el.querySelector('.mdi-title-actions button[data-action=close]').click()}catch(e){}});return 1})()")
        await A.pg.wait_for_timeout(2000); q.clear(); t0 = time.time()
        await A.pg.wait_for_timeout(100000)
        idle_q = len(q); q.clear()
        await A.ev("(()=>{setRibbon('fleet');mdiOpen('workorders');return 1})()"); await A.pg.wait_for_timeout(3000); open_q = len(q); q.clear()
        await A.ev("(()=>{db.workorders.push({id:'NET-1',unit:'1',truck:'1',status:'Open',date:'2026-12-05',lines:[],services:[],files:[]});save();return 1})()"); await A.pg.wait_for_timeout(3000)
        put('network_cloud_mock', {'queries_in_100s_idle_signed_in': idle_q, 'queries_opening_work_orders': open_q, 'queries_for_one_saved_change': len(q),
                                   'note': 'Counts calls to the kv_store stand-in (each = one Supabase REST call in production). Realtime traffic is not counted (the stand-in polls instead of a websocket).'})
        await br.close()
asyncio.run(main())
