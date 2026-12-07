"""Stage F (pilot readiness): the published build (1.0.962) and the new build (1.0.967) used AT THE SAME TIME on two
computers, real test branch, real sign-ins. usage: python3 tF_mixed.py <label>"""
import asyncio, json, sys, os
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tF_mixed_{LABEL}.json'; RES = []
OLD, NEW = 'http://localhost:8791/v962.html', 'http://localhost:8791/v967.html'
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated test branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:400], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-07', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
def seed(): R.seed([{'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2'), wo('W3')]}, {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]}])
def swo(i): return next((w for w in (R.get('db:workorders') or []) if w['id'] == i), None)
async def start(br, name, email, url):
    R.APP = url; pc = await R.PC(name, email).start(br); return pc
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        seed(); A = await start(br, 'A-962', 'izzy@pcs.test', OLD); B = await start(br, 'B-967', 'wade@pcs.test', NEW)
        ver = [await A.js("return (document.title||'')+' '+(window.APP_VERSION||'')"), await B.js("return (document.title||'')+' '+(window.APP_VERSION||'')")]
        await A.js("db.workorders.find(x=>x.id==='W1').notes='from 962';save();cloudFlushNow();return 1"); await B.js("db.workorders.find(x=>x.id==='W2').notes='from 967';save();cloudFlushNow();return 1")
        await A.settle(); await B.settle(); await A.pg.wait_for_timeout(5000)
        a2 = await A.js("return db.workorders.find(x=>x.id==='W2').notes"); b1 = await B.js("return db.workorders.find(x=>x.id==='W1').notes")
        rec('X1', '962 and 967 at the same time: each edits a different work order', 'server has both; each computer shows the other\'s change',
            {'builds': ver, 'server': [swo('W1')['notes'], swo('W2')['notes']], '962_sees': a2, '967_sees': b1}, swo('W1')['notes'] == 'from 962' and swo('W2')['notes'] == 'from 967' and a2 == 'from 967' and b1 == 'from 962')
        await A.js("db.workorders.find(x=>x.id==='W3').vendor='vendor 962';save();cloudFlushNow();return 1"); await A.settle(); await A.pg.wait_for_timeout(800)
        await B.js("db.workorders.find(x=>x.id==='W3').po='po 967';save();cloudFlushNow();return 1"); await B.settle(); await A.pg.wait_for_timeout(5000)
        w = swo('W3'); a3 = await A.js("const w=db.workorders.find(x=>x.id==='W3');return [w.vendor,w.po]"); b3 = await B.js("const w=db.workorders.find(x=>x.id==='W3');return [w.vendor,w.po]")
        rec('X2', '962 and 967: different fields of the same work order, seconds apart', 'both changes kept on the server and on both computers',
            {'server': [w['vendor'], w['po']], '962': a3, '967': b3}, [w['vendor'], w['po']] == ['vendor 962', 'po 967'] and a3 == b3 == ['vendor 962', 'po 967'])
        await B.ctx.set_offline(True); await B.js("db.workorders.find(x=>x.id==='W1').po='111';save();return 1")
        await A.js("db.workorders.find(x=>x.id==='W2').po='222';save();cloudFlushNow();return 1"); await A.settle()
        await B.ctx.set_offline(False); await B.pg.wait_for_timeout(1500); await B.js("cloudFlushNow();return 1"); await B.settle(30000); await A.pg.wait_for_timeout(5000)
        srv = [swo('W1')['po'], swo('W2')['po']]; a = await A.js("return ['W1','W2'].map(i=>db.workorders.find(x=>x.id===i).po)"); b = await B.js("return ['W1','W2'].map(i=>db.workorders.find(x=>x.id===i).po)")
        rec('X3', '967 offline edits W1 (PO) while 962 saves W2 (PO); 967 reconnects', 'both kept; both computers agree', {'server': srv, '962': a, '967': b}, srv == ['111', '222'] and a == srv and b == srv)
        errs = A.errs + B.errs
        rec('E', 'Page errors on both computers', 'none', errs[-5:], not errs)
        await br.close()
asyncio.run(main())
