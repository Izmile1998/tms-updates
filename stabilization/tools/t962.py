"""1.0.962 tests for the problems seen live on Dec 7 (two computers, strict stand-in with the server's mass-delete guard).
usage: TMS_URL=<test copy> python3 t962.py <label>"""
import asyncio, json, sys, time
import tmulti as T
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/t962_{LABEL}.json'; RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:260], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
TS = '2026-12-05T10:00:00.000Z'
USERS = [{'company': 'westmore', 'username': 'izzy', 'email': 'izzy@test.local', 'role': 'Master', 'status': 'Active'}, {'company': 'westmore', 'username': 'wade', 'email': 'wade@test.local', 'role': 'Standard', 'status': 'Active'}]
INVS = [{'id': 'li%02d' % i, 'lessor': 'Penske', 'kind': 'Contract & Rental', 'no': '00349%05d' % i, 'date': '11/30/26', 'total': 100 + i, 'lines': [{'unit': '585512', 'type': 'Lease', 'desc': 'x', 'total': 100 + i}]} for i in range(12)]
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-05', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
def seed():
    rows = [{'company': 'westmore', 'key': 'db:leaseInv', 'value': INVS},
            {'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2')]},
            {'company': 'westmore', 'key': 'db:mileHist', 'value': {'2026-12-07': {'P': {'585512': 448000}, 'C': {'1001': 197500}}}},
            {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]},
            {'company': '_global', 'key': 'users', 'value': USERS}]
    for r in rows: r.update({'updated_by': 'seed', 'updated_at': TS})
    T.cfg(reset=1, delay=40, echo_delay=120, lose_next=0, fail_all=0, race_next=0, late_full_select=0, max_rows=0, rows=rows)
def srv(key):
    for r in T.http('/dump')['rows']:
        if r['key'] == key: return r['value']
