"""Data-safety regression suite (review items S-01..S-12). Two separate browser profiles = two computers, against the
local kv_store stand-in. Runs unchanged against any build: TMS_URL=<test copy> python3 tsafety.py <label>"""
import asyncio, json, os, sys, time
import tmulti as T
from playwright.async_api import async_playwright
LABEL = sys.argv[1] if len(sys.argv) > 1 else 'run'
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tsafety_{LABEL}.json'; SHOT = f'C:/Users/USER/Desktop/PCS/up/evidence/shots_{LABEL}/'
os.makedirs(SHOT, exist_ok=True)
RES = []
def rec(sid, item, name, expected, actual, ok):
    RES.append({'id': sid, 'review_item': item, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(sid, 'PASS' if ok else 'FAIL', item, name, '|', json.dumps(actual)[:260], flush=True)
    json.dump(RES, open(OUT, 'w'), indent=1)
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-05', 'notes': 'orig', 'vendor': 'V0', 'po': '', 'odom': '', 'problem': 'orig problem',
         'lines': [{'code': 'L1', 'description': 'Audit line', 'qty': 1, 'rate': 100}], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
TRUCKS = [{'truck': '585512', 'status': 'Active', 'make': 'Volvo', 'model': 'VNL', 'year': '2023'}, {'truck': '587198', 'status': 'Active', 'make': 'Volvo', 'model': 'VNL', 'year': '2023'}]
def seed(wos, extra=None):
    rows = [{'company': 'westmore', 'key': 'db:workorders', 'value': wos, 'updated_by': 'seed', 'updated_at': '2026-12-05T10:00:00.000Z'},
            {'company': 'westmore', 'key': 'trucks', 'value': TRUCKS, 'updated_by': 'seed', 'updated_at': '2026-12-05T10:00:00.000Z'}]
    T.cfg(reset=1, delay=60, echo_delay=150, lose_next=0, fail_all=0, race_next=0, late_full_select=0, rows=rows + (extra or []))
def row(key):
    for r in T.http('/dump')['rows']:
        if r['key'] == key: return r['value']
    return None
def swo(i):
    for w in row('db:workorders') or []:
        if w.get('id') == i: return w
    return None
async def settle(pc, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        if await pc.ev("cloud.pending.size===0&&!cloud._flushing"): return True
        await pc.pg.wait_for_timeout(250)
    return False
async def ev(pc, js): return await pc.ev("(()=>{" + js + "})()")
async def edit(pc, i, js):  # change one work order in this computer's data and save it, the way the app does
    return await pc.ev("(()=>{const w=db.workorders.find(x=>x.id===" + json.dumps(i) + ");if(!w)return 'missing';" + js + ";save();cloudFlushNow();return 'ok'})()")
async def status(pc): return await pc.ev("(document.getElementById('cloudStat')||{}).textContent||''")
async def reviews(pc): return await pc.ev("(()=>{try{return JSON.parse(localStorage.getItem('tms_sync_review_v1_westmore')||'[]')}catch(e){return []}})()")
async def start(br, name, user, uid, admin=False, ctx=None):
    return await T.PC(name, user, uid, admin=admin).start(br, ctx)
async def restart(br, pc, user=None, uid=None):
    ctx = pc.ctx; await pc.pg.close()
    return await start(br, pc.name, user or pc.user, uid or pc.uid, pc.admin, ctx)
def want(n): return ONLY is None or n in ONLY

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        async def pair():
            A = await start(br, 'A', 'izzy', 'uid-a', True); B = await start(br, 'B', 'wade', 'uid-b'); return A, B
        async def close(*pcs):
            for pc in pcs:
                try: await pc.ctx.close()
                except Exception: pass

        if want('G1'):  # S-01
            seed([wo('SAF-1x')]); A, B = await pair()
            T.cfg(race_next=7)
            await ev(A, "db.workorders.push(" + json.dumps(wo('SAF-1')) + ");save();cloudFlushNow();return 1")
            await settle(A, 30000); await A.pg.wait_for_timeout(1500)
            ids = [w['id'] for w in row('db:workorders')]; races = T.http('/dump')['stats'].get('race', 0)
            miss = [f'RACE-{i}' for i in range(1, races + 1) if f'RACE-{i}' not in ids]
            rec('G1', 'S-01', 'Seven other saves to the same list while one computer saves (6 compare failures and more)', 'new record saved and every competitor record kept; no overwrite without version check',
                {'competitor_saves': races, 'missing_competitor_records': miss, 'new_record_on_server': 'SAF-1' in ids, 'status_A': await status(A)}, 'SAF-1' in ids and not miss and races >= 7)
            await close(A, B)

        if want('G2a'):  # S-02
            seed([wo('SAF-2')]); A, B = await pair()
            await B.ctx.set_offline(True)
            await edit(B, 'SAF-2', "w.po='B-OFFLINE'"); await B.pg.wait_for_timeout(800)
            st_off = await status(B)
            await B.pg.close()
            await edit(A, 'SAF-2', "w.notes='A-NOTES'"); await settle(A)
            await B.ctx.set_offline(False)
            B = await start(br, 'B', 'wade', 'uid-b', False, B.ctx)
            await B.pg.wait_for_timeout(1200); await settle(B); await B.pg.wait_for_timeout(800)
            s = swo('SAF-2'); bl = await B.ev("JSON.stringify(db.workorders.find(x=>x.id==='SAF-2'))")
            rec('G2a', 'S-02', 'Offline edit (PO) + restart while another computer changed Notes', "server: PO from B and Notes from A; B shows the same",
                {'status_while_offline': st_off, 'server_po': s.get('po'), 'server_notes': s.get('notes'), 'B_local': json.loads(bl)}, s.get('po') == 'B-OFFLINE' and s.get('notes') == 'A-NOTES' and json.loads(bl).get('notes') == 'A-NOTES')
            await close(A, B)

        if want('G2b'):  # S-06 before flush
            seed([wo('SAF-3')]); A, B = await pair()
            await ev(B, "const w=db.workorders.find(x=>x.id==='SAF-3');w.po='X';save();w.po='';save();return 1")
            await B.pg.wait_for_timeout(2500); await settle(B)
            s = swo('SAF-3'); bl = await B.ev("db.workorders.find(x=>x.id==='SAF-3').po")
            rec('G2b', 'S-06', 'Change PO and change it back before the upload starts', "server and screen both have the original (empty) PO",
                {'server_po': s.get('po'), 'B_po': bl, 'B_pending': await B.ev('cloud.pending.size')}, s.get('po') == '' and bl == '')
            await close(A, B)

        if want('G2c'):  # S-06 in flight
            seed([wo('SAF-3b')]); A, B = await pair(); T.cfg(delay=700)
            await ev(B, "const w=db.workorders.find(x=>x.id==='SAF-3b');w.po='Y';save();cloudFlushNow();return 1")
            await B.pg.wait_for_timeout(300)
            await ev(B, "const w=db.workorders.find(x=>x.id==='SAF-3b');w.po='';save();return 1")
            await B.pg.wait_for_timeout(1500); await settle(B, 20000); await B.pg.wait_for_timeout(500)
            s = swo('SAF-3b'); bl = await B.ev("db.workorders.find(x=>x.id==='SAF-3b').po")
            rec('G2c', 'S-06', 'Change PO, and change it back while the first upload is on its way', "server ends with the original (empty) PO, same as the screen",
                {'server_po': s.get('po'), 'B_po': bl}, s.get('po') == '' and bl == '')
            await close(A, B)

        if want('G3a'):  # S-03
            seed([wo('SAF-4'), wo('SAF-4k')]); A, B = await pair()
            await B.ctx.set_offline(True)
            await edit(B, 'SAF-4', "w.notes='B-EDIT-AFTER-DELETE'"); await B.pg.wait_for_timeout(500)
            await ev(A, "db.workorders=db.workorders.filter(x=>x.id!=='SAF-4');save();cloudFlushNow();return 1"); await settle(A)
            await B.ctx.set_offline(False); await B.pg.wait_for_timeout(500); await ev(B, "cloudFlushNow();return 1")
            await B.pg.wait_for_timeout(7000); await settle(B)
            ids = [w['id'] for w in row('db:workorders')]; rv = await reviews(B)
            kept = [r for r in rv if r.get('kind') == 'deleted' and r.get('id') == 'SAF-4']
            rec('G3a', 'S-03', 'Edited offline on B while A deleted it', 'stays deleted on the server; B keeps its edit for review (not silently re-created)',
                {'server_has_SAF-4': 'SAF-4' in ids, 'B_review_entries': len(kept), 'B_kept_notes': kept[0]['record'].get('notes') if kept else None}, 'SAF-4' not in ids and bool(kept))
            await close(A, B)

        if want('G3b'):  # S-04
            seed([wo('SAF-5x')], [{'company': 'westmore', 'key': 'db:uiTheme', 'value': {'old': {'theme': 'classic'}}, 'updated_by': 'seed', 'updated_at': '2026-12-05T10:00:00.000Z'}]); A, B = await pair()
            await B.ctx.set_offline(True)
            await ev(B, "db.uiTheme=db.uiTheme||{};db.uiTheme.wade={theme:'light'};save();return 1"); await B.pg.wait_for_timeout(500)
            await ev(A, "db.uiTheme=db.uiTheme||{};db.uiTheme.izzy={theme:'dark'};save();cloudFlushNow();return 1"); await settle(A)
            await B.ctx.set_offline(False); await ev(B, "cloudFlushNow();return 1"); await B.pg.wait_for_timeout(6000); await settle(B)
            t = row('db:uiTheme') or {}
            rec('G3b', 'S-04', 'Two users change their own theme at the same time (one offline)', 'both users\' settings kept on the server', {'server_uiTheme': t}, 'izzy' in t and 'wade' in t and 'old' in t)
            await close(A, B)

        if want('G3c'):  # S-05
            seed([wo('SAF-6')]); A, B = await pair()
            await B.ctx.set_offline(True)
            await edit(B, 'SAF-6', "w.notes='B-VALUE'"); await B.pg.wait_for_timeout(500)
            await edit(A, 'SAF-6', "w.notes='A-VALUE'"); await settle(A)
            await B.ctx.set_offline(False); await ev(B, "cloudFlushNow();return 1"); await B.pg.wait_for_timeout(6000); await settle(B)
            s1 = swo('SAF-6').get('notes'); rv = [r for r in await reviews(B) if r.get('id') == 'SAF-6']
            kept = bool(rv and rv[0].get('mine', {}).get('notes') == 'B-VALUE' and rv[0].get('theirs', {}).get('notes') == 'A-VALUE')
            st = await status(B)
            await B.pg.click('#cloudStat'); await B.pg.wait_for_timeout(600); await B.pg.screenshot(path=SHOT + 'G3c_sync_details.png')
            used = None
            if rv:
                await ev(B, "v955Resolve(" + json.dumps(rv[0]['n']) + ",'mine');return 1"); await B.pg.wait_for_timeout(1500); await settle(B); used = swo('SAF-6').get('notes')
            rec('G3c', 'S-05', 'Same field changed on both computers', "one value saved, the other kept with both values for review; 'Use my change' applies it",
                {'server_after_merge': s1, 'B_review_has_both_values': kept, 'B_status': st, 'server_after_use_mine': used}, s1 == 'A-VALUE' and kept and used == 'B-VALUE')
            await close(A, B)

        if want('G3d'):  # S-07
            seed([wo('SAF-7')]); A, B = await pair()
            await ev(B, "setRibbon('fleet');mdiOpen('workorders');v9OpenWO('SAF-7');return 1"); await B.pg.wait_for_timeout(2500)
            await edit(A, 'SAF-7', "w.vendor='V-FROM-A';w.odom='123456'"); await settle(A); await B.pg.wait_for_timeout(2000)
            ban = await B.ev("(document.querySelector('#departmentForm .v955-ban')||{}).textContent||''")
            await B.pg.screenshot(path=SHOT + 'G3d_open_form_after_remote_change.png')
            await B.pg.fill('#departmentForm textarea[name=problem]', 'B-PROBLEM'); await B.pg.wait_for_timeout(300)
            await B.ev("(()=>{const f=document.querySelector('#departmentForm');const b=f.querySelector('button.v29-save');if(b&&!b.disabled)b.click();else window.TMS.saveWO({preventDefault(){}},true);return 1})()")
            await B.pg.wait_for_timeout(2500); await settle(B)
            s = swo('SAF-7')
            rec('G3d', 'S-07', "A changes Serviced by + Odometer while B has the form open; B changes only the problem text and saves", "server keeps A's two fields and B's problem text; B is told the record changed",
                {'banner_on_B': ban[:160], 'server_vendor': s.get('vendor'), 'server_odom': s.get('odom'), 'server_problem': s.get('problem'), 'server_po': s.get('po')},
                s.get('vendor') == 'V-FROM-A' and s.get('odom') == '123456' and s.get('problem') == 'B-PROBLEM' and bool(ban))
            await close(A, B)

        if want('G3d2'):  # S-07 same field on the open form
            seed([wo('SAF-7b')]); A, B = await pair()
            await ev(B, "setRibbon('fleet');mdiOpen('workorders');v9OpenWO('SAF-7b');return 1"); await B.pg.wait_for_timeout(2500)
            await edit(A, 'SAF-7b', "w.problem='A-PROBLEM'"); await settle(A); await B.pg.wait_for_timeout(2000)
            await B.pg.fill('#departmentForm textarea[name=problem]', 'B-PROBLEM'); await B.pg.wait_for_timeout(300)
            await B.ev("(()=>{const f=document.querySelector('#departmentForm');const b=f.querySelector('button.v29-save');if(b&&!b.disabled)b.click();else window.TMS.saveWO({preventDefault(){}},true);return 1})()")
            await B.pg.wait_for_timeout(1200)
            asked = await B.ev("!!document.getElementById('v955Ask')")
            await B.pg.screenshot(path=SHOT + 'G3d2_same_field_question.png')
            before = swo('SAF-7b').get('problem')
            if asked:
                await B.pg.click('#v955Ask [data-a=mine]'); await B.pg.wait_for_timeout(2500); await settle(B)
            after = swo('SAF-7b').get('problem')
            rec('G3d2', 'S-07', 'Both changed the problem text; B saves', 'B is asked before anything is overwritten; after "Save mine" the server has B\'s text',
                {'asked': asked, 'server_before_answer': before, 'server_after_save_mine': after}, asked and before == 'A-PROBLEM' and after == 'B-PROBLEM')
            await close(A, B)

        if want('G3e'):  # S-03 UI
            seed([wo('SAF-8'), wo('SAF-8k')]); A, B = await pair()
            await ev(B, "setRibbon('fleet');mdiOpen('workorders');v9OpenWO('SAF-8');return 1"); await B.pg.wait_for_timeout(2500)
            await ev(A, "db.workorders=db.workorders.filter(x=>x.id!=='SAF-8');save();cloudFlushNow();return 1"); await settle(A); await B.pg.wait_for_timeout(2000)
            ban = await B.ev("(document.querySelector('#departmentForm .v955-ban.del')||{}).textContent||''")
            await B.pg.screenshot(path=SHOT + 'G3e_open_form_deleted_elsewhere.png')
            await B.pg.fill('#departmentForm textarea[name=problem]', 'typed after delete'); await B.pg.wait_for_timeout(200)
            await B.ev("(()=>{window.TMS.saveWO({preventDefault(){}},true);return 1})()"); await B.pg.wait_for_timeout(2500); await settle(B)
            ids = [w['id'] for w in row('db:workorders')]
            rec('G3e', 'S-03', 'B has the form open when A deletes the work order; B then saves', 'B is told it was deleted; Save does not bring it back',
                {'deleted_notice_on_B': ban[:140], 'server_has_SAF-8_after_B_save': 'SAF-8' in ids}, bool(ban) and 'SAF-8' not in ids)
            await close(A, B)

        if want('G3f'):  # lock race
            seed([wo('SAF-9')]); A, B = await pair(); T.cfg(echo_delay=500, delay=120)
            await asyncio.gather(ev(A, "setRibbon('fleet');mdiOpen('workorders');v9OpenWO('SAF-9');return 1"), ev(B, "setRibbon('fleet');mdiOpen('workorders');v9OpenWO('SAF-9');return 1"))
            await A.pg.wait_for_timeout(7000)
            q = "(()=>{const e=mdiWindows.get('editor');return !!(e&&e.embedded&&e.hostKey==='wo-detail:SAF-9')})()"
            ea, eb = await A.ev(q), await B.ev(q)
            pass
            await B.pg.screenshot(path=SHOT + 'G3f_lock_race_B.png'); await A.pg.screenshot(path=SHOT + 'G3f_lock_race_A.png')
            rec('G3f', 'lock', 'A and B open the same work order at the same moment (before either sees the other)', 'after a few seconds exactly one of them can edit',
                {'A_editable': ea, 'B_editable': eb}, ea != eb)
            await close(A, B)

        if want('G5'):  # S-12 resync
            seed([wo('SAF-10')]); A, B = await pair(); T.cfg(late_full_select=1800, delay=0)
            await ev(B, "cloudResync();return 1"); await B.pg.wait_for_timeout(150)
            await edit(B, 'SAF-10', "w.po='R1'"); await B.pg.wait_for_timeout(3500); await settle(B)
            bl = await B.ev("db.workorders.find(x=>x.id==='SAF-10').po"); s = swo('SAF-10')
            rec('G5', 'S-12', 'Slow full re-check started just before a save', "the re-check's older copy is not painted over the save",
                {'B_po_after': bl, 'server_po': s.get('po')}, bl == 'R1' and s.get('po') == 'R1')
            await close(A, B)

        if want('S08'):  # S-08
            seed([wo('SAF-11')]); A, B = await pair()
            await B.ctx.set_offline(True); await edit(B, 'SAF-11', "w.po='P-OFF'"); await B.pg.wait_for_timeout(1500)
            s1 = await status(B)
            await B.ev("(async()=>{try{await cloudPullMedia(cloud.company)}catch(e){}return 1})()"); await B.pg.wait_for_timeout(500)
            s2 = await status(B); pend = await B.ev("[...cloud.pending.keys()].filter(k=>k.indexOf('/lock:')<0).length")
            await B.ctx.set_offline(False)
            rec('S08', 'S-08', 'Status while changes are waiting and the file list fails to load', 'never says "Synced" while a change is waiting',
                {'status_offline': s1, 'status_after_file_load_attempt': s2, 'waiting_changes': pend}, pend > 0 and 'Synced' not in s2 and 'All changes saved' not in s2)
            await close(A, B)

        if want('S09a'):  # S-09 queued deletion survives restart
            seed([wo('SAF-12')], [{'company': 'westmore', 'key': 'media:TESTDOC', 'value': {'files': [{'name': 'x.pdf', 'path': 'p/x.pdf'}]}, 'updated_by': 'seed', 'updated_at': '2026-12-05T10:00:00.000Z'}]); A, B = await pair()
            await B.ev("(async()=>{await cloudPullMedia(cloud.company);return 1})()"); await B.pg.wait_for_timeout(800)
            await B.ctx.set_offline(True)
            await ev(B, "const k=STORE+'_equipment_media_v16';const o=JSON.parse(localStorage.getItem(k)||'{}');delete o['TESTDOC'];localStorage.setItem(k,JSON.stringify(o));return Object.keys(o).length")
            await B.pg.wait_for_timeout(600); await B.pg.close(); await B.ctx.set_offline(False)
            B = await start(br, 'B', 'wade', 'uid-b', False, B.ctx); await B.pg.wait_for_timeout(1500); await settle(B)
            rec('S09a', 'S-09', 'File entry removed offline, app restarted before it was sent', 'the removal is still sent after the restart', {'server_still_has_row': row('media:TESTDOC') is not None}, row('media:TESTDOC') is None)
            await close(A, B)

        if want('S09b'):  # S-09 another sign-in on the same computer
            seed([wo('SAF-13')]); A, B = await pair()
            await B.ctx.set_offline(True); await edit(B, 'SAF-13', "w.po='WADE-UNSENT'"); await B.pg.wait_for_timeout(500); await B.pg.close(); await B.ctx.set_offline(False)
            C = await start(br, 'B', 'carl', 'uid-c', False, B.ctx); await C.pg.wait_for_timeout(1500); await settle(C)
            po_c = swo('SAF-13').get('po'); kept = await C.ev("(()=>{const o=JSON.parse(localStorage.getItem('tms_cloud_outbox_v1')||'{}');return Object.values(o).some(x=>x.u==='uid-b')})()")
            await C.pg.close()
            B2 = await start(br, 'B', 'wade', 'uid-b', False, B.ctx); await B2.pg.wait_for_timeout(1500); await settle(B2)
            po_b = swo('SAF-13').get('po')
            rec('S09b', 'S-09', "Wade's unsent change on a shared computer; Carl signs in there; later Wade signs in again", "not sent under Carl's account, kept on disk, sent when Wade signs in",
                {'server_po_after_carl_signin': po_c, 'kept_on_disk_for_wade': kept, 'server_po_after_wade_signin': po_b}, po_c == '' and kept and po_b == 'WADE-UNSENT')
            await close(A, B2)

        if want('S09c'):  # S-09 storage full
            # Fill browser storage with the browser's own setItem, from a same-origin blank frame. 1.0.964 wraps
            # localStorage.setItem and keeps a value that does not fit in its local database instead of throwing, so the
            # old "write until it throws" loop never ended on 964 (renderer grew to 12 GB; gate TIMEOUT). Loops are capped.
            FILL = """(()=>{const f=document.createElement('iframe');f.style.display='none';document.body.appendChild(f);const ls=f.contentWindow.localStorage;
              let i=0,s=1<<20,guard=0;const big='x'.repeat(1<<20);while(i<20&&guard++<40){try{ls.setItem('__fill'+i,big);i++}catch(e){break}}
              while(s>=512&&guard++<4000){try{ls.setItem('__fill'+i,'x'.repeat(s));i++}catch(e){s>>=1}}
              let full=false;try{ls.setItem('__probe','x'.repeat(4096));ls.removeItem('__probe')}catch(e){full=true}
              for(let k=0;k<6&&i>0;k++)ls.removeItem('__fill'+(--i));f.remove();return {fills:i,full_before_trim:full}})()"""
            CLEAR = """(()=>{const f=document.createElement('iframe');f.style.display='none';document.body.appendChild(f);const ls=f.contentWindow.localStorage;
              Object.keys(ls).filter(k=>k.indexOf('__fill')===0).forEach(k=>ls.removeItem(k));f.remove();return 1})()"""
            seed([wo('SAF-14')] + [wo('SAF-F%02d' % i, notes='x' * 400) for i in range(25)]); A, B = await pair()
            build = await B.ev("APP_BUILD"); v964 = await B.ev("!!window.V964")
            await B.ctx.set_offline(True)
            fill = await B.pg.evaluate(FILL)
            r = await edit(B, 'SAF-14', "w.po='FULL'"); await B.pg.wait_for_timeout(1500)
            st = await status(B); err = await B.ev("cloud.outboxErr||''")
            layer = await B.ev("window.V964?{ok:V964.ok,full:V964.full,over:[...V964.over]}:null")
            res = {'build': build, 'fill': fill, 'edit': r, 'status': st, 'reason': err[:120], 'layer': layer}
            # Same check for every build: close the app while offline with storage still full, reopen it online.
            # PASS = the change reaches the server (it was really kept on this computer) or the user was warned it was
            # not kept. FAIL = lost without a warning.
            await B.pg.close(); await B.ctx.set_offline(False)
            B = await start(br, 'B', 'wade', 'uid-b', False, B.ctx); await settle(B, 20000); await B.pg.wait_for_timeout(2000)
            res['server_po_after_restart'] = (swo('SAF-14') or {}).get('po'); res['status_after_restart'] = await status(B); res['errs'] = B.errs[:3]
            await B.pg.evaluate(CLEAR)
            warned = 'not kept' in st or bool(err); kept = res['server_po_after_restart'] == 'FULL'
            res['kept_and_uploaded'] = kept; res['user_warned'] = warned
            ok = fill['full_before_trim'] and r == 'ok' and (kept or warned) and not B.errs
            exp = 'never lost silently: the change survives closing the app and reaches the server, or the user is told it is not kept'
            rec('S09c', 'S-09', 'Computer storage full when a change is made', exp, res, ok)
            await close(A, B)

        if want('S10'):  # S-10
            inv = {'id': 'liPK1', 'lessor': 'Penske', 'kind': 'Contract & Rental', 'no': '0099900009', 'date': '2026-11-27', 'total': 2000,
                   'lines': [{'unit': '588295', 'type': 'Rental', 'total': 1000, 'desc': 'row 1'}, {'unit': '588295', 'type': 'Rental', 'total': 832.93, 'desc': 'row 2 (continuation)'}, {'unit': '585512', 'type': 'Lease', 'total': 167.07}]}
            seed([wo('SAF-15')], [{'company': 'westmore', 'key': 'db:leaseInv', 'value': [inv], 'updated_by': 'seed', 'updated_at': '2026-12-05T10:00:00.000Z'}]); A, B = await pair()
            unit = await A.ev("JSON.stringify(liMergeLineArray([{unit:'588295',a:1},{unit:'588295',a:2}],[{unit:'588295',a:1,stOv:'OK'},{unit:'588295',a:2}],[{unit:'588295',a:1},{unit:'588295',a:2,note:'x'}]))")
            await B.ctx.set_offline(True)
            await ev(B, "const i=db.leaseInv.find(x=>x.id==='liPK1');i.lines[1].stOv='OK';save();return 1"); await B.pg.wait_for_timeout(500)
            await ev(A, "const i=db.leaseInv.find(x=>x.id==='liPK1');i.lines[0].stOv='Issue';save();cloudFlushNow();return 1"); await settle(A)
            await B.ctx.set_offline(False); await ev(B, "cloudFlushNow();return 1"); await B.pg.wait_for_timeout(6000); await settle(B)
            L = [x for x in row('db:leaseInv') if x['id'] == 'liPK1'][0]['lines']
            rows588 = [l for l in L if l['unit'] == '588295']
            rec('S10', 'S-10', 'Two computers review different rows of the same unit on one Penske contract invoice', 'both 588295 rows survive with both reviews; total rows unchanged',
                {'function_level_result': json.loads(unit), 'server_rows_588295': rows588, 'server_rows': len(L)},
                len(rows588) == 2 and rows588[0].get('stOv') == 'Issue' and rows588[1].get('stOv') == 'OK' and len(L) == 3 and len(json.loads(unit)) == 2)
            await close(A, B)
        await br.close()
    print('done', sum(1 for r in RES if r['result'] == 'PASS'), '/', len(RES))
asyncio.run(main())
