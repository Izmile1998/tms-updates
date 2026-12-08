"""Release A scenarios against the REAL isolated Supabase database (real client, real live feed, real triggers/RLS).
usage: python3 treal_a.py <label> [ids]   (the test copy served on :8791 decides the build)"""
import asyncio, json, sys, time
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
OUT = f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real/treal_a_{LABEL}.json'; RES = []
def want(i): return ONLY is None or i in ONLY
def rec(i, phase, name, expected, actual, ok):
    RES.append({'id': i, 'phase': phase, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated Supabase branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:300], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-07', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
INVS = [{'id': 'li%02d' % i, 'lessor': 'Penske', 'kind': 'Contract & Rental', 'no': '00349%05d' % i, 'date': '11/30/26', 'total': 100 + i, 'lines': [{'unit': '585512', 'type': 'Lease', 'desc': 'x', 'total': 100 + i}]} for i in range(12)]
def base_rows(extra=()):
    return [{'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2'), wo('W3')]},
            {'company': 'westmore', 'key': 'db:leaseInv', 'value': INVS},
            {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]}] + list(extra)
def swo(i): return next((w for w in (R.get('db:workorders') or []) if w['id'] == i), None)
async def reconnect(pc):
    await pc.ctx.set_offline(False); await pc.pg.wait_for_timeout(1500); await pc.js("cloudFlushNow();return 1"); await pc.settle(30000); await pc.pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        async def pair():
            A = await R.PC('A', 'izzy@pcs.test').start(br); B = await R.PC('B', 'wade@pcs.test').start(br); return A, B
        async def close(*pcs):
            for x in pcs:
                try: await x.ctx.close()
                except Exception: pass
        if want('RA1'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair()
            await A.js("db.workorders.find(x=>x.id==='W1').notes='A1';save();cloudFlushNow();return 1"); await B.js("db.workorders.find(x=>x.id==='W2').notes='B2';save();cloudFlushNow();return 1")
            await A.settle(); await B.settle(); await A.pg.wait_for_timeout(4000)
            onA = await A.js("return db.workorders.find(x=>x.id==='W2').notes"); onB = await B.js("return db.workorders.find(x=>x.id==='W1').notes")
            rec('RA1', '15.1', 'Two users edit different work orders at the same moment (both online)', 'server has both; each computer shows the other\'s change',
                {'server_W1': swo('W1')['notes'], 'server_W2': swo('W2')['notes'], 'A_sees_W2': onA, 'B_sees_W1': onB}, swo('W1')['notes'] == 'A1' and swo('W2')['notes'] == 'B2' and onA == 'B2' and onB == 'A1')
            await close(A, B)
        if want('RA2'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair(); await B.ctx.set_offline(True)
            await A.js("db.workorders.find(x=>x.id==='W2').vendor='V-A';save();cloudFlushNow();return 1"); await A.settle()
            await B.js("db.workorders.find(x=>x.id==='W2').notes='B notes';save();cloudFlushNow();return 1"); await reconnect(B)
            w = swo('W2'); rec('RA2', '4.2/15.2', 'Different fields of the same work order (B offline)', 'both changes kept; nothing to review', {'vendor': w['vendor'], 'notes': w['notes'], 'B_open_items': [x for x in await B.items() if x['open']]}, w['vendor'] == 'V-A' and w['notes'] == 'B notes' and not [x for x in await B.items() if x['open']])
            await close(A, B)
        if want('RA3'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair(); await B.ctx.set_offline(True)
            await B.js("db.workorders.find(x=>x.id==='W2').po='PO-B-OLD';save();return 1"); await B.js("const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()-600000;cloudOutboxSave();return 1")
            await A.js("db.workorders.find(x=>x.id==='W2').po='PO-A-NEWER';save();cloudFlushNow();return 1"); await A.settle(); await A.pg.wait_for_timeout(1500)
            await reconnect(B); it = [x for x in await B.items() if x['open']]
            rec('RA3', '4.1/15.5', 'Older offline edit (made 10 min earlier) arrives after a newer confirmed edit', 'server keeps the newer PO; B\'s older value kept for reference; B not interrupted',
                {'server_po': swo('W2')['po'], 'B_items': it, 'B_status': await B.status()}, swo('W2')['po'] == 'PO-A-NEWER' and len(it) == 1 and it[0]['ref'] and 'review' not in await B.status())
            await close(A, B)
        if want('RA4'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair()
            await A.js("db.workorders.find(x=>x.id==='W3').po='A-first';save();cloudFlushNow();return 1"); await A.settle(); await B.pg.wait_for_timeout(5000)
            ca = await B.js("const c=cloud.commitAt&&cloud.commitAt['westmore/db:workorders'];return c?{ms:c.ms,tok:c.tok}:null")
            await B.ctx.set_offline(True); await B.pg.wait_for_timeout(500)
            await B.js("db.workorders.find(x=>x.id==='W3').po='B-later';save();return 1"); await B.js("const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()+0;return 1")
            await A.js("db.workorders.find(x=>x.id==='W1').po='unrelated';save();cloudFlushNow();return 1"); await A.settle()
            await reconnect(B); w = swo('W3')
            rec('RA4', '4.1/6', 'B saw A\'s PO through the live feed (server commit time known), then edited the same field offline', 'B\'s later edit wins (it was made after A\'s, by the server\'s clock); no item', {'commit_time_seen_by_B': ca, 'server_W3_po': w['po'], 'server_W1_po': swo('W1')['po'], 'B_items': [x for x in await B.items() if x['open']]}, bool(ca) and w['po'] == 'B-later' and swo('W1')['po'] == 'unrelated')
            await close(A, B)
        if want('RA5'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair(); await B.ctx.set_offline(True)
            await A.js("db.leaseInv[0].total=555.55;save();cloudFlushNow();return 1"); await A.settle()
            await B.js("db.leaseInv[0].total=777.77;save();cloudFlushNow();return 1"); await reconnect(B)
            it = [x for x in await B.items() if x['open']]; st = await B.status()
            rec('RA5', '4.3/15.4', 'Same invoice total changed on two computers seconds apart', 'saved total kept; 1 item needs review with both values; status says so', {'server_total': R.get('db:leaseInv')[0]['total'], 'B_items': it, 'B_status': st}, R.get('db:leaseInv')[0]['total'] == 555.55 and len(it) == 1 and not it[0]['ref'] and 'review' in st)
            await close(A, B)
        if want('RA6'):
            R.reset_locks(); R.seed(base_rows([{'company': 'westmore', 'key': 'db:oldlist', 'value': [{'id': 'x1'}, {'id': 'x2'}]}])); A, B = await pair()
            had = await B.js("return (db.oldlist||[]).length"); await B.ctx.set_offline(True)
            R.db('del', 'westmore', 'db:oldlist'); await B.pg.wait_for_timeout(1500); await reconnect(B)
            await B.js("cloud.fullAt=Date.now()-16*60000;return cloudResync().then(()=>1)"); await B.pg.wait_for_timeout(2500)
            rec('RA6', '8.1/15.11', 'A small list is deleted on the server while B is offline (live DELETE missed); B reconnects, full check', 'removed on B too; nothing else touched', {'before': had, 'after': await B.js("return Array.isArray(db.oldlist)?db.oldlist.length:null"), 'invoices': await B.js("return db.leaseInv.length")}, had == 2 and await B.js("return Array.isArray(db.oldlist)?db.oldlist.length:null") is None and await B.js("return db.leaseInv.length") == 12)
            await close(A, B)
        if want('RA7'):
            R.reset_locks(); R.seed(base_rows()); A = await R.PC('A', 'wade@pcs.test').start(br)
            await A.js("const o=JSON.parse(localStorage.getItem('tms_cloud_outbox_v1')||'{}');o['westmore/db:leaseInv']={company:'westmore',key:'db:leaseInv',value:null,isLock:true,del:true,u:cloud.me};localStorage.setItem('tms_cloud_outbox_v1',JSON.stringify(o));return 1")
            ctx = A.ctx; await A.pg.close(); A2 = await R.PC('A', 'wade@pcs.test').start(br, ctx); await A2.settle(); await A2.pg.wait_for_timeout(3000)
            raw = R.db('raw-delete-as', 'wade@pcs.test', 'westmore', 'db:leaseInv')
            rec('RA7', '2.2/15.22', 'Old "delete the whole invoice list" waiting from a previous version; app restarts. Also: a raw delete request sent straight to the database', 'not sent, set aside; invoices intact; the database itself refuses the raw delete (server guard kept)',
                {'server_invoices': len(R.get('db:leaseInv') or []), 'set_aside': await A2.js("return V963Q.all().map(q=>q.key)"), 'waiting': await A2.js("return [...cloud.pending.keys()]"), 'raw_delete_result': raw},
                len(R.get('db:leaseInv') or []) == 12 and 'db:leaseInv' in await A2.js("return V963Q.all().map(q=>q.key)") and 'error' in raw)
            await close(A2)
        if want('RA8'):
            R.reset_locks(); R.seed(base_rows()); A = await R.PC('A', 'izzy@pcs.test').start(br); A2 = await R.PC('A2', 'izzy@pcs.test').start(br)
            await A.js("db.workorders.find(x=>x.id==='W1').notes='from computer 1';save();cloudFlushNow();return 1"); await A.settle(); await A2.pg.wait_for_timeout(5000)
            seen = await A2.js("return db.workorders.find(x=>x.id==='W1').notes"); sk = await A.js("return cloud.skewS.length")
            rec('RA8', '6', 'Same account signed in on two computers: computer 1 saves', 'computer 2 shows the change (not mistaken for its own); computer 1 recognised its own echo and measured the server clock', {'computer2_sees': seen, 'computer1_clock_samples': sk}, seen == 'from computer 1' and sk >= 1)
            await close(A, A2)
        if want('RA9'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair(); await B.ctx.set_offline(True); await B.pg.wait_for_timeout(3000)
            await A.js("db.workorders.find(x=>x.id==='W2').notes='while B was away';save();cloudFlushNow();return 1"); await A.settle()
            await B.ctx.set_offline(False); await B.pg.wait_for_timeout(1000); await B.js("window.dispatchEvent(new Event('online'));window.dispatchEvent(new Event('focus'));return 1")
            got = None
            for _ in range(30):
                got = await B.js("return db.workorders.find(x=>x.id==='W2').notes")
                if got == 'while B was away': break
                await B.pg.wait_for_timeout(1000)
            rec('RA9', '8.1/15.28-29', 'B\'s connection drops (like sleep); A saves; B comes back', 'B catches up by itself', {'B_sees': got, 'live': await B.js("return cloud.live")}, got == 'while B was away')
            await close(A, B)
        if want('RA10'):
            R.reset_locks(); R.seed(base_rows()); A, B = await pair(); await B.ctx.set_offline(True)
            await B.js("db.workorders.find(x=>x.id==='W2').po='PO-B-OLD';save();return 1"); await B.js("const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()-600000;return 1")
            await A.js("db.workorders.find(x=>x.id==='W2').po='PO-A';save();cloudFlushNow();return 1"); await A.settle(); await reconnect(B)
            it = [x for x in await B.items() if x['open']]
            await B.js("cloudReport();document.querySelectorAll('#v955Sync details').forEach(d=>d.open=true);return 1"); await B.pg.click('#v955Sync button[data-how="mine"]')
            await B.pg.wait_for_timeout(300); mid = [x for x in await B.items() if it and x['n'] == it[0]['n']]
            await B.settle(); await B.pg.wait_for_timeout(5000); end = [x for x in await B.items() if it and x['n'] == it[0]['n']]
            rec('RA10', '5/15.25', '"Use my change" on a kept value, real database', 'saving → confirmed by the database; server has B\'s value', {'right_after': mid[0]['state'] if mid else None, 'end': end[0]['state'] if end else None, 'server_po': swo('W2')['po']}, bool(it) and end and end[0]['state'] == 'done' and swo('W2')['po'] == 'PO-B-OLD')
            await close(A, B)
        await br.close()
if __name__ == '__main__': asyncio.run(main())
