"""Stage F copy of treal_b: OLD = 1.0.962 (production), NEW = 1.0.967. Release B (1.0.964) scenarios against the REAL isolated Supabase branch: real sign-in through the app's sign-in
screen, real client, real RLS. h r/index.html = 964 real copy, hr/v963.html = 963 real copy (same origin :8791, so
both versions share one computer's storage). usage: python treal_b.py <label> [ids]"""
import asyncio, json, sys, time
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
BASE = 'http://localhost:8791/'; U964 = BASE + 'v967.html'; U963 = BASE + 'v962.html'; SEEDP = BASE + 'seed.html'   # NEW = 1.0.967, OLD = 1.0.962 (production)
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/treal_b_{LABEL}.json'; RES = []
SHOTS = 'C:/Users/USER/Desktop/PCS/up/evidence/shots967/'
def want(i): return ONLY is None or i in ONLY
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated Supabase branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:700], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-07', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
def seed(): return R.seed([{'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2'), wo('W3')]},
                           {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]}])
def swo(i): return next((w for w in (R.get('db:workorders') or []) if w['id'] == i), None)
async def fill_junk(ctx):
    pg = await ctx.new_page(); await pg.goto(SEEDP)
    r = await pg.evaluate("""()=>{localStorage.setItem('tms_fresh_start_v1','1');let n=0,sz=262144;const c='j'.repeat(sz);
      while(sz>=64){try{localStorage.setItem('junk_'+n,c.slice(0,sz));n++;}catch(e){sz=sz>>1;}}
      let t=0;for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);t+=k.length+(localStorage.getItem(k)||'').length;}return {junkKeys:n,totalChars:t};}""")
    await pg.close(); return r
async def start(br, ctx, url, email='izzy@pcs.test'):
    R.APP = url; pc = R.PC('A', email)
    try: await asyncio.wait_for(pc.start(br, ctx), 90)
    except Exception as e: pc.startErr = str(e).split('\n')[0][:200]
    return pc
async def signed_in(pc):
    try: return await pc.ev("(()=>{try{return !!(cloud.on&&cloud.company&&signedIn)}catch(e){return false}})()")
    except Exception: return False
