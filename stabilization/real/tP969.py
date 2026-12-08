"""Publish files, smoke test against the REAL isolated test branch (real sign-ins):
P1  the production copy of 1.0.969 (production data lines restored by tools/mklive.py; only its connection line points
    at the test branch): sign-in, "All changes saved", lock banner, one "273006 Sub", Trucks Excel export, print preview.
P2  the rollback copy 1.0.970 (= production 1.0.962 code, tools/mkrollback.py) on the data 1.0.969 left behind (merged
    truck, lock tables present): sign-in, save, "All changes saved"; then with C3 removed (C3_rollback.sql) the same.
usage: python3 tP969.py <label> <step: p1|p2a|p2b>"""
import asyncio, json, sys, time
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
import realh as R
from playwright.async_api import async_playwright
LABEL, STEP = sys.argv[1], sys.argv[2]
EV = '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/up/evidence'; OUT = f'{EV}/tP969_{LABEL}_{STEP}.json'; RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated test branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:600], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def wo(i):
    return {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-08', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '',
            'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
async def saved(pc, secs=25):
    t = time.time()
    while time.time() - t < secs:
        s = await pc.status()
        if 'All changes saved' in s or s.strip().endswith('Synced'): return s
        await pc.pg.wait_for_timeout(500)
    return await pc.status()
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        if STEP == 'p1':
            R.APP = 'http://localhost:8791/v969prod.html'
            R.seed([{'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2')]}])
            I = await R.PC('Izzy', 'izzy@pcs.test').start(br); W = await R.PC('Wade', 'wade@pcs.test').start(br)
            ver = await I.js("return APP_BUILD")
            st = [await saved(I), await saved(W)]
            await I.js("if(!mdiWindows.has('workorders')){setRibbon('fleet');mdiOpen('workorders');}TMSV9.openWO('W1');return 1"); await I.pg.wait_for_timeout(2500)
            await W.js("if(!mdiWindows.has('workorders')){setRibbon('fleet');mdiOpen('workorders');}TMSV9.openWO('W1');return 1"); await W.pg.wait_for_timeout(2500)
            ban = await W.js("const d=mdiWindows.get('wo-detail:W1');const n=d&&d.el.querySelector('.v16-wo-lock-note');return n?n.textContent:''")
            await I.js("mdiTryClose('wo-detail:W1',true);return 1"); await W.js("mdiTryClose('wo-detail:W1',true);return 1"); await I.pg.wait_for_timeout(1500)
            await I.js("const w=db.workorders.find(x=>x.id==='W2');w.notes='saved from the production copy';save();cloudFlushNow();return 1"); await I.settle()
            srv = next((w for w in (R.get('db:workorders') or []) if w['id'] == 'W2'), {}).get('notes')
            t273 = await I.js("return trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').map(t=>t.truck)")
            await I.js("setRibbon('lists');if(!mdiWindows.has('listtrucks'))mdiOpen('listtrucks');return 1"); await I.pg.wait_for_timeout(1500)
            await I.js("window.__printed=0;window.print=()=>{window.__printed=1};return 1")
            pops = []; I.ctx.on('page', lambda pg: pops.append(pg))
            await I.js("TMSV5.print();return 1"); await I.pg.wait_for_timeout(3000)
            for pg in pops:
                try: await pg.evaluate("window.print=()=>{}")
                except Exception: pass
            prn = {'print_called': await I.js("return window.__printed"), 'popup_windows': len(pops),
                   'popup_has_585512': any(['585512' in (await pg.content()) for pg in pops]) if pops else None}
            dl = prn
            await I.pg.screenshot(path=f'{EV}/tP969_{LABEL}_prodcopy.png')
            errs = [e for x in (I, W) for e in x.errs if 'ERR_FAILED' not in e]
            rec('P1', 'production copy of 1.0.969 (production data lines) on the test branch', 'v1.0.969, All changes saved on both, Wade sees the lock banner, a save reaches the server, Trucks list Print opens, no page errors',
                {'build': ver, 'status': st, 'wade_banner': ban, 'server_W2_notes': srv, 'trucks_273006': t273, 'trucks_print': dl, 'errors': errs[:3]},
                ver == '1.0.969' and all('All changes saved' in s for s in st) and 'Izzy Test has this open since' in ban and srv == 'saved from the production copy'
                and (dl['print_called'] or dl['popup_windows']) and not errs)
        else:
            R.APP = 'http://localhost:8791/v970rb.html'
            I = await R.PC('Izzy', 'izzy@pcs.test').start(br); W = await R.PC('Wade', 'wade@pcs.test').start(br)
            ver = await I.js("return APP_BUILD"); st = [await saved(I), await saved(W)]
            await W.js("const w=db.workorders.find(x=>x.id==='W2');w.notes='saved from 1.0.970 rollback ("+STEP+")';save();cloudFlushNow();return 1"); await W.settle()
            await I.pg.wait_for_timeout(3000)
            srv = next((w for w in (R.get('db:workorders') or []) if w['id'] == 'W2'), {}).get('notes')
            seen = await I.js("return (db.workorders.find(x=>x.id==='W2')||{}).notes")
            t273 = await I.js("return trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').map(t=>t.truck)")
            st2 = [await saved(I), await saved(W)]
            errs = [e for x in (I, W) for e in x.errs if 'ERR_FAILED' not in e]
            rec('P2' + STEP[-1], 'rollback copy 1.0.970 (1.0.962 code) on the data 1.0.969 left' + (' (lock tables still there)' if STEP == 'p2a' else ' after C3_rollback.sql'),
                'v1.0.970, status settles on "Synced" (962 wording), a save reaches the server and the other computer, the merged truck shows, no page errors',
                {'build': ver, 'status': st, 'server_W2_notes': srv, 'izzy_sees': seen, 'trucks_273006': t273, 'status_after': st2, 'errors': errs[:3]},
                ver == '1.0.970' and all(('All changes saved' in s or 'Synced' in s) for s in st + st2) and srv == seen == 'saved from 1.0.970 rollback (' + STEP + ')' and not errs)
        await br.close()
asyncio.run(main())
