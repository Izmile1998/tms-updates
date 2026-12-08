"""1.0.968 work-order locks (owner's rule of 8 Dec 2026) against the REAL isolated test branch: real sign-ins
(izzy = master, wade, damon = standard users, stranger = made an Admin of the company for L9), the real app, real
live updates, the C3 server functions and guard. Separate browser contexts = separate computers.
usage: REAL_APP=http://localhost:8791/v968.html python3 tL968.py <label> [ids]"""
import asyncio, json, sys, time
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1] if len(sys.argv) > 1 else 'x'; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
OUT = f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/up/evidence/tL968_{LABEL}.json'; RES = []
CO = {'p_company': 'westmore'}
def want(i): return ONLY is None or i in ONLY
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated test branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:600], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-08', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
def rpc(email, fn, **a): return R.db('rpc-as', email, fn, json.dumps(dict(CO, **a)))
def reset_locks():
    for e in ('izzy@pcs.test', 'wade@pcs.test', 'damon@pcs.test', 'stranger@pcs.test'):
        rpc(e, 'wo_lock_release_mine')
        lost = rpc(e, 'wo_lock_lost').get('data') or []
        if lost: rpc(e, 'wo_lock_ack', p_n=[x['n'] for x in lost])
def seed():
    reset_locks()
    R.seed([{'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W1'), wo('W2'), wo('W3'), wo('W4')]},
            {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]}])
def srv_locks(): return {l['id']: l['name'] for l in (rpc('wade@pcs.test', 'wo_lock_list').get('data') or {}).get('locks', [])}
def swo(i): return next((w for w in (R.get('db:workorders') or []) if w['id'] == i), None)
async def until(pc, js, secs):
    t = time.time()
    while time.time() - t < secs:
        try:
            if await pc.js(js): return round(time.time() - t, 1)
        except Exception: pass
        await pc.pg.wait_for_timeout(400)
    return None
NOTICE = "const sh=document.getElementById('v13Notice');return sh&&!sh.hidden?((document.getElementById('v13NoticeHeading')||{}).textContent||'')+': '+((document.getElementById('v13NoticeMessage')||{}).textContent||''):''"
OKN = "const b=document.getElementById('v13NoticeOk');if(b)b.click();return 1"
def banner(i): return "const d=mdiWindows.get('wo-detail:%s');const n=d&&d.el.querySelector('.v16-wo-lock-note');return n?n.textContent:''" % i
def unlock_btn(i): return "const d=mdiWindows.get('wo-detail:%s');return !!(d&&d.el.querySelector('.v968-unlock'))" % i
async def opn(pc, i):
    await pc.js("if(!mdiWindows.has('workorders')){setRibbon('fleet');mdiOpen('workorders');}return 1"); await pc.pg.wait_for_timeout(300)
    await pc.js("TMSV9.openWO('%s');return 1" % i); await pc.pg.wait_for_timeout(1500)
