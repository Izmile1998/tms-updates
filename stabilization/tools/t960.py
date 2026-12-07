"""1.0.960 end-to-end tests in the real app (two computers, local stand-in): NEW-01, NEW-02 (incl. explicit restore), NEW-03.
usage: TMS_URL=<test copy> python3 t960.py <label>"""
import asyncio, json, os, sys
import tmulti as T
from playwright.async_api import async_playwright
import time
async def start(br, name, user, uid, admin=False, ctx=None): return await T.PC(name, user, uid, admin=admin).start(br, ctx)
async def settle(pc, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        if await pc.ev("cloud.pending.size===0&&!cloud._flushing"): return True
        await pc.pg.wait_for_timeout(250)
    return False
async def ev(pc, js): return await pc.ev("(()=>{" + js + "})()")
async def reviews(pc): return await pc.ev("(()=>{try{return JSON.parse(localStorage.getItem('tms_sync_review_v1_westmore')||'[]')}catch(e){return []}})()")
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/t960_{LABEL}.json'; RES = []
def rec(i, item, name, expected, actual, ok):
    RES.append({'id': i, 'review_item': item, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:240], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
TS = '2026-12-05T10:00:00.000Z'
A_ = {'unit': '588295', 'type': 'Lease', 'desc': 'first charge', 'from': '11/01/26', 'to': '11/30/26', 'total': 1627.55}
B_ = {'unit': '588295', 'type': 'Lease', 'desc': 'continuation', 'from': '11/01/26', 'to': '11/30/26', 'total': 832.93}
C_ = {'unit': '585512', 'type': 'Rental', 'desc': 'rental', 'from': '11/03/26', 'to': '11/09/26', 'total': 410.0}
INV = {'id': 'liTEST1', 'lessor': 'Penske', 'kind': 'Contract & Rental', 'no': '0034999001', 'date': '11/30/26', 'total': 2870.48, 'lines': [A_, B_, C_]}
USERS = [{'company': 'westmore', 'username': 'izzy', 'email': 'izzy@test.local', 'role': 'Master', 'status': 'Active'}, {'company': 'westmore', 'username': 'wade', 'email': 'wade@test.local', 'role': 'Standard', 'status': 'Active'}]
def seed(extra=()):
    rows = [{'company': 'westmore', 'key': 'db:leaseInv', 'value': [INV], 'updated_by': 'seed', 'updated_at': TS},
            {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active'}], 'updated_by': 'seed', 'updated_at': TS},
            {'company': '_global', 'key': 'users', 'value': USERS, 'updated_by': 'seed', 'updated_at': TS}] + list(extra)
    T.cfg(reset=1, delay=40, echo_delay=120, lose_next=0, fail_all=0, race_next=0, late_full_select=0, max_rows=0, rows=rows)
def srv(key):
    for r in T.http('/dump')['rows']:
        if r['key'] == key: return r['value']
def lines(): return (srv('db:leaseInv') or [{}])[0].get('lines', [])
JS_LINE = "const inv=db.leaseInv.find(x=>x.id==='liTEST1');const l=inv.lines.find(x=>x.desc===%s);"
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        # E1 NEW-01: review on one computer while the other reverses the order
        seed(); A = await start(br, 'A', 'izzy', 'uid-a', True); B = await start(br, 'B', 'wade', 'uid-b')
        await B.ctx.set_offline(True)
        await ev(A, "const inv=db.leaseInv[0];inv.lines.reverse();save();cloudFlushNow();return 1"); await settle(A)
        await ev(B, (JS_LINE % "'first charge'") + "if(typeof v960StampInv==='function')v960StampInv(inv);l.stOv='ok';save();cloudFlushNow();return 1")
        await B.ctx.set_offline(False); await B.pg.wait_for_timeout(600); await ev(B, "cloudFlushNow();return 1"); await settle(B, 20000)
        L = lines(); rec('E1', 'NEW-01', 'B (offline) reviews the $1,627.55 charge while A reverses the order; B reconnects', 'server: review on the first charge only, 3 rows',
            [{'desc': x['desc'], 'stOv': x.get('stOv')} for x in L], len(L) == 3 and [x.get('stOv') for x in L if x['desc'] == 'first charge'] == ['ok'] and not any(x.get('stOv') for x in L if x['desc'] != 'first charge'))
        for pc in (A, B): await pc.ctx.close()
        # E2 NEW-02: offline review vs remote delete, then explicit restore
        seed(); A = await start(br, 'A', 'izzy', 'uid-a', True); B = await start(br, 'B', 'wade', 'uid-b')
        await B.ctx.set_offline(True)
        await ev(A, "const inv=db.leaseInv[0];inv.lines=inv.lines.filter(x=>x.desc!=='continuation');save();cloudFlushNow();return 1"); await settle(A)
        await ev(B, (JS_LINE % "'continuation'") + "l.stOv='bad';save();cloudFlushNow();return 1")
        await B.ctx.set_offline(False); await B.pg.wait_for_timeout(600); await ev(B, "cloudFlushNow();return 1"); await settle(B, 20000); await B.pg.wait_for_timeout(800)
        L = lines(); rv = [x for x in await reviews(B) if x.get('open')]
        rec('E2', 'NEW-02', 'A deletes the continuation charge; B (offline) marks it Issue; B reconnects', 'server: stays deleted; B has 1 item to review with the marked charge',
            {'server_rows': [x['desc'] for x in L], 'review': [{'kind': r['kind'], 'id': r['id'], 'stOv': (r.get('record') or {}).get('stOv')} for r in rv], 'status_B': await ev(B, "return (document.getElementById('cloudStat')||{}).textContent")},
            'continuation' not in [x['desc'] for x in L] and len(rv) == 1 and (rv[0].get('record') or {}).get('stOv') == 'bad')
        if rv:
            await ev(B, "v955Resolve(" + json.dumps(rv[0]['n']) + ",'mine');return 1"); await settle(B, 20000); await A.pg.wait_for_timeout(1500)
            L = lines(); onA = await ev(A, "return db.leaseInv[0].lines.map(x=>x.desc+':'+(x.stOv||''))")
            rec('E2r', 'NEW-02', 'B chooses to put the charge back (Sync details → Use mine)', 'server and A: continuation back, marked Issue, 3 rows, nothing duplicated',
                {'server': [x['desc'] + ':' + (x.get('stOv') or '') for x in L], 'A': onA}, len(L) == 3 and any(x['desc'] == 'continuation' and x.get('stOv') == 'bad' for x in L) and sorted(onA) == sorted([x['desc'] + ':' + (x.get('stOv') or '') for x in L]))
        else: rec('E2r', 'NEW-02', 'B chooses to put the charge back', 'charge back', 'no review item to restore from', False)
        for pc in (A, B): await pc.ctx.close()
        # E3 NEW-03: a whole record deleted on the server while the live feed missed it
        extra = [{'company': 'westmore', 'key': 'db:oldlist', 'value': [{'id': 'x1'}, {'id': 'x2'}], 'updated_by': 'seed', 'updated_at': TS}] + [{'company': 'westmore', 'key': 'list:k%d' % i, 'value': [i], 'updated_by': 'seed', 'updated_at': TS} for i in range(6)]
        seed(extra); A = await start(br, 'A', 'izzy', 'uid-a', True)
        had = await ev(A, "return Array.isArray(db.oldlist)?db.oldlist.length:null")
        T.cfg(drop=[['westmore', 'db:oldlist']])
        await ev(A, "return cloudResync().then(()=>1)"); quick = await ev(A, "return Array.isArray(db.oldlist)?db.oldlist.length:null")
        await ev(A, "cloud.fullAt=Date.now()-16*60000;return cloudResync().then(()=>1)"); await A.pg.wait_for_timeout(500)
        after = await ev(A, "return {mem:Array.isArray(db.oldlist)?db.oldlist.length:null,disk:(JSON.parse(localStorage.getItem(LSP+'westmore')||'{}').oldlist||null),inv:db.leaseInv.length,log:JSON.parse(localStorage.getItem('tms_sync_log_westmore')||'[]').filter(x=>/deleted on the server/.test(x.note||'')).map(x=>x.key+': '+x.note)}")
        rec('E3', 'NEW-03', 'A record is deleted on the server without a live event; quick check, then the 15-minute full check', 'kept after the quick check; removed after the full check; other data untouched; logged',
            {'before': had, 'after_quick': quick, 'after_full': after}, had == 2 and quick == 2 and after['mem'] is None and after['disk'] is None and after['inv'] == 1 and any('deleted on the server' in x for x in after['log']))
        T.cfg(fail_all=1); seed2 = None
        await ev(A, "cloud.fullAt=Date.now()-16*60000;return cloudResync().then(()=>1)")
        n_inv = await ev(A, "return db.leaseInv.length"); T.cfg(fail_all=0)
        rec('E3b', 'NEW-03', 'Full check while every request fails', 'nothing removed', {'invoices_still_here': n_inv}, n_inv == 1)
        rec('E9', '-', 'Page errors', 'none', A.errs, not A.errs)
        await A.ctx.close(); await br.close()
if __name__ == "__main__": asyncio.run(main())
