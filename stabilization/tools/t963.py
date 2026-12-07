"""Release A (1.0.963) tests, two computers against the strict stand-in (server commit times, mass-delete guard).
Each test lists the server state, both computers' state, the queue and the outcome.
usage: TMS_URL=<test copy> python3 t963.py <label> [ids]"""
import asyncio, json, sys, time
import tmulti as T
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/t963_{LABEL}.json'; RES = []
def rec(i, area, name, expected, actual, ok):
    RES.append({'id': i, 'area': area, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:300], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def want(i): return ONLY is None or i in ONLY
TS = '2026-12-05T10:00:00.000Z'
USERS = [{'company': 'westmore', 'username': 'izzy', 'email': 'izzy@test.local', 'role': 'Master', 'status': 'Active'}, {'company': 'westmore', 'username': 'wade', 'email': 'wade@test.local', 'role': 'Standard', 'status': 'Active'}]
INVS = [{'id': 'li%02d' % i, 'lessor': 'Penske', 'kind': 'Contract & Rental', 'no': '00349%05d' % i, 'date': '11/30/26', 'total': 100 + i, 'lines': [{'unit': '585512', 'type': 'Lease', 'desc': 'x', 'total': 100 + i}]} for i in range(12)]
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-05', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
MEDIA = {'585512': [{'name': 'reg.pdf', 'path': 'a/reg.pdf'}], '587198': [{'name': 'ins.pdf', 'path': 'a/ins.pdf'}]}
def seed(extra=()):
    rows = [{'company': 'westmore', 'key': 'db:leaseInv', 'value': INVS},
            {'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2'), wo('W3')]},
            {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]},
            {'company': '_global', 'key': 'users', 'value': USERS}] + [dict(r) for r in extra]
    for r in rows: r.setdefault('updated_by', 'seed'); r.setdefault('updated_at', TS)
    T.cfg(reset=1, delay=40, echo_delay=120, lose_next=0, fail_all=0, race_next=0, late_full_select=0, max_rows=0, rows=rows)
def srv(key):
    for r in T.http('/dump')['rows']:
        if r['key'] == key: return r
