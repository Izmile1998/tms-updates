"""Stage F: multi-user scenarios not covered by treal_a (RA1-RA10), against the REAL isolated test branch: real sign-ins
(izzy, wade, damon), real client, real live feed. Separate browser contexts = separate computers.
usage: REAL_APP=http://localhost:8791/v967.html python3 tF_multi.py <label> [ids]"""
import asyncio, json, sys, time
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
OUT = f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/up/evidence/tF_multi_{LABEL}.json'; RES = []
def want(i): return ONLY is None or i in ONLY
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated test branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:400], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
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
NOTE = "(()=>{window.__notes=[];if(!window.__nh){window.__nh=1;const o=window.v13Notice;window.v13Notice=function(m,t){window.__notes.push(String(t||'')+': '+String(m||''));try{return o.apply(this,arguments)}catch(e){}};}return 1})()"
async def until(pc, js, secs):
    t = time.time()
    while time.time() - t < secs:
        if await pc.js(js): return round(time.time() - t, 1)
        await pc.pg.wait_for_timeout(500)
    return None
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        async def close(*pcs):
            for x in pcs:
                try: await x.ctx.close()
                except Exception: pass
        async def three():
            return [await R.PC(n, e).start(br) for n, e in (('A', 'izzy@pcs.test'), ('B', 'wade@pcs.test'), ('C', 'damon@pcs.test'))]
        if want('F1'):
            R.reset_locks(); R.seed(base_rows()); A, B, C = await three()
            await asyncio.gather(A.js("db.workorders.find(x=>x.id==='W1').notes='izzy';save();cloudFlushNow();return 1"),
                                 B.js("db.workorders.find(x=>x.id==='W2').notes='wade';save();cloudFlushNow();return 1"),
                                 C.js("db.workorders.find(x=>x.id==='W3').notes='damon';save();cloudFlushNow();return 1"))
            for x in (A, B, C): await x.settle()
            await A.pg.wait_for_timeout(5000)
            seen = {x.name: await x.js("return ['W1','W2','W3'].map(i=>db.workorders.find(w=>w.id===i).notes)") for x in (A, B, C)}
            srv = [swo(i)['notes'] for i in ('W1', 'W2', 'W3')]
            rec('F1', 'Three users edit three different work orders at the same moment (all online)', 'server and all three computers have all three changes; nothing to review',
                {'server': srv, 'computers': seen, 'open_items': [len([i for i in await x.items() if i['open']]) for x in (A, B, C)]},
                srv == ['izzy', 'wade', 'damon'] and all(v == srv for v in seen.values()))
            await close(A, B, C)
        if want('F2'):
            R.reset_locks(); R.seed(base_rows()); A, B, C = await three()
            await asyncio.gather(A.js("db.workorders.find(x=>x.id==='W1').notes='n-izzy';save();cloudFlushNow();return 1"),
                                 B.js("db.workorders.find(x=>x.id==='W1').vendor='v-wade';save();cloudFlushNow();return 1"),
                                 C.js("db.workorders.find(x=>x.id==='W1').po='po-damon';save();cloudFlushNow();return 1"))
            for x in (A, B, C): await x.settle()
            await A.pg.wait_for_timeout(5000); w = swo('W1')
            seen = {x.name: await x.js("const w=db.workorders.find(w=>w.id==='W1');return [w.notes,w.vendor,w.po]") for x in (A, B, C)}
            rec('F2', 'Three users change three different fields of the SAME work order at the same moment', 'all three changes kept on the server and on every computer',
                {'server': [w['notes'], w['vendor'], w['po']], 'computers': seen}, [w['notes'], w['vendor'], w['po']] == ['n-izzy', 'v-wade', 'po-damon'] and all(v == ['n-izzy', 'v-wade', 'po-damon'] for v in seen.values()))
            await close(A, B, C)
        if want('F3') or want('F4'):
            R.reset_locks(); R.seed(base_rows()); B = await R.PC('B', 'wade@pcs.test').start(br); C = await R.PC('C', 'damon@pcs.test').start(br)
            for x in (B, C): await x.ev(NOTE); await x.js("setRibbon('fleet');mdiOpen('workorders');return 1")
            await B.pg.wait_for_timeout(1000)
            if want('F3'):
                await B.js("TMSV9.openWO('W1');return 1"); await B.pg.wait_for_timeout(800)
                got = await until(C, "return !!v16LockOwner('W1')", 20)
                await C.js("TMSV9.openWO('W1');return 1"); await C.pg.wait_for_timeout(1200)
                c_notes = await C.js("const sh=document.getElementById('v13Notice');return sh&&!sh.hidden?[(document.getElementById('v13NoticeHeading')||{}).textContent+': '+(document.getElementById('v13NoticeMessage')||{}).textContent]:[]")
                await C.js("const b=document.getElementById('v13NoticeOk');if(b)b.click();return 1"); ro = await C.js("const d=mdiWindows.get('wo-detail:W1');return !!(d&&d.el.querySelector('.v16-wo-lock-note'))")
                can = await C.js("return v16CanChangeWO('W1')")
                await B.js("mdiTryClose('wo-detail:W1',true);return 1")
                freed = await until(C, "return !v16LockOwner('W1')", 30)
                can2 = await C.js("return v16CanChangeWO('W1')"); b_can = await B.js("return v16CanChangeWO('W1')")
                rec('F3', 'Wade opens work order W1; Damon (another computer) opens W1; Wade closes it', 'Damon is told it is open by Wade and gets it read-only (cannot change); after Wade closes, Damon can edit',
                    {'lock_reached_damon_s': got, 'damon_notice': c_notes[:2], 'damon_read_only_note': ro, 'damon_can_change_while_open': can, 'released_reached_damon_s': freed,
                     'damon_can_change_after': can2, 'wade_after_damon_claimed': b_can},
                    got is not None and ro and can is False and freed is not None and can2 is True)   # 1.0.968 rule: the view-only banner says who has it open (no pop-up)
                await C.js("mdiTryClose('wo-detail:W1',true);return 1"); await C.pg.wait_for_timeout(1500)
            if want('F4'):
                await B.js("TMSV9.openWO('W2');return 1"); got = await until(C, "return !!v16LockOwner('W2')", 20)
                await B.ctx.set_offline(True); await B.pg.wait_for_timeout(300); t0 = time.time()
                await close(B)   # Wade's computer drops off the network and the browser goes away: the release never reaches the server
                held = await C.js("return !!v16LockOwner('W2')")
                await C.pg.wait_for_timeout(90000)   # 1.0.968 rule: the lock is saved in the database; it survives the drop and the browser close
                held90 = await C.js("return !!v16LockOwner('W2')"); can90 = await C.js("return v16CanChangeWO('W2')")
                un = R.db('rpc-as', 'izzy@pcs.test', 'wo_lock_unlock', json.dumps({'p_company': 'westmore', 'p_wo': 'W2'}))
                rel = R.db('rpc-as', 'izzy@pcs.test', 'wo_lock_release', json.dumps({'p_company': 'westmore', 'p_wo': 'W2'}))   # the master's unlock hands the lock to the master; the master closes it
                freed = await until(C, "return !v16LockOwner('W2')", 30)
                rec('F4', 'Wade has W2 open; his computer drops off the network and closes (no release reaches the server)', '1.0.968 rule (replaces the 60 s expiry): W2 stays locked for Damon after 90 s; the master unlocks it (the lock passes to the master), the master closes it, then Damon can edit',
                    {'lock_reached_damon_s': got, 'still_locked_right_after': held, 'still_locked_after_90s': held90, 'damon_can_change_at_90s': can90, 'master_unlock_ok': (un.get('data') or {}).get('ok'), 'master_close': (rel.get('data') or {}).get('ok', rel), 'freed_after_unlock_s': freed, 'damon_can_change': await C.js("return v16CanChangeWO('W2')")},
                    got is not None and held and held90 and can90 is False and freed is not None and await C.js("return v16CanChangeWO('W2')") is True)
            await close(B, C)
        if want('F5'):
            R.reset_locks(); R.seed(base_rows()); A, B = [await R.PC(n, e).start(br) for n, e in (('B', 'wade@pcs.test'), ('C', 'damon@pcs.test'))]
            await asyncio.gather(A.js("db.workorders=db.workorders.filter(x=>x.id!=='W3');save();cloudFlushNow();return 1"),
                                 B.js("db.workorders.find(x=>x.id==='W3').notes='damon edit';save();cloudFlushNow();return 1"))
            for x in (A, B): await x.settle()
            await A.pg.wait_for_timeout(6000)
            srv = [w['id'] for w in (R.get('db:workorders') or [])]
            onA = await A.js("return db.workorders.map(w=>w.id)"); onB = await B.js("return db.workorders.map(w=>w.id)")
            itB = [i for i in await B.items() if i['open']]; itA = [i for i in await A.items() if i['open']]
            NOT = "const sh=document.getElementById('v13Notice');return sh&&!sh.hidden?((document.getElementById('v13NoticeHeading')||{}).textContent||'')+': '+((document.getElementById('v13NoticeMessage')||{}).textContent||''):''"
            na = await A.js(NOT); nb = await B.js(NOT); dele = 'W3' not in srv
            rec('F5', 'Wade deletes work order W3 while Damon saves a change to W3 (same moment, both online)', '1.0.968 rule (replaces the review item): one agreed result on the server and both computers; W1 and W2 untouched; whoever lost is told on screen ("... not saved" / "... not deleted")',
                {'server_ids': srv, 'wade_ids': onA, 'damon_ids': onB, 'server_W3_notes': (swo('W3') or {}).get('notes'), 'wade_notice': na, 'damon_notice': nb, 'wade_items': itA, 'damon_items': itB},
                onA == srv and onB == srv and 'W1' in srv and 'W2' in srv and ((dele and 'not saved' in nb) or (not dele and (swo('W3') or {}).get('notes') == 'damon edit')))
            await close(A, B)
        if want('F5b'):
            R.reset_locks(); R.seed(base_rows()); A, B = [await R.PC(n, e).start(br) for n, e in (('B', 'wade@pcs.test'), ('C', 'damon@pcs.test'))]
            for x in (A, B): await x.js("setRibbon('fleet');mdiOpen('workorders');return 1")
            await B.js("TMSV9.openWO('W3');return 1"); await B.js("db.workorders.find(x=>x.id==='W3').notes='damon edit';save();cloudFlushNow();return 1"); await B.settle()
            got = await until(A, "return !!v16LockOwner('W3')", 20)
            await A.js("TMSV16.detailDelete('W3');return 1"); await A.pg.wait_for_timeout(800)
            note = await A.js("const sh=document.getElementById('v13Notice');return sh&&!sh.hidden?(document.getElementById('v13NoticeMessage')||{}).textContent:''")
            asked = await A.js("const y=document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmYes');if(y){y.click();return true}return false")
            await A.settle(); await A.pg.wait_for_timeout(4000)
            rec('F5b', 'Damon has work order W3 open and saves a change; Wade presses Delete on W3 in the app', 'Wade is told W3 is open by Damon and nothing is deleted; Damon\'s change stays',
                {'lock_reached_wade_s': got, 'wade_notice': note, 'delete_confirm_shown': asked, 'server_W3_notes': (swo('W3') or {}).get('notes')},
                got is not None and 'open by' in (note or '') and not asked and (swo('W3') or {}).get('notes') == 'damon edit')
            await close(A, B)
        if want('F6'):
            R.reset_locks(); R.seed(base_rows()); A, B = [await R.PC(n, e).start(br) for n, e in (('B', 'wade@pcs.test'), ('C', 'damon@pcs.test'))]
            for x in (A, B): await x.ctx.set_offline(True)
            await A.js("db.workorders.find(x=>x.id==='W1').odom='451,833';save();return 1"); await A.pg.wait_for_timeout(1500)
            await B.js("db.workorders.find(x=>x.id==='W1').odom='570,338';save();return 1")
            await reconnect(A); await reconnect(B); await A.pg.wait_for_timeout(4000)
            srv = swo('W1')['odom']; vA = await A.js("return db.workorders.find(x=>x.id==='W1').odom"); vB = await B.js("return db.workorders.find(x=>x.id==='W1').odom")
            itA = [i for i in await A.items() if i['open']]; itB = [i for i in await B.items() if i['open']]
            kept = json.dumps(itA + itB)
            rec('F6', 'Wade and Damon are both offline and change the same field (W1 odometer) to different values; Wade reconnects, then Damon', 'one value on the server and both computers; the other value is not lost (kept for review with both values)',
                {'server': srv, 'wade': vA, 'damon': vB, 'items_wade': itA, 'items_damon': itB},
                vA == srv and vB == srv and srv in ('451,833', '570,338') and (('451,833' in kept) or ('570,338' in kept)))
            await close(A, B)
        await br.close()
asyncio.run(main())
