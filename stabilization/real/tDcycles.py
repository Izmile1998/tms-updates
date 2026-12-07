"""Stage D: sign in / sign out / switch company N times in ONE page against the REAL isolated test branch.
Every 10 cycles (after forced garbage collection): JS heap, DOM nodes, event listeners, active intervals, pending timeouts,
realtime channels held by the Supabase client (and whether they are joined), open windows.
usage: python3 tDcycles.py <label> <url> [cycles] [pace_s]"""
import asyncio, json, sys, time
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/real')
import realh as R
from playwright.async_api import async_playwright
LABEL, URL = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 50; PACE = float(sys.argv[4]) if len(sys.argv) > 4 else 12
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tDcycles_{LABEL}.json'
PW = json.load(open('C:/Users/USER/Desktop/PCS/real/env.json'))['pw']
INIT = r"""(()=>{const T={iv:new Set(),to:new Set()};window.__tm=T;const SI=setInterval,CI=clearInterval,ST=setTimeout,CT=clearTimeout;
 window.setInterval=function(f,ms,...a){const id=SI.call(this,f,ms,...a);T.iv.add(id);return id;};
 window.clearInterval=function(id){T.iv.delete(id);return CI.call(this,id);};
 window.setTimeout=function(f,ms,...a){let id;const g=typeof f==='function'?function(){T.to.delete(id);return f.apply(this,arguments);}:f;id=ST.call(this,g,ms,...a);T.to.add(id);return id;};
 window.clearTimeout=function(id){T.to.delete(id);return CT.call(this,id);};})();"""
PROBE = """(()=>{const r={};try{r.signed=!!(cloud.on&&cloud.company&&signedIn);r.company=cloud.company;r.live=cloud.live===true}catch(e){}
 try{const ch=(cloud.sb&&cloud.sb.getChannels)?cloud.sb.getChannels():[];r.channels=ch.length;r.channel_topics=ch.map(c=>c.topic+':'+c.state);}catch(e){r.channels=-1}
 try{r.wochan=!!cloud.wochan;r.chan=!!cloud.chan}catch(e){}
 r.intervals=window.__tm.iv.size;r.timeouts=window.__tm.to.size;r.windows=(typeof mdiWindows!=='undefined')?mdiWindows.size:-1;return r})()"""
async def main():
    async with async_playwright() as p:
        br = await R.browser(p); ctx = await br.new_context(viewport={'width': 1500, 'height': 900}); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); errs = []; alerts = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('dialog', lambda d: (alerts.append(d.message[:150]), asyncio.ensure_future(d.dismiss())))
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Performance.enable'); await cdp.send('HeapProfiler.enable')
        ev = lambda c: pg.evaluate("c=>window.__ev(c)", c)
        async def metrics():
            for _ in range(2): await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(300)
            x = {i['name']: i['value'] for i in (await cdp.send('Performance.getMetrics'))['metrics']}
            return {'heap_mb': round(x['JSHeapUsedSize'] / 1e6, 2), 'nodes': int(x['Nodes']), 'listeners': int(x['JSEventListeners'])}
        await pg.goto(URL, wait_until='domcontentloaded'); await pg.wait_for_selector('#loginUser', state='attached', timeout=30000); await pg.wait_for_timeout(2500)
        async def signin(co):
            await pg.evaluate("""([co,em,pw])=>{document.getElementById('loginCompany').value=co;document.getElementById('loginUser').value=em;document.getElementById('loginPassword').value=pw;window.__ev("login({preventDefault(){}})");}""", [co, 'izzy@pcs.test', PW])
            t = time.time()
            while time.time() - t < 40:
                r = await ev(PROBE)
                if r.get('signed') and r.get('live'): return round((time.time() - t) * 1000)
                await pg.wait_for_timeout(250)
            return None
        async def signout():
            await ev("(()=>{logout();return 1})()")
            for _ in range(40):
                if not await ev("(()=>{try{return signedIn}catch(e){return false}})()"): break
                await pg.wait_for_timeout(250)
            await pg.wait_for_timeout(1500)
        series = []; fails = []
        ms = await signin('westmore'); await pg.add_style_tag(content='#wnOv,#v94ConnOverlay{display:none!important}'); await pg.wait_for_timeout(4000)
        base = {**await metrics(), **await ev(PROBE), 'cycle': 0, 'signin_ms': ms}; series.append(base); print(json.dumps(base), flush=True)
        after_out = []
        for i in range(1, N + 1):
            t0 = time.time()
            await signout(); po = await ev(PROBE)
            if i % 10 == 0 or i == 1: after_out.append({'cycle': i, **{k: po.get(k) for k in ('channels', 'channel_topics', 'chan', 'wochan', 'intervals', 'timeouts', 'windows')}})
            co = 'straight2it' if i % 2 else 'westmore'
            ms = await signin(co)
            if ms is None: fails.append(i)
            await pg.wait_for_timeout(2000)
            if i % 10 == 0:
                m = {**await metrics(), **await ev(PROBE), 'cycle': i, 'signin_ms': ms}; series.append(m); print(json.dumps(m), flush=True)
            rest = PACE - (time.time() - t0)
            if rest > 0: await pg.wait_for_timeout(int(rest * 1000))
        last = series[-1]
        out = {'build_url': URL.split('/')[-1], 'database': 'real isolated test branch', 'cycles': N, 'companies': ['westmore', 'straight2it'],
               'sign_in_failures': fails, 'series_every_10': series, 'right_after_sign_out': after_out,
               'growth': {k: round(last[k] - base[k], 2) for k in ('heap_mb', 'nodes', 'listeners', 'intervals', 'timeouts', 'channels')},
               'alerts': alerts[-10:], 'page_errors': errs[-10:]}
        json.dump(out, open(OUT, 'w'), indent=1); print('SUMMARY', json.dumps(out['growth']), 'fails', fails, 'errs', len(errs))
        await br.close()
asyncio.run(main())