async def cls(pc, i): await pc.js("mdiTryClose('wo-detail:%s',true);return 1" % i); await pc.pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        async def close(*pcs):
            for x in pcs:
                try: await x.ctx.close()
                except Exception: pass
        async def pc(n, e, ctx=None): return await R.PC(n, e).start(br, ctx=ctx)
        if want('L1') or want('L2') or want('L3') or want('L4'):
            seed(); D = await pc('Damon', 'damon@pcs.test'); W = await pc('Wade', 'wade@pcs.test')
            await opn(D, 'W1')
            held = srv_locks().get('W1')
            got = await until(W, "return !!v16LockOwner('W1')", 20)
            await opn(W, 'W1'); ban = await W.js(banner('W1')); wb = await W.js(unlock_btn('W1'))
            can = await W.js("return v16CanChangeWO('W1')"); n1 = await W.js(NOTICE); await W.js(OKN)
            dis = await W.js("const d=mdiWindows.get('wo-detail:W1');return [...d.el.querySelectorAll('button')].filter(b=>/detailEdit|detailDelete|detailService|detailComplete/.test(b.getAttribute('onclick')||'')).map(b=>b.disabled)")
            rec('L1', 'Damon opens W1; Wade opens W1', 'server lock = Damon; Wade gets view-only with "Damon Test has this open since <time>."; Edit/Delete/Service/Complete disabled; no Unlock button for Wade',
                {'server_lock': held, 'reached_wade_s': got, 'wade_banner': ban, 'wade_unlock_button': wb, 'wade_can_change': can, 'wade_notice': n1, 'buttons_disabled': dis},
                held == 'Damon Test' and got is not None and ban.startswith('Damon Test has this open since ') and not wb and can is False and dis and all(dis))
            if want('L2'):
                await D.js("TMSV9.detailEdit('W1');return 1"); await D.pg.wait_for_timeout(800)
                await D.ctx.set_offline(True); t0 = time.time()
                samples = []
                while time.time() - t0 < 66:
                    await W.pg.wait_for_timeout(11000)
                    samples.append({'s': round(time.time() - t0), 'server': srv_locks().get('W1'), 'wade_view_only': await W.js("return v16ReadOnlyWO('W1')"), 'wade_can_change': await W.js("return v16CanChangeWO('W1')")}); await W.js(OKN)
                await W.js("TMSV16.detailDelete('W1');return 1"); await W.pg.wait_for_timeout(600); dn = await W.js(NOTICE); await W.js(OKN)
                asked = await W.js("const y=document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmYes');if(y){document.querySelector('#v11ConfirmNo').click();return true}return false")
                # Wade's app is bypassed: W1 removed from his copy and saved (as an older app or a script could)
                await W.js("db.workorders=db.workorders.filter(x=>x.id!=='W1');save();cloudFlushNow();return 1"); await W.settle(); await W.pg.wait_for_timeout(2500)
                raw = await W.js(NOTICE); await W.js(OKN)
                still = swo('W1') is not None; wade_has = await W.js("return !!db.workorders.find(x=>x.id==='W1')")
                rec('L2', "Damon's computer is offline for 66 s while he has W1 open; Wade tries to delete W1 (button, then a raw save without W1)",
                    'the lock stays Damon\'s the whole time; Wade stays view-only; the Delete button is refused; the raw delete is not saved (W1 stays on the server and comes back on Wade\'s computer, with a notice)',
                    {'samples': samples, 'delete_notice': dn, 'delete_confirm_shown': asked, 'raw_delete_notice': raw, 'W1_on_server': still, 'W1_back_on_wade': wade_has},
                    all(x['server'] == 'Damon Test' and x['wade_view_only'] and x['wade_can_change'] is False for x in samples) and len(samples) >= 6 and 'open by Damon Test' in dn and not asked
                    and still and wade_has and 'not saved' in raw)
                await D.ctx.set_offline(False); await D.pg.wait_for_timeout(2000)
            if want('L3') or want('L4'):
                state = await D.ctx.storage_state()
                await D.ctx.close(); t0 = time.time()   # browser closed: nothing is sent
                await W.pg.wait_for_timeout(65000)
                s3 = srv_locks().get('W1'); w3 = await W.js("return v16ReadOnlyWO('W1')")
                rec('L3', "Damon closes the browser with W1 open (no sign-out); 65 s later", 'the lock is still Damon\'s; Wade still view-only',
                    {'after_s': round(time.time() - t0), 'server_lock': s3, 'wade_view_only': w3}, s3 == 'Damon Test' and w3 is True)
                # "PC restart": a new browser on the same computer (its stored data kept), Damon signs in again
                ctx = await br.new_context(viewport={'width': 1500, 'height': 900}, storage_state=state)
                D = await pc('Damon', 'damon@pcs.test', ctx)
                s4 = srv_locks().get('W1'); w4 = await W.js("return v16ReadOnlyWO('W1')")
                await opn(D, 'W1'); d_can = await D.js("return v16CanChangeWO('W1')"); d_ban = await D.js(banner('W1'))
                still_after_open = await W.js("return v16ReadOnlyWO('W1')")
                await cls(D, 'W1'); freed = await until(W, "return !v16LockOwner('W1')", 20); s5 = srv_locks().get('W1')
                w_can = await W.js("return v16CanChangeWO('W1')")
                rec('L4', "After a restart Damon signs in again: W1 still his; he opens W1 and closes it", 'still locked after the restart; Damon can edit (no banner); closing releases it; Wade can then edit',
                    {'server_after_restart': s4, 'wade_view_only_after_restart': w4, 'damon_can_change': d_can, 'damon_banner': d_ban, 'wade_view_only_while_damon_has_it': still_after_open,
                     'released_reached_wade_s': freed, 'server_after_close': s5, 'wade_can_change_after': w_can},
                    s4 == 'Damon Test' and w4 is True and d_can is True and not d_ban and still_after_open is True and freed is not None and s5 is None and w_can is True)
                await cls(W, 'W1')
            await close(D, W)
        if want('L5'):
            seed(); D1 = await pc('Damon-PC1', 'damon@pcs.test'); W = await pc('Wade', 'wade@pcs.test')
            await opn(D1, 'W2'); await D1.ctx.set_offline(True)   # PC 1 drops off with W2 open
            D2 = await pc('Damon-PC2', 'damon@pcs.test')        # Damon signs in on another computer
            a = srv_locks().get('W2'); await opn(D2, 'W2'); d2_can = await D2.js("return v16CanChangeWO('W2')")
            await cls(D2, 'W2'); freed = await until(W, "return !v16LockOwner('W2')", 20)
            rec('L5', 'Damon has W2 open on PC 1 (offline); he signs in on PC 2, opens W2 and closes it', 'PC 2 can edit it (same account); closing it on PC 2 releases the lock; Wade sees it free',
                {'server_before': a, 'pc2_can_change': d2_can, 'released_reached_wade_s': freed, 'server_after': srv_locks().get('W2')}, a == 'Damon Test' and d2_can is True and freed is not None and srv_locks().get('W2') is None)
            await close(D1, D2, W)
        if want('L6'):
            seed(); D = await pc('Damon', 'damon@pcs.test'); W = await pc('Wade', 'wade@pcs.test')
            await opn(D, 'W3'); await opn(D, 'W4'); a = dict(srv_locks())
            await D.js("logoutFinish();return 1"); await D.pg.wait_for_timeout(3000)
            freed = await until(W, "return !v16LockOwner('W3')&&!v16LockOwner('W4')", 20)
            rec('L6', 'Damon has W3 and W4 open and signs out', 'both locks released; Wade sees both free',
                {'server_before': a, 'server_after': srv_locks(), 'released_reached_wade_s': freed}, a.get('W3') == 'Damon Test' and a.get('W4') == 'Damon Test' and not srv_locks() and freed is not None)
            await close(D, W)
        if want('L7') or want('L8') or want('L9'):
            seed(); D = await pc('Damon', 'damon@pcs.test'); I = await pc('Izzy', 'izzy@pcs.test'); W = await pc('Wade', 'wade@pcs.test')
            if want('L7'):
                await opn(D, 'W1'); await until(I, "return !!v16LockOwner('W1')", 20)
                await opn(I, 'W1'); ib = await I.js(unlock_btn('W1')); iban = await I.js(banner('W1'))
                await I.js("mdiWindows.get('wo-detail:W1').el.querySelector('.v968-unlock').click();return 1"); await I.pg.wait_for_timeout(500)
                q = await I.js("const s=document.getElementById('v11ConfirmShade');return s&&!s.hidden?document.getElementById('v11ConfirmText').textContent:''")
                await I.js("document.getElementById('v11ConfirmYes').click();return 1"); await I.pg.wait_for_timeout(2500)
                i_can = await I.js("return v16CanChangeWO('W1')"); i_ban = await I.js(banner('W1')); s = srv_locks().get('W1')
                d_ro = await until(D, "return v16ReadOnlyWO('W1')", 15); dn = await D.js(NOTICE); await D.js(OKN)
                log = (rpc('izzy@pcs.test', 'wo_lock_log_list').get('data') or [])[:1]
                rec('L7', 'Master unlocks W1 (held by Damon) from the banner', 'Unlock button only for the master; question "Unlock Work Order #W1 held by Damon Test?"; lock moves to the master, W1 opens for editing; the unlock is logged; Damon is told',
                    {'izzy_banner': iban, 'unlock_button': ib, 'question': q, 'izzy_can_change': i_can, 'izzy_banner_after': i_ban, 'server_lock': s, 'damon_view_only_s': d_ro, 'damon_notice': dn, 'log': log},
                    ib and q == 'Unlock Work Order #W1 held by Damon Test?' and i_can is True and not i_ban and s == 'Izzy Test' and d_ro is not None
                    and 'Izzy Test unlocked Work Order #W1. Your unsaved changes were not kept.' in dn and log and log[0]['id'] == 'W1' and log[0]['by'] == 'Izzy Test' and log[0]['from'] == 'Damon Test')
                await cls(I, 'W1'); await cls(D, 'W1')
            if want('L8'):
                await opn(D, 'W2'); await until(I, "return !!v16LockOwner('W2')", 20)
                await I.js("TMSV9.management('locks');return 1"); await I.pg.wait_for_timeout(2500)
                rows = await I.js("return [...document.querySelectorAll('#v968Locks tr[data-wo]')].map(r=>[...r.cells].map(c=>c.textContent))")
                await I.js("document.querySelector('#v968Locks tr[data-wo=\"W2\"] .v968-unlock').click();return 1"); await I.pg.wait_for_timeout(500)
                q = await I.js("const s=document.getElementById('v11ConfirmShade');return s&&!s.hidden?document.getElementById('v11ConfirmText').textContent:''")
                await I.js("document.getElementById('v11ConfirmYes').click();return 1"); await I.pg.wait_for_timeout(3000)
                opened = await I.js("return mdiWindows.has('wo-detail:W2')&&v16CanChangeWO('W2')"); s = srv_locks().get('W2')
                after = await I.js("return [...document.querySelectorAll('#v968Locks tr[data-wo]')].map(r=>[...r.cells].map(c=>c.textContent))")
                unl = await I.js("return [...document.querySelectorAll('#v968Locks table')[1].querySelectorAll('tbody tr')].slice(0,2).map(r=>[...r.cells].map(c=>c.textContent))")
                rec('L8', 'Master unlocks W2 from Management > Locked work orders', 'the list shows W2, unit, Damon Test, since; Unlock asks the question; lock moves to the master; W2 opens for editing; the list and the recent unlocks update',
                    {'rows_before': rows, 'question': q, 'opened_editable': opened, 'server_lock': s, 'rows_after': after, 'recent_unlocks': unl},
                    any(r[0] == '#W2' and r[1] == '585512' and r[2] == 'Damon Test' for r in rows) and q == 'Unlock Work Order #W2 held by Damon Test?' and opened is True and s == 'Izzy Test'
                    and any(r[0] == '#W2' and r[2] == 'Izzy Test' for r in after) and unl and unl[0][1] == '#W2')
                await cls(I, 'W2'); await cls(D, 'W2')
            if want('L9'):
                await opn(D, 'W3'); await until(W, "return !!v16LockOwner('W3')", 20); await opn(W, 'W3')
                wb = await W.js(unlock_btn('W3')); wr = rpc('wade@pcs.test', 'wo_lock_unlock', p_wo='W3')
                wtab = await W.js("return !!document.querySelector('.t-locks')")
                # the Admin entry for stranger@pcs.test is added to the test branch's user list with SQL before this run (the list there
                # already holds duplicate e-mails from earlier tests, so the app refuses to save it) and removed afterwards
                A = await pc('Admin', 'stranger@pcs.test'); await opn(A, 'W3')
                ab = await A.js(unlock_btn('W3')); ar = rpc('stranger@pcs.test', 'wo_lock_unlock', p_wo='W3'); aro = await A.js("return v16ReadOnlyWO('W3')")
                arole = await A.js("return [v9IsAdm(), v9IsMaster()]"); await close(A)
                s = srv_locks().get('W3')
                rec('L9', 'Wade (standard) and an Admin of the company try to unlock W3 held by Damon', 'no Unlock button for either, no Locked work orders tab for Wade; the server refuses both; the lock stays Damon\'s',
                    {'wade_button': wb, 'wade_tab': wtab, 'wade_server_answer': wr, 'admin_is_admin_not_master': arole, 'admin_view_only': aro, 'admin_button': ab, 'admin_server_answer': ar, 'server_lock': s},
                    not wb and not wtab and 'only the master' in json.dumps(wr) and aro is True and not ab and 'only the master' in json.dumps(ar) and s == 'Damon Test')
                await cls(D, 'W3')
            await close(D, I, W)
        if want('L10'):
            seed(); D = await pc('Damon', 'damon@pcs.test'); I = await pc('Izzy', 'izzy@pcs.test')
            await opn(D, 'W3'); await D.ctx.set_offline(True)
            await D.js("const w=db.workorders.find(x=>x.id==='W3');w.notes='damon offline';w.po='PO-D';save();return 1")
            pend = await D.js("return cloud.pending.size")
            await until(I, "return !!v16LockOwner('W3')", 20); await opn(I, 'W3')
            await I.js("mdiWindows.get('wo-detail:W3').el.querySelector('.v968-unlock').click();return 1"); await I.pg.wait_for_timeout(400)
            await I.js("document.getElementById('v11ConfirmYes').click();return 1"); await I.pg.wait_for_timeout(2000)
            await I.js("const w=db.workorders.find(x=>x.id==='W3');w.notes='master save';save();cloudFlushNow();return 1"); await I.settle(); await I.pg.wait_for_timeout(1500)
            await cls(I, 'W3'); m_srv = swo('W3')
            await D.ctx.set_offline(False); await D.pg.wait_for_timeout(2000); await D.js("cloudFlushNow();return 1"); await D.settle(30000); await D.pg.wait_for_timeout(4000)
            dn = await D.js(NOTICE); await D.js(OKN); await D.settle(); await D.pg.wait_for_timeout(2000)
            s = swo('W3'); dl = await D.js("const w=db.workorders.find(x=>x.id==='W3');return [w.notes,w.po]")
            items = [i for i in await D.items() if i['open']]
            rec('L10', 'Damon edits W3 offline (notes, PO; not yet on the server); the master unlocks W3, saves notes "master save" and closes it; Damon comes back online',
                'the master\'s save stays; Damon\'s old changes are dropped everywhere (server and his computer); he sees "Izzy Test unlocked Work Order #W3. Your unsaved changes were not kept."; no review item',
                {'damon_waiting_before': pend, 'server_after_master': [m_srv['notes'], m_srv['po']], 'server_final': [s['notes'], s['po']], 'damon_final': dl, 'damon_notice': dn, 'damon_review_items': items},
                [s['notes'], s['po']] == ['master save', ''] and dl == ['master save', ''] and 'Izzy Test unlocked Work Order #W3. Your unsaved changes were not kept.' in dn and not items)
            await close(D, I)
        if want('L11'):
            outs = []
            for run in range(3):
                seed(); A = await pc('Wade', 'wade@pcs.test'); B = await pc('Damon', 'damon@pcs.test')
                await asyncio.gather(A.js("db.workorders=db.workorders.filter(x=>x.id!=='W2');save();cloudFlushNow();return 1"),
                                     B.js("db.workorders.find(x=>x.id==='W2').notes='damon edit';save();cloudFlushNow();return 1"))
                for x in (A, B): await x.settle()
                await A.pg.wait_for_timeout(5000)
                na = await A.js(NOTICE); nb = await B.js(NOTICE)
                srv = [w['id'] for w in (R.get('db:workorders') or [])]; onA = await A.js("return db.workorders.map(w=>w.id)"); onB = await B.js("return db.workorders.map(w=>w.id)")
                w2 = swo('W2'); itB = [i for i in await B.items() if i['open']]
                deleted = 'W2' not in srv
                told = ('not saved' in nb) if deleted else ('not saved' in na or (w2 or {}).get('notes') == 'damon edit')
                outs.append({'run': run + 1, 'server_ids': srv, 'wade_ids': onA, 'damon_ids': onB, 'W2_notes': (w2 or {}).get('notes'), 'wade_notice': na, 'damon_notice': nb, 'damon_review': itB,
                             'ok': onA == srv and onB == srv and 'W1' in srv and 'W3' in srv and (deleted and 'not saved' in nb or (not deleted and (w2 or {}).get('notes') == 'damon edit'))})
                await close(A, B)
            rec('L11', 'Old F5 race, 3 runs: Wade deletes W2 while Damon saves a change to W2 at the same moment (no window open)', 'the server lets only one of them through; both computers agree; whoever lost is told ("… was not saved"), nothing is dropped silently',
                outs, all(o['ok'] for o in outs))
        if want('L13'):
            outs = []
            for run in range(3):
                seed(); D = await pc('Damon', 'damon@pcs.test'); W = await pc('Wade', 'wade@pcs.test')
                for x in (D, W): await x.js("if(!mdiWindows.has('workorders')){setRibbon('fleet');mdiOpen('workorders');}return 1")
                await asyncio.gather(D.js("TMSV9.openWO('W1');return 1"), W.js("TMSV9.openWO('W1');return 1"))
                await D.pg.wait_for_timeout(4000)
                ed = {x.name: await x.js("return v16CanChangeWO('W1')") for x in (D, W)}
                ban = {x.name: await x.js(banner('W1')) for x in (D, W)}
                holder = srv_locks().get('W1')
                win = [n for n, v in ed.items() if v]
                outs.append({'run': run + 1, 'editable': ed, 'banner': ban, 'server_holder': holder,
                             'ok': len(win) == 1 and holder == win[0] + ' Test' and all((ban[n] == '') == (n in win) for n in ed)})
                for x in (D, W): await cls(x, 'W1')
                await close(D, W)
            rec('L13', 'Damon and Wade open W1 at the same instant, 3 runs', 'exactly one can edit (the server holder); the other sees the banner and cannot edit', outs, all(o['ok'] for o in outs))
        if want('L12'):
            seed(); D = await pc('Damon', 'damon@pcs.test'); W = await pc('Wade', 'wade@pcs.test')
            await opn(D, 'W4'); await until(W, "return !!v16LockOwner('W4')", 20)
            # an older app / a script on Wade's account writes the list directly to the database, without W4 and with W1 changed
            r = await W.js("""return (async()=>{const q=await cloud.sb.from('kv_store').select('value,updated_at').eq('company','westmore').eq('key','db:workorders').single();
              const v=q.data.value.filter(x=>x.id!=='W4').map(x=>x.id==='W1'?{...x,notes:'wade direct'}:x);
              const u=await cloud.sb.from('kv_store').update({value:v,updated_at:new Date().toISOString()}).eq('company','westmore').eq('key','db:workorders').select();
              return {error:u.error&&u.error.message,ids:(u.data&&u.data[0]&&u.data[0].value||[]).map(x=>x.id)};})()""")
            await W.pg.wait_for_timeout(1500)
            rec('L12', 'Server guard: Wade\'s account writes the work-order list straight to the database (bypassing the app) without W4, which Damon has open, and with W1 changed',
                'the database keeps W4 as it was; the W1 change (not locked) goes through', {'answer': r, 'W4_on_server': swo('W4') is not None, 'W1_notes': (swo('W1') or {}).get('notes')},
                not r.get('error') and swo('W4') is not None and 'W4' in r.get('ids', []) and (swo('W1') or {}).get('notes') == 'wade direct')
            await cls(D, 'W4'); await close(D, W)
        reset_locks()
        await br.close()
if __name__=='__main__': asyncio.run(main())