async def edit(pc, i, js): return await pc.js("const w=db.workorders.find(x=>x.id===" + json.dumps(i) + ");" + js + ";const ok=save();cloudFlushNow();return ok")
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        # ---- RB1 / RB2: browser storage full of junk, real sign-in (964, then 963 for comparison) ----
        for tid, ver, url in (('RB1', '967', U964), ('RB2', '962', U963)):
            if not want(tid): continue
            seed(); ctx = await br.new_context(viewport={'width': 1500, 'height': 900}); junk = await fill_junk(ctx)
            t = time.time(); pc = await start(br, ctx, url); secs = round(time.time() - t, 1)
            ok_in = await signed_in(pc); res = {'junk': junk, 'signed_in': ok_in, 'sign_in_secs': secs, 'alerts': pc.alerts[:3], 'start_error': getattr(pc, 'startErr', '')}
            if ok_in:
                res['save_ok'] = await edit(pc, 'W1', "w.notes='real full-storage " + ver + "'"); res['settled'] = await pc.settle(30000)
                res['server_notes'] = (swo('W1') or {}).get('notes'); res['status'] = await pc.status()
                res['layer'] = await pc.js("return window.V964?{ok:V964.ok,full:V964.full,over:[...V964.over]}:null")
            try: await pc.pg.screenshot(path=SHOTS + f'{tid}_real_full_storage_{ver}.png')
            except Exception: pass
            if tid == 'RB1':
                rec(tid, '967, browser storage full of other data: sign in to the real test database and edit a work order',
                    'sign-in works, no pop-up, the edit is on the server, status "All changes saved"', res,
                    ok_in and not pc.alerts and res.get('server_notes') == 'real full-storage 967' and 'All changes saved' in res.get('status', ''))
            else:
                rec(tid, '962 (before), same full storage: sign in to the real test database and edit a work order',
                    'reference only: 962 is expected to fail here (this is the problem 967 fixes)', res, True)
            await ctx.close()
        # ---- RB1b: 964, storage full AND the storage cap already refusing writes: an offline change survives closing the app ----
        if want('RB1b'):
            LOOPS = """()=>{let v='';for(let k=0;k<40;k++){v+='y'.repeat(65536);try{localStorage.setItem('__grow',v)}catch(e){break}}
              let i=0,s=1<<20,g=0;while(s>=512&&g++<200000){try{localStorage.setItem('__run'+(i++),'x'.repeat(s))}catch(e){s>>=1}}
              return {capped:!!(V964.capped),refused:V964.refused.size,overBy:V964.overBy}}"""
            seed(); ctx = await br.new_context(viewport={'width': 1500, 'height': 900}); junk = await fill_junk(ctx)
            pc = await start(br, ctx, U964); a = await signed_in(pc); res = {'junk': junk, 'signed_in': a, 'start_error': getattr(pc, 'startErr', '')}
            if a:
                res['cap'] = await pc.pg.evaluate(LOOPS)
                res['status_capped'] = await pc.status()
                await ctx.set_offline(True); res['save_ok'] = await edit(pc, 'W1', "w.notes='RB1b offline after cap'"); await pc.pg.wait_for_timeout(2500)
                res['queued'] = 'RB1b offline after cap' in (await pc.js("return localStorage.getItem('tms_cloud_outbox_v1')||''"))
                await pc.pg.close(); await ctx.set_offline(False)
                pc2 = await start(br, ctx, U964); b = await signed_in(pc2); res['signed_in_again'] = b
                if b: res['settled'] = await pc2.settle(30000); await pc2.pg.wait_for_timeout(2000); res['status_after'] = await pc2.status()
                res['server_notes'] = (swo('W1') or {}).get('notes'); res['alerts'] = (pc.alerts + pc2.alerts)[:3]; res['errs'] = (pc.errs + pc2.errs)[:3]
                try: await pc2.pg.screenshot(path=SHOTS + 'RB1b_real_cap_then_offline_change_967.png')
                except Exception: pass
            rec('RB1b', '967, browser storage full and the storage cap already refusing writes; a work-order change made offline; the app is closed and reopened (real sign-in)',
                'the change waits in the upload queue, survives closing the app and is in the real database after the next sign-in; no pop-ups',
                res, a and res.get('cap', {}).get('capped') and res.get('queued') and res.get('signed_in_again') and res.get('server_notes') == 'RB1b offline after cap' and not res.get('alerts'))
            await ctx.close()
        # ---- RB3: computer used with 963 (queued offline change), then 964 opens: move + upload ----
        if want('RB3'):
            seed(); ctx = await br.new_context(viewport={'width': 1500, 'height': 900})
            pc = await start(br, ctx, U963); a = await signed_in(pc)
            diag = {'signed_in': a, 'start_error': getattr(pc, 'startErr', ''), 'alerts': pc.alerts[:3], 'errs': pc.errs[:3],
                    'wos': await pc.js("try{return db.workorders.map(x=>x.id)}catch(e){return String(e)}"), 'status': await pc.status()}
            print('RB3 962 start', json.dumps(diag)[:600], flush=True)
            if not await pc.js("return !!db.workorders.find(x=>x.id==='W2')"):
                rec('RB3', 'A computer used with 962 has a change waiting; 967 opens', 'setup: 962 signs in with W2', diag, False); await ctx.close(); return
            await ctx.set_offline(True); await edit(pc, 'W2', "w.po='PO-QUEUED-IN-962'"); await pc.pg.wait_for_timeout(2500)
            q = await pc.js("return localStorage.getItem('tms_cloud_outbox_v1')||''"); await pc.pg.close(); await ctx.set_offline(False)
            pc2 = await start(br, ctx, U964); b = await signed_in(pc2); await pc2.settle(30000); await pc2.pg.wait_for_timeout(3000)
            res = {'962_signed_in': a, 'queued_by_962': 'PO-QUEUED-IN-962' in q, '967_signed_in': b, 'mig': await pc2.js("return V964.mig"),
                   'big_keys_left_in_browser_storage': await pc2.js("const o=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^classic_tms_demo_v2_westmore(_(trucks|listdata|fuel))?$/.test(k))o.push(k);}return o"),
                   'server_po': (swo('W2') or {}).get('po'), 'status': await pc2.status(), 'alerts': pc2.alerts[:3]}
            rec('RB3', 'A computer used with 962 has a change waiting (made offline); 967 opens, moves the data and signs in',
                'data moved and verified; the waiting change reaches the real database; status "All changes saved"', res,
                a and b and res['queued_by_962'] and res['mig']['moved'] >= 1 and res['mig']['failed'] == 0 and not res['big_keys_left_in_browser_storage'] and res['server_po'] == 'PO-QUEUED-IN-962' and 'All changes saved' in res['status'])
            await ctx.close()
        # ---- RB4: rollback: 964 queues a change offline, 963 opens and sends it ----
        if want('RB4'):
            seed(); ctx = await br.new_context(viewport={'width': 1500, 'height': 900})
            pc = await start(br, ctx, U964); a = await signed_in(pc)
            await ctx.set_offline(True); await edit(pc, 'W3', "w.po='PO-QUEUED-IN-967'"); await pc.pg.wait_for_timeout(2500)
            q = await pc.js("return Storage.prototype.getItem.call(localStorage,'tms_cloud_outbox_v1')||''"); await pc.pg.close(); await ctx.set_offline(False)
            pc2 = await start(br, ctx, U963); b = await signed_in(pc2); await pc2.settle(30000); await pc2.pg.wait_for_timeout(3000)
            res = {'967_signed_in': a, 'queue_in_browser_storage': 'PO-QUEUED-IN-967' in q, '962_signed_in': b, 'build': await pc2.js("return APP_BUILD"),
                   'server_po': (swo('W3') or {}).get('po'), 'po_on_962_screen': await pc2.js("return (db.workorders.find(x=>x.id==='W3')||{}).po"), 'status': await pc2.status()}
            rec('RB4', 'Rollback: 967 has a change waiting (offline); the computer goes back to 962',
                '962 finds the waiting change, sends it to the real database and shows it', res,
                a and b and res['queue_in_browser_storage'] and res['server_po'] == 'PO-QUEUED-IN-967' and res['po_on_962_screen'] == 'PO-QUEUED-IN-967')
            await ctx.close()
        await br.close()
    print('SUMMARY', sum(r['result'] == 'PASS' for r in RES), '/', len(RES))
if __name__ == '__main__': asyncio.run(main())