async def start(br, name, user, uid, admin=False, ctx=None): return await T.PC(name, user, uid, admin=admin).start(br, ctx)
async def settle(pc, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        if await pc.ev("cloud.pending.size===0&&!cloud._flushing"): return True
        await pc.pg.wait_for_timeout(250)
    return False
async def ev(pc, js): return await pc.ev("(()=>{" + js + "})()")
async def status(pc): return await ev(pc, "return (document.getElementById('cloudStat')||{}).textContent||''")
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        # H1 the Wade case: the invoice list is missing on this computer, then a work order is saved
        seed(); A = await start(br, 'A', 'wade', 'uid-b')
        await ev(A, "delete db.leaseInv;const w=db.workorders.find(x=>x.id==='W1');w.notes='saved while invoices missing';save();cloudFlushNow();return 1")
        await A.pg.wait_for_timeout(9000)
        st = await status(A); inv_here = await ev(A, "return Array.isArray(db.leaseInv)?db.leaseInv.length:null"); pend = await ev(A, "return [...cloud.pending.keys()]")
        wn = [w['notes'] for w in srv('db:workorders') if w['id'] == 'W1']
        rec('H1', 'Invoice list missing on this computer (storage full), then a work order is saved',
            'server keeps 12 invoices; this computer gets them back; work order saved; no stuck change',
            {'server_invoices': len(srv('db:leaseInv') or []), 'invoices_here': inv_here, 'pending': pend, 'status': st, 'server_wo_notes': wn},
            len(srv('db:leaseInv') or []) == 12 and inv_here == 12 and not pend and 'could not' not in st and 'did not save' not in st and wn == ['saved while invoices missing'])
        await A.ctx.close()
        # H2 a whole-list delete already waiting in the outbox from an earlier session
        seed(); A = await start(br, 'A', 'wade', 'uid-b')
        await ev(A, "cloud.pending.set('westmore/db:leaseInv',{company:'westmore',key:'db:leaseInv',value:null,isLock:true,del:true});cloudFlushNow();return 1")
        await A.pg.wait_for_timeout(9000)
        st = await status(A); pend = await ev(A, "return [...cloud.pending.keys()]")
        rec('H2', 'A request to delete the whole invoice list is waiting from an earlier session', 'dropped; server keeps 12; status not red',
            {'server_invoices': len(srv('db:leaseInv') or []), 'pending': pend, 'status': st}, len(srv('db:leaseInv') or []) == 12 and not pend and 'could not' not in st and 'did not save' not in st)
        await A.ctx.close()
        # H3 same field changed on two computers: newest wins, nobody is asked
        seed(); A = await start(br, 'A', 'izzy', 'uid-a', True); B = await start(br, 'B', 'wade', 'uid-b')
        await B.ctx.set_offline(True)
        await ev(A, "db.workorders.find(x=>x.id==='W2').po='PO-A';save();cloudFlushNow();return 1"); await settle(A)
        await ev(B, "db.workorders.find(x=>x.id==='W2').po='PO-B-NEWER';save();cloudFlushNow();return 1")
        await B.ctx.set_offline(False); await B.pg.wait_for_timeout(600); await ev(B, "cloudFlushNow();return 1"); await settle(B, 20000); await A.pg.wait_for_timeout(1500)
        rv = await ev(B, "return JSON.parse(localStorage.getItem('tms_sync_review_v1_westmore')||'[]').filter(x=>x.open).length")
        po = [w['po'] for w in srv('db:workorders') if w['id'] == 'W2']; onA = await ev(A, "return db.workorders.find(x=>x.id==='W2').po")
        rec('H3', 'Same field (PO) changed on two computers; the later save wins', 'server and both computers: PO-B-NEWER; nothing to review', {'server': po, 'A': onA, 'review_items_B': rv, 'status_B': await status(B)}, po == ['PO-B-NEWER'] and onA == 'PO-B-NEWER' and rv == 0)
        # H4 mileage history: same day changed on two computers for different trucks -> both kept
        await B.ctx.set_offline(True)
        await ev(A, "db.mileHist['2026-12-07'].P['585512']=448100;save();cloudFlushNow();return 1"); await settle(A)
        await ev(B, "db.mileHist['2026-12-07'].P['587198']=418386;db.mileHist['2026-12-07'].C['1001']=197524;save();cloudFlushNow();return 1")
        await B.ctx.set_offline(False); await B.pg.wait_for_timeout(600); await ev(B, "cloudFlushNow();return 1"); await settle(B, 20000)
        mh = srv('db:mileHist')['2026-12-07']; rv = await ev(B, "return JSON.parse(localStorage.getItem('tms_sync_review_v1_westmore')||'[]').filter(x=>x.open).length")
        rec('H4', 'Background mileage for the same day written by two computers (different trucks)', 'all three readings kept; nothing to review', {'server_day': mh, 'review_items_B': rv},
            mh['P'].get('585512') == 448100 and mh['P'].get('587198') == 418386 and mh['C'].get('1001') == 197524 and rv == 0)
        for pc in (A, B): await pc.ctx.close()
        # H5 old "changed on two computers" items close by themselves; buttons on a deleted-record item work
        seed(); A = await start(br, 'A', 'izzy', 'uid-a', True)
        await ev(A, """localStorage.setItem('tms_sync_review_v1_westmore',JSON.stringify([
          {n:'f1',at:new Date().toISOString(),by:'izzy',key:'db:mileHist',id:'(entries)',kind:'field',map:true,fields:['2026-12-07'],mine:{'2026-12-07':{}},theirs:{'2026-12-07':{}},open:true},
          {n:'d1',at:new Date().toISOString(),by:'izzy',key:'db:workorders',id:'W9',kind:'deleted',fields:[],record:{id:'W9',unit:'585512',notes:'gone'},open:true}]));return 1""")
        A2 = await start(br, 'A', 'izzy', 'uid-a', True, A.ctx); await A2.pg.wait_for_timeout(1500)
        await ev(A2, "cloudReport();return 1"); await A2.pg.wait_for_timeout(300)
        L = await ev(A2, "return JSON.parse(localStorage.getItem('tms_sync_review_v1_westmore')||'[]').map(x=>x.n+':'+x.open)")
        shown = await ev(A2, "return document.getElementById('v955Sync').innerText.includes('changed on two computers')")
        btn = A2.pg.locator('#v955Sync button', has_text='Leave it deleted')
        nbtn = await btn.count()
        if nbtn: await btn.first.click(); await A2.pg.wait_for_timeout(500)
        L2 = await ev(A2, "return JSON.parse(localStorage.getItem('tms_sync_review_v1_westmore')||'[]').map(x=>x.n+':'+x.open)")
        rec('H5', 'Restart with an old "changed on two computers" item and a deleted-record item; open Sync details, click "Leave it deleted"',
            'field item closed by itself; the button closes the other one', {'when_sync_details_opened': L, 'field_item_shown': shown, 'button_found': nbtn, 'after_click': L2}, 'f1:false' in L and not shown and 'd1:false' in L2)
        # H6 status wording while a change is being sent
        T.cfg(delay=2500)
        await ev(A2, "db.workorders.find(x=>x.id==='W1').notes='slow';save();cloudFlushNow();return 1"); await A2.pg.wait_for_timeout(700)
        s1 = await status(A2); T.cfg(delay=40); await settle(A2, 20000); s2 = await status(A2)
        rec('H6', 'Status bar while a change is on its way, and after', 'plain words: "Uploading 1 change…", then "Synced"', {'during': s1, 'after': s2}, 'Uploading 1 change' in s1 and 'Synced' in s2)
        rec('H9', 'Page errors', 'none', A2.errs, not A2.errs)
        await br.close()
if __name__ == "__main__": asyncio.run(main())