def sv(key): r = srv(key); return r['value'] if r else None
def swo(i): return next((w for w in (sv('db:workorders') or []) if w['id'] == i), None)
async def start(br, name, user, uid, admin=False, ctx=None): return await T.PC(name, user, uid, admin=admin).start(br, ctx)
async def settle(pc, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        if await pc.ev("cloud.pending.size===0&&!cloud._flushing"): return True
        await pc.pg.wait_for_timeout(250)
    return False
async def ev(pc, js): return await pc.ev("(()=>{" + js + "})()")
async def status(pc): return await ev(pc, "return (document.getElementById('cloudStat')||{}).textContent||''")
async def items(pc): return await ev(pc, "return V955R.all().map(c=>({n:c.n,key:c.key,id:c.id,kind:c.kind,open:c.open,ref:!!c.ref,need:c.need,state:c.state||'',done:c.done||'',err:c.err||'',fields:c.fields,mine:c.mine}))")
async def edit_wo(pc, i, js): return await ev(pc, "const w=db.workorders.find(x=>x.id===" + json.dumps(i) + ");" + js + ";save();cloudFlushNow();return 1")
async def reconnect(pc):
    await pc.ctx.set_offline(False); await pc.pg.wait_for_timeout(600); await ev(pc, "cloudFlushNow();return 1"); await settle(pc, 20000); await pc.pg.wait_for_timeout(500)
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        async def pair():
            return await start(br, 'A', 'izzy', 'uid-a', True), await start(br, 'B', 'wade', 'uid-b')
        async def close(*pcs):
            for pc in pcs:
                try: await pc.ctx.close()
                except Exception: pass
        # ---------------- order-aware conflicts ----------------
        if want('O1'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await edit_wo(B, 'W2', "w.po='PO-B-OLD'"); await ev(B, "const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()-600000;cloudOutboxSave();return 1")
            await edit_wo(A, 'W2', "w.po='PO-A-NEWER'"); await settle(A)
            await reconnect(B); it = [x for x in await items(B) if x['open']]
            rec('O1', 'Phase 4', 'B edited the PO offline at 9:00 (10 min earlier); A saved a new PO at 9:10; B reconnects', 'server keeps A\'s newer PO; B\'s older value kept for reference (no action needed); B sees "All changes saved"',
                {'server_po': swo('W2')['po'], 'B_screen': await ev(B, "return db.workorders.find(x=>x.id==='W2').po"), 'B_items': it, 'B_status': await status(B)},
                swo('W2')['po'] == 'PO-A-NEWER' and len(it) == 1 and it[0]['ref'] and it[0]['mine'].get('po') == 'PO-B-OLD' and 'need' not in (await status(B)) and 'All changes saved' in await status(B))
            await close(A, B)
        if want('O2'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await edit_wo(A, 'W2', "w.po='PO-A-OLD'"); await settle(A)
            r = srv('db:workorders'); r['updated_at'] = time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(time.time() - 900)); T.cfg(rows=[r])
            await edit_wo(B, 'W2', "w.po='PO-B-NEWER'"); await reconnect(B); it = [x for x in await items(B) if x['open']]
            rec('O2', 'Phase 4', 'A saved a PO 15 min ago; B (offline, older copy) changes the PO now and reconnects', 'B\'s newer PO wins on the server; nothing to review',
                {'server_po': swo('W2')['po'], 'B_items': it}, swo('W2')['po'] == 'PO-B-NEWER' and not it)
            await close(A, B)
        if want('O3'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await edit_wo(A, 'W2', "w.vendor='V-A'"); await settle(A)
            await edit_wo(B, 'W2', "w.notes='B notes'"); await reconnect(B)
            w = swo('W2'); rec('O3', 'Phase 4', 'A changes the vendor while B (offline) changes the notes of the same work order', 'both changes on the server; nothing to review',
                {'vendor': w['vendor'], 'notes': w['notes'], 'B_items': [x for x in await items(B) if x['open']]}, w['vendor'] == 'V-A' and w['notes'] == 'B notes' and not [x for x in await items(B) if x['open']])
            await close(A, B)
        if want('O4'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await ev(A, "db.leaseInv[0].total=555.55;save();cloudFlushNow();return 1"); await settle(A)
            await ev(B, "db.leaseInv[0].total=777.77;save();cloudFlushNow();return 1"); await reconnect(B)
            it = [x for x in await items(B) if x['open']]; st = await status(B)
            rec('O4', 'Phase 4', 'Same invoice total changed on two computers seconds apart (order unclear)', 'saved total kept on the server; B gets 1 item that needs review with both values; status says it needs review',
                {'server_total': sv('db:leaseInv')[0]['total'], 'B_items': it, 'B_status': st}, sv('db:leaseInv')[0]['total'] == 555.55 and len(it) == 1 and not it[0]['ref'] and 'need' in st and 'review' in st)
            await close(A, B)
        if want('O5'):
            seed(); A, B = await pair()
            await ev(B, "window.__dn=Date.now;Date.now=()=>window.__dn()+3600000;return 1")
            await edit_wo(B, 'W1', "w.notes='learn clock 1'"); await settle(B); await B.pg.wait_for_timeout(800)
            await edit_wo(B, 'W1', "w.notes='learn clock 2'"); await settle(B); await B.pg.wait_for_timeout(800)
            off = await ev(B, "return Math.round((v963Now()-window.__dn())/1000)")
            rec('O5', 'Phase 4/6', 'B\'s computer clock is 1 hour fast; after two saves', 'B\'s corrected clock is within 2 s of the server', {'corrected_minus_real_seconds': off, 'samples': await ev(B, "return cloud.skewS.length")}, abs(off) <= 2)
            await close(A, B)
        if want('O6'):
            seed([{'company': 'westmore', 'key': 'db:mileHist', 'value': {'2026-12-07': {'P': {'585512': 448000}}}}]); A, B = await pair(); await B.ctx.set_offline(True)
            await ev(A, "db.mileHist['2026-12-07'].P['585512']=448100;save();cloudFlushNow();return 1"); await settle(A)
            await ev(B, "db.mileHist['2026-12-07'].P['585512']=448050;db.mileHist['2026-12-07'].P['587198']=418386;save();cloudFlushNow();return 1"); await reconnect(B)
            d = sv('db:mileHist')['2026-12-07']['P']; it = [x for x in await items(B) if x['open'] and not x['ref']]
            rec('O6', 'Phase 4.4', 'Two computers write the same truck\'s reading for the same day (448,100 and an older 448,050) plus another truck', 'higher reading kept (older one does not replace it); other truck kept; nothing needs review',
                {'server_day_P': d, 'needs_review': it}, d.get('585512') == 448100 and d.get('587198') == 418386 and not it)
            await close(A, B)
        # ---------------- review choices are confirmed ----------------
        if want('L1'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await edit_wo(B, 'W2', "w.po='PO-B-OLD'"); await ev(B, "const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()-600000;return 1")
            await edit_wo(A, 'W2', "w.po='PO-A'"); await settle(A); await reconnect(B)
            n = [x for x in await items(B) if x['open']][0]['n']
            T.cfg(fail_all=1)
            await ev(B, "cloudReport();document.querySelectorAll('#v955Sync details.v963-ref').forEach(d=>d.open=true);return 1"); await B.pg.click('#v955Sync button[data-how="mine"]'); await B.pg.wait_for_timeout(4000)
            mid = [x for x in await items(B) if x['n'] == n][0]; srv_mid = swo('W2')['po']
            (await ev(B, "cloudReport();document.querySelectorAll('#v955Sync details').forEach(d=>d.open=true);return 1")); dbl = await B.pg.locator('#v955Sync button[data-how="mine"]').count()
            T.cfg(fail_all=0); await ev(B, "cloud.fails={};cloudFlushNow();return 1"); await settle(B, 30000); await B.pg.wait_for_timeout(5000)
            end = [x for x in await items(B) if x['n'] == n][0]
            rec('L1', 'Phase 5', '"Use my change" while every save fails, then the connection recovers (button pressed twice)', 'while failing: stays "saving your choice" with the error, server unchanged; afterwards: confirmed, server has B\'s value',
                {'while_failing': {k: mid[k] for k in ('state', 'open', 'err')}, 'second_click_possible': dbl, 'server_while_failing': srv_mid, 'end': {k: end[k] for k in ('state', 'open', 'done')}, 'server_end': swo('W2')['po']},
                mid['state'] == 'pending' and mid['open'] and srv_mid == 'PO-A' and end['state'] == 'done' and not end['open'] and swo('W2')['po'] == 'PO-B-OLD')
            # L2 keep what is saved: checked against the server
            await edit_wo(B, 'W3', "w.po='x'")
            await settle(B)
            await close(A, B)
        if want('L2'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await ev(B, "const i=db.workorders.findIndex(x=>x.id==='W3');db.workorders[i].notes='B edit';save();cloudFlushNow();return 1")
            await ev(A, "db.workorders=db.workorders.filter(x=>x.id!=='W3');save();cloudFlushNow();return 1"); await settle(A)
            await reconnect(B); it = [x for x in await items(B) if x['open'] and x['kind'] == 'deleted']
            await ev(B, "cloudReport();document.querySelectorAll('#v955Sync details.v963-ref').forEach(d=>d.open=true);return 1"); await B.pg.click('#v955Sync button[data-how="mine"]'); await B.pg.wait_for_timeout(500); mid = [x for x in await items(B) if x['n'] == it[0]['n']][0]['state'] if it else None
            await settle(B, 20000); await B.pg.wait_for_timeout(4000); end = [x for x in await items(B) if it and x['n'] == it[0]['n']]
            rec('L2', 'Phase 5', 'B edited W3 offline, A deleted it; B chooses "Put my copy back"', 'B: "saving your choice" until the server has W3 again, then done; server has W3 with B\'s notes',
                {'item': it, 'state_right_after_click': mid, 'end': end, 'server_W3': swo('W3')}, bool(it) and mid in ('pending', 'done') and end and end[0]['state'] == 'done' and swo('W3') and swo('W3')['notes'] == 'B edit')
            await close(A, B)
        if want('L3'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await edit_wo(B, 'W2', "w.po='PO-B-OLD'"); await ev(B, "const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()-600000;return 1")
            await edit_wo(A, 'W2', "w.po='PO-A'"); await settle(A); await reconnect(B)
            n = [x for x in await items(B) if x['open']][0]['n']
            await B.ctx.set_offline(True); await ev(B, "cloudReport();document.querySelectorAll('#v955Sync details.v963-ref').forEach(d=>d.open=true);return 1"); await B.pg.click('#v955Sync button[data-how="mine"]'); await B.pg.wait_for_timeout(800)
            st_before = [x for x in await items(B) if x['n'] == n][0]['state']
            ctx = B.ctx; await B.pg.close(); await ctx.set_offline(False)
            B2 = await start(br, 'B', 'wade', 'uid-b', False, ctx); await settle(B2, 20000); await B2.pg.wait_for_timeout(6000)
            end = [x for x in await items(B2) if x['n'] == n][0]
            rec('L3', 'Phase 5', 'B chooses "Use my change" while offline, then closes the app; reopens online', 'choice survives the restart; once the server has B\'s value the item is confirmed',
                {'before_close': st_before, 'after_restart': {k: end[k] for k in ('state', 'open', 'done', 'err')}, 'server_po': swo('W2')['po']}, st_before == 'pending' and end['state'] == 'done' and swo('W2')['po'] == 'PO-B-OLD')
            await close(A, B2)
        if want('L4'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await edit_wo(B, 'W2', "w.po='PO-B-OLD'"); await ev(B, "const it=cloud.pending.get('westmore/db:workorders');it.t=v963Now()-600000;return 1")
            await edit_wo(A, 'W2', "w.po='PO-A'"); await settle(A); await reconnect(B)
            n = [x for x in await items(B) if x['open']][0]['n']
            await ev(B, "cloudReport();document.querySelectorAll('#v955Sync details.v963-ref').forEach(d=>d.open=true);return 1"); await B.pg.click('#v955Sync button[data-how="theirs"]'); await B.pg.wait_for_timeout(2500)
            end = [x for x in await items(B) if x['n'] == n][0]
            rec('L4', 'Phase 5', '"Keep what is saved"', 'confirmed after checking the database; server keeps PO-A; no write made', {'end': {k: end[k] for k in ('state', 'open', 'done')}, 'server_po': swo('W2')['po']}, end['state'] == 'done' and not end['open'] and swo('W2')['po'] == 'PO-A')
            await close(A, B)
        # ---------------- explicit deletion intent ----------------
        if want('D1'):
            seed([{'company': 'westmore', 'key': 'media:585512', 'value': MEDIA['585512']}, {'company': 'westmore', 'key': 'media:587198', 'value': MEDIA['587198']}]); A = await start(br, 'A', 'izzy', 'uid-a', True); await A.ev("cloudPullMedia('westmore').then(()=>1)")
            await ev(A, "const k=LSP+'westmore_equipment_media_v16';const o=JSON.parse(localStorage.getItem(k)||'{}');delete o['587198'];localStorage.setItem(k,JSON.stringify(o));return 1"); await settle(A); await A.pg.wait_for_timeout(800)
            rec('D1', 'Phase 2.1', 'A removes one truck\'s files during the session', 'that entry is deleted on the server (normal deletion still works); the other stays', {'server_587198': sv('media:587198'), 'server_585512': bool(sv('media:585512'))}, sv('media:587198') is None and bool(sv('media:585512')))
            await close(A)
        if want('D2'):
            seed([{'company': 'westmore', 'key': 'media:%d' % (585500 + i), 'value': [{'name': 'f%d.pdf' % i}]} for i in range(5)]); A = await start(br, 'A', 'izzy', 'uid-a', True); await A.ev("cloudPullMedia('westmore').then(()=>1)")
            await ev(A, "const k=LSP+'westmore_equipment_media_v16';localStorage.setItem(k,JSON.stringify({}));return 1"); await settle(A); await A.pg.wait_for_timeout(2500)
            left = sum(1 for i in range(5) if sv('media:%d' % (585500 + i))); q = await ev(A, "return V963Q.all().length")
            here = await ev(A, "return Object.keys(JSON.parse(localStorage.getItem(LSP+'westmore_equipment_media_v16')||'{}')).length")
            rec('D2', 'Phase 2.1', 'All 5 trucks\' file lists vanish from this computer at once', 'nothing deleted on the server; set aside (5); the lists come back on this computer', {'server_left': left, 'set_aside': q, 'back_here': here}, left == 5 and q >= 5 and here == 5)
            await close(A)
        if want('D3'):
            seed(); A = await start(br, 'A', 'izzy', 'uid-a', True)
            await ev(A, "const o=JSON.parse(localStorage.getItem('tms_cloud_outbox_v1')||'{}');o['westmore/db:leaseInv']={company:'westmore',key:'db:leaseInv',value:null,isLock:true,del:true,u:cloud.me};localStorage.setItem('tms_cloud_outbox_v1',JSON.stringify(o));return 1")
            ctx = A.ctx; await A.pg.close(); A2 = await start(br, 'A', 'izzy', 'uid-a', True, ctx); await settle(A2); await A2.pg.wait_for_timeout(2500)
            # Windows/slower machines: the restart uploads the empty seed lists in two waves ~3 s apart; wait until quiet for 3 s
            for _ in range(8):
                if await settle(A2, 20000):
                    await A2.pg.wait_for_timeout(3000)
                    if await A2.ev("cloud.pending.size===0&&!cloud._flushing"): break
            rec('D3', 'Phase 2.2', 'An older version left "delete the whole invoice list" waiting; the app restarts', 'not sent, set aside for diagnosis, invoices intact here and on the server, nothing waiting',
                {'server_invoices': len(sv('db:leaseInv') or []), 'here': await ev(A2, "return (db.leaseInv||[]).length"), 'set_aside': await ev(A2, "return V963Q.all().map(q=>q.key+': '+q.why)"), 'waiting': await ev(A2, "return [...cloud.pending.keys()]"), 'status': await status(A2)},
                len(sv('db:leaseInv') or []) == 12 and await ev(A2, "return (db.leaseInv||[]).length") == 12 and await ev(A2, "return V963Q.all().length") >= 1 and not await ev(A2, "return [...cloud.pending.keys()]"))
            await close(A2)
        # ---------------- recovery uses the latest server version ----------------
        if want('R1'):
            seed(); A, B = await pair(); await B.ctx.set_offline(True)
            await ev(A, "db.leaseInv.push({id:'liNEW',lessor:'Penske',kind:'Contract & Rental',no:'NEW1',total:1,lines:[]});save();cloudFlushNow();return 1"); await settle(A)
            await B.ctx.set_offline(False); await ev(B, "cloud.live=false;return 1")
            await ev(B, "delete db.leaseInv;db.workorders[0].notes='while missing';save();cloudFlushNow();return 1"); await settle(B); await B.pg.wait_for_timeout(2500)
            rec('R1', 'Phase 2.3', 'B\'s invoice list goes missing; B\'s cached copy is older than the server (A added an invoice B never received)', 'B recovers the server\'s latest list (13 invoices incl. the new one), not its older copy; B\'s work order save goes through',
                {'here': await ev(B, "return (db.leaseInv||[]).length"), 'has_new': await ev(B, "return (db.leaseInv||[]).some(x=>x.id==='liNEW')"), 'server': len(sv('db:leaseInv')), 'wo_saved': swo('W1')['notes']},
                await ev(B, "return (db.leaseInv||[]).length") == 13 and swo('W1')['notes'] == 'while missing')
            await close(A, B)
        if want('R2'):
            seed(); A = await start(br, 'A', 'izzy', 'uid-a', True)
            await settle(A); T.cfg(fail_reads=1)
            await ev(A, "delete db.leaseInv;save();return 1"); await settle(A); await A.pg.wait_for_timeout(2500); st1 = await status(A); here1 = await ev(A, "return (db.leaseInv||[]).length"); cf1 = await ev(A, "return Object.keys(cloud.cacheOnly||{})")
            T.cfg(fail_reads=0); await ev(A, "cloud.failN=0;cloudFlushNow();return 1")
            for _ in range(40):
                st2 = await status(A)
                if 'All changes saved' in st2: break
                await A.pg.wait_for_timeout(1000)
            rec('R2', 'Phase 2.3', 'Invoice list missing while the database cannot be reached, then it can', 'meanwhile: last received copy shown, flagged as a saved copy, status says the database cannot be reached; afterwards: latest version, normal status; server untouched',
                {'during': {'status': st1, 'here': here1, 'cache_flags': cf1}, 'after': {'status': st2, 'cache_flags': await ev(A, "return Object.keys(cloud.cacheOnly||{})")}, 'server': len(sv('db:leaseInv'))},
                here1 == 12 and cf1 == ['westmore/db:leaseInv'] and ('saved copy' in st1 or 'Cannot reach the database' in st1) and 'All changes saved' in st2 and not await ev(A, "return Object.keys(cloud.cacheOnly||{})") and len(sv('db:leaseInv')) == 12)
            await close(A)
        # ---------------- status wording ----------------
        if want('S1'):
            seed(); A = await start(br, 'A', 'izzy', 'uid-a', True)
            await A.ctx.set_offline(True); await edit_wo(A, 'W1', "w.notes='offline'"); await A.pg.wait_for_timeout(7000); s_off = await status(A)
            await A.ctx.set_offline(False); await ev(A, "cloudFlushNow();return 1"); await settle(A, 30000); s_on = await status(A)
            await ev(A, "cloudReport();return 1"); txt = await ev(A, "return document.getElementById('v955Sync').innerText")
            rec('S1', 'Phase 9', 'Status offline with a change, then back online; Sync details text', 'offline: "No internet connection — 1 change kept on this computer"; then "All changes saved"; Sync details shows no technical keys outside the administrator section',
                {'offline': s_off, 'online': s_on, 'details_mentions_db_colon': 'db:' in txt.split('Technical details')[0]}, 'No internet connection' in s_off and 'kept on this computer' in s_off and 'All changes saved' in s_on and 'db:' not in txt.split('Technical details')[0])
            await close(A)
        await br.close()
if __name__ == "__main__": asyncio.run(main())
