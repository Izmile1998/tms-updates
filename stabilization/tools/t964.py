"""Release B (1.0.964) tests: large local data in IndexedDB. One browser context = one computer; the strict stand-in
(mocksb.py) is the database. The 1.0.963 test copy is served on the same origin as v963.html, so before/after and
rollback use the real 963 code on the same computer storage.
usage: python t964.py <label> [ids]     (h/index.html = 964 test copy, h/v963.html = 963 test copy)"""
import asyncio, json, sys, time
import tmulti as T
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
BASE = 'http://localhost:8765/'; U964 = BASE + 'index.html'; U963 = BASE + 'v963.html'; SEEDP = BASE + 'seed.html'
EV = 'C:/Users/USER/Desktop/PCS/up/evidence/'
OUT = EV + f't964_{LABEL}.json'; RES = []; SHOTS = EV + 'shots964/'
import os; os.makedirs(SHOTS, exist_ok=True)
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
LSP = 'classic_tms_demo_v2_'; ST = LSP + 'westmore'; OUTBOX = 'tms_cloud_outbox_v1'
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:600], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def want(i): return ONLY is None or i in ONLY
TS = '2026-12-05T10:00:00.000Z'
USERS = [{'company': 'westmore', 'username': 'izzy', 'email': 'izzy@test.local', 'role': 'Master', 'status': 'Active'}]
def wo(i, **k):
    w = {'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-05', 'notes': 'orig ' + 'n' * 300, 'vendor': 'V0', 'po': '', 'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
    w.update(k); return w
import random
def rnd(n): return ''.join(random.choice('abcdefghijklmnopqrstuvwxyz0123456789') for _ in range(n))
def seed(n_wo=3, random_notes=False):
    # random_notes: text that does not compress, so a quota on the local database is really reached (Chromium stores it compressed)
    rows = [{'company': 'westmore', 'key': 'db:workorders', 'value': [wo('W%d' % i, **({'notes': 'orig ' + rnd(600)} if random_notes else {})) for i in range(1, n_wo + 1)]},
            {'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active', 'odom': '271,934'}]},
            {'company': '_global', 'key': 'users', 'value': USERS}]
    for r in rows: r.setdefault('updated_by', 'seed'); r.setdefault('updated_at', TS)
    T.cfg(reset=1, delay=20, echo_delay=60, lose_next=0, fail_all=0, fail_writes=0, race_next=0, late_full_select=0, max_rows=0, rows=rows)
def swo(i):
    for r in T.http('/dump')['rows']:
        if r['key'] == 'db:workorders': return next((w for w in r['value'] if w['id'] == i), None)
# ---------- page helpers ----------
HJS = "window.__H=t=>{if(t==null)return null;let h=0x811c9dc5;for(let i=0;i<t.length;i++){h^=t.charCodeAt(i);h=Math.imul(h,0x01000193);}return (h>>>0).toString(36)+':'+t.length;};"
IDBDUMP = """async()=>{if(indexedDB.databases){const L=await indexedDB.databases();if(!L.some(d=>d.name==='pcs_tms_local_v1'))return null;}
 const db=await new Promise((r,j)=>{const q=indexedDB.open('pcs_tms_local_v1');q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error);});
 if(!db.objectStoreNames.contains('kv')){db.close();return {};}
 const os=db.transaction('kv').objectStore('kv');const keys=await new Promise(r=>{const q=os.getAllKeys();q.onsuccess=()=>r(q.result);});
 const vals=await new Promise(r=>{const q=os.getAll();q.onsuccess=()=>r(q.result);});db.close();
 const o={};keys.forEach((k,i)=>{const v=vals[i]||{};o[k]={len:(v.v||'').length,h:v.h||''};});return o;}"""
LSDUMP = "()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);o[k]=(Storage.prototype.getItem.call(localStorage,k)||'').length;}return o;}"
async def newctx(br): return await br.new_context(viewport={'width': 1500, 'height': 900})
async def seedpage(ctx):
    pg = await ctx.new_page(); await pg.goto(SEEDP); await pg.evaluate(HJS); return pg
async def put_ls(ctx, items):
    pg = await seedpage(ctx); await pg.evaluate("o=>{localStorage.setItem('tms_fresh_start_v1','1');for(const k in o)localStorage.setItem(k,o[k]);}", items)
    h = await pg.evaluate("ks=>{const o={};ks.forEach(k=>o[k]=__H(localStorage.getItem(k)));return o;}", list(items)); await pg.close(); return h
async def fill_junk(ctx, leave=0):
    """fill localStorage with unrelated junk until it is full, then free `leave` characters"""
    pg = await seedpage(ctx)
    n = await pg.evaluate("""leave=>{let n=0,sz=262144;const c='j'.repeat(sz);
      while(sz>=64){try{localStorage.setItem('junk_'+n,c.slice(0,sz));n++;}catch(e){sz=sz>>1;}}
      let fr=0;for(let i=n-1;i>=0&&fr<leave;i--){const k='junk_'+i;fr+=(localStorage.getItem(k)||'').length;localStorage.removeItem(k);}
      let tot=0;for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);tot+=k.length+(localStorage.getItem(k)||'').length;}return {junkKeys:n,totalChars:tot};}""", leave)
    await pg.close(); return n
async def openraw(ctx, url=U964, init=None):
    """open the app without signing in and wait for the storage layer"""
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    if init: await pg.add_init_script(init)
    await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://localhost') else r.abort())
    t = time.time(); await pg.goto(url, wait_until='domcontentloaded')
    if url == U964: await pg.evaluate("()=>v964Ready()")
    await pg.evaluate(HJS); pg._errs = errs; pg._open_ms = round((time.time() - t) * 1000); return pg
async def start(br, ctx, url=U964, user='izzy', uid='uid-a', admin=True):
    T.URL = url; pc = T.PC('A', user, uid, admin=admin)
    dialogs = []
    def ondlg(d):
        dialogs.append(d.message[:200]); asyncio.ensure_future(d.dismiss())
    ctx.on('page', lambda p: p.on('dialog', ondlg))
    await pc.start(br, ctx); pc.dialogs = dialogs
    await pc.pg.evaluate(HJS); return pc
async def aev(pg, js): return await pg.evaluate('c=>window.__ev(c)', '(()=>{' + js + '})()')
async def ev(pc, js): return await pc.ev("(()=>{" + js + "})()")
async def status(pc): return await ev(pc, "try{cloudStatusPaint();}catch(e){}return (document.getElementById('cloudStat')||{}).textContent||''")
async def settle(pc, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        if await pc.ev("cloud.pending.size===0&&!cloud._flushing"): return True
        await pc.pg.wait_for_timeout(250)
    return False
async def details(pc):
    await ev(pc, "cloudReport();return 1"); await pc.pg.wait_for_timeout(400)
    return await ev(pc, "const e=document.getElementById('v955Sync');return e?e.innerText:''")
async def edit_wo(pc, i, js): return await ev(pc, "const w=db.workorders.find(x=>x.id===" + json.dumps(i) + ");" + js + ";const t=performance.now();const ok=save();cloudFlushNow();return {ok,ms:Math.round(performance.now()-t)}")
def bigdb(n):  # a realistic large company record: n work orders
    return "(n=>{const db={drivers:[],trailers:[],loads:[],cases:[],invoices:[],expenses:[],settlements:[],workorders:[]};for(let i=0;i<n;i++)db.workorders.push({id:'L'+i,unit:'5855'+(i%90),status:'Closed',notes:'work order history '+i+' '+'x'.repeat(320),vendor:'Vendor '+(i%40),lines:[{d:'part',q:1,p:12.5}]});return JSON.stringify(db);})(" + str(n) + ")"
async def mkbig(ctx):
    pg = await seedpage(ctx)
    v = await pg.evaluate("()=>({db:" + bigdb(6000) + ",trucks:JSON.stringify(Array.from({length:86},(_, i)=>({truck:String(273000+i),status:'Active',odom:String(100000+i)}))),bk:'{\"b\":\"'+'k'.repeat(1000000)+'\"}',log:JSON.stringify(Array.from({length:400},(_, i)=>({ts:'2026-12-0'+(i%9+1),key:'db:workorders',localN:i,note:'x'.repeat(200)}))),rev:JSON.stringify([{n:'r1',key:'db:workorders',id:'W2',open:true,mine:{po:'P'}}])})")
    await pg.close(); return v
def bigitems(v):
    return {ST: v['db'], ST + '_trucks': v['trucks'], ST + '_listdata': '{"carrierslist":["A","B"]}', 'tms_local_backup_westmore': v['bk'],
            'tms_sync_log_westmore': v['log'], 'tms_sync_review_v1_westmore': v['rev'],
            ST + '_wo_edit_lock_W1': '{"user":"izzy","expires":9999999999999}', 'tms_login_names_v1': '{"westmore":{"izzy":"izzy@test.local"}}',
            OUTBOX: json.dumps({'westmore/db:workorders': {'company': 'westmore', 'key': 'db:workorders', 'value': [], 'u': 'uid-a', 'pending': True}})}
BIG = [ST, ST + '_trucks', ST + '_listdata', 'tms_local_backup_westmore', 'tms_sync_log_westmore', 'tms_sync_review_v1_westmore']
SMALL = [ST + '_wo_edit_lock_W1', 'tms_login_names_v1', OUTBOX]

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=CHROME, headless=True)
        big = None
        # ---------------- M1 migration ----------------
        if want('M1') or want('M2'):
            ctx = await newctx(br); big = await mkbig(ctx); items = bigitems(big); before = await put_ls(ctx, items)
            pg = await openraw(ctx)
            V = await pg.evaluate("({ok:V964.ok,err:V964.err,mig:V964.mig,loadMs:V964.loadMs,earlyMiss:V964.earlyMiss})")
            ls = await pg.evaluate(LSDUMP); idb = await pg.evaluate(IDBDUMP)
            after = await pg.evaluate("ks=>{const o={};ks.forEach(k=>o[k]=__H(localStorage.getItem(k)));return o;}", list(items))
            app = await aev(pg, "loadCompany('westmore');return {wos:db.workorders.length,trucks:trucksData.length}")
            same = all(before[k] == after[k] for k in items)
            okk = V['ok'] and V['mig']['moved'] == 6 and V['mig']['failed'] == 0 and not any(k in ls for k in BIG) and all(k in ls for k in SMALL) \
                and all(k in idb and idb[k]['h'] == before[k] for k in BIG) and same and app == {'wos': 6000, 'trucks': 86}
            rec('M1', 'First start of 964 on a computer with ~4.6 MB of 963 data (6,000 work orders, 86 trucks, 1 MB safety copy, sync log, review list)',
                'all 6 large items moved and verified (checksum) to the local database and removed from browser storage; locks, small settings and the upload queue stay; every value reads back identical; the app loads 6,000 WOs / 86 trucks',
                {'storage_layer': V, 'left_in_localStorage': ls, 'in_indexeddb': {k: idb[k]['len'] for k in idb}, 'values_identical': same, 'app': app, 'open_ms': pg._open_ms, 'errors': pg._errs}, okk)
            await pg.close()
            # ---------------- M2 restart + edit right before closing ----------------
            if want('M2'):
                pg = await openraw(ctx)
                V2 = await pg.evaluate("({ok:V964.ok,mig:V964.mig,loadMs:V964.loadMs})")
                again = await pg.evaluate("ks=>{const o={};ks.forEach(k=>o[k]=__H(localStorage.getItem(k)));return o;}", BIG)
                r = await aev(pg, "loadCompany('westmore');db.workorders[5].notes='edited right before closing';const t=performance.now();const ok=save();return {ok,ms:Math.round(performance.now()-t)}")
                await pg.close()  # closes immediately (pagehide)
                pg = await openraw(ctx)
                kept = await aev(pg, "loadCompany('westmore');return db.workorders[5].notes")
                r2 = await aev(pg, "db.workorders[6].notes='edited then reload';save();return 1")
                await pg.reload(wait_until='domcontentloaded'); await pg.evaluate("()=>v964Ready()")
                kept2 = await aev(pg, "loadCompany('westmore');return [db.workorders[6].notes,db.workorders.length]")
                rec('M2', 'Restart after migration; an edit saved and the window closed at once; an edit followed by reload',
                    'second start moves nothing and loads from the local database; both edits are there after reopening',
                    {'second_start': V2, 'values_same_as_before': all(again[k] == before[k] for k in BIG), 'save_6000_wos': r, 'after_close': kept, 'after_reload': kept2},
                    V2['ok'] and V2['mig']['moved'] == 0 and all(again[k] == before[k] for k in BIG) and kept == 'edited right before closing' and kept2 == ['edited then reload', 6000])
                await pg.close()
            await ctx.close()
        # ---------------- M3 full browser storage (Wade/Damon) — 963 vs 964 ----------------
        if want('M3'):
            out = {}
            async def m3(ver, url, ctx, junk):
                pc = await start(br, ctx, url)
                st0 = await status(pc)
                r = await edit_wo(pc, 'W2', "w.notes='full-storage edit "+ver+"'"); await settle(pc, 20000); await pc.pg.wait_for_timeout(1200)
                st1 = await status(pc); txt = await details(pc)
                await pc.pg.screenshot(path=SHOTS + f'M3_full_storage_{ver}.png')
                server = (swo('W2') or {}).get('notes')
                await pc.pg.close(); pc2 = await start(br, ctx, url)
                local_after = await ev(pc2, "loadCompany('westmore');return (db.workorders.find(x=>x.id==='W2')||{}).notes")
                out[ver] = {'junk': junk, 'status_after_signin': st0, 'save': r, 'status_after_edit': st1, 'dialogs': pc.dialogs[:4], 'server_has_edit': server == 'full-storage edit ' + ver,
                            'local_copy_after_restart_wos': await ev(pc2, "return db.workorders.length"), 'details_storage': [l for l in txt.split('\n') if 'storage' in l.lower() or 'Local database' in l][:4],
                            'v964': await ev(pc2, "return window.V964?{ok:V964.ok,full:V964.full,outboxInIdb:V964.outboxInIdb}:null")}
            for ver, url in (('963', U963), ('964', U964)):
                seed(n_wo=2500); ctx = await newctx(br); junk = await fill_junk(ctx, leave=0)
                try: await m3(ver, url, ctx, junk)
                except Exception as e:
                    out[ver] = {'junk': junk, 'FAILED': str(e).split('\n')[0][:300]}
                    for pg in ctx.pages:
                        try: await pg.screenshot(path=SHOTS + f'M3_full_storage_{ver}.png'); break
                        except Exception: pass
                await ctx.close()
            b = out['964']
            rec('M3', 'Browser storage completely full of other data (Wade/Damon case); sign in with 2,500 work orders, edit one, restart',
                '963: sign-in / saving fails (storage full). 964: no pop-up, the edit is saved locally and in the database, all 2,500 WOs on this computer after restart',
                out, 'FAILED' not in b and b['server_has_edit'] and not b['dialogs'] and b['save']['ok'] and b['local_copy_after_restart_wos'] == 2500 and 'full' not in b['status_after_edit'].lower())
        # ---------------- M4 upload queue when browser storage is full + restart ----------------
        if want('M4'):
            out = {}
            async def m4(ver, url, ctx):
                pc = await start(br, ctx, url); await settle(pc)
                T.cfg(fail_all=1)
                await edit_wo(pc, 'W3', "w.po='PO-QUEUED-"+ver+"'"); await pc.pg.wait_for_timeout(2500)
                st = await status(pc); inidb = await ev(pc, "return window.V964?V964.outboxInIdb:null")
                await pc.pg.close(); T.cfg(fail_all=0)
                pc2 = await start(br, ctx, url); await settle(pc2, 20000); await pc2.pg.wait_for_timeout(1500)
                out[ver] = {'status_while_db_refuses': st, 'queue_in_local_db': inidb, 'server_po_after_restart': (swo('W3') or {}).get('po'), 'status_after_restart': await status(pc2)}
            for ver, url in (('963', U963), ('964', U964)):
                seed(); ctx = await newctx(br); await fill_junk(ctx, leave=0)
                try: await m4(ver, url, ctx)
                except Exception as e: out[ver] = {'FAILED': str(e).split('\n')[0][:300], 'server_po_after_restart': (swo('W3') or {}).get('po')}
                T.cfg(fail_all=0); await ctx.close()
            rec('M4', 'Browser storage full; a change cannot reach the database; the app is closed and reopened',
                '963: change only in memory, lost after restart. 964: the queue is kept in the local database and the change reaches the database after restart',
                out, out['964'].get('queue_in_local_db') is True and out['964'].get('server_po_after_restart') == 'PO-QUEUED-964')
        # ---------------- M5 tiny quota (CDP) ----------------
        if want('M5'):
            seed(); ctx = await newctx(br); sp = await seedpage(ctx); cdp = await ctx.new_cdp_session(sp)
            await cdp.send('Storage.overrideQuotaForOrigin', {'origin': 'http://localhost:8765', 'quotaSize': 300000})  # page kept open: the override lasts while the session does
            if big is None: big = await mkbig(ctx)
            before = await put_ls(ctx, {ST + '_trucks': big['trucks'], 'tms_local_backup_westmore': big['bk']})
            rp = await openraw(ctx)  # before signing in (sign-in rewrites the safety copy)
            V = await rp.evaluate("({ok:V964.ok,mig:V964.mig,full:V964.full,err:V964.err})")
            bk = await rp.evaluate("()=>__H(localStorage.getItem('tms_local_backup_westmore'))"); await rp.close()
            pc = await start(br, ctx)
            r = await edit_wo(pc, 'W1', "w.notes='tiny quota edit'"); await settle(pc); await pc.pg.wait_for_timeout(800)
            V2 = await ev(pc, "return {full:V964.full,writeErr:V964.writeErr}"); st = await status(pc); txt = await details(pc)
            await pc.pg.screenshot(path=SHOTS + 'M5_tiny_quota.png')
            await pc.pg.close(); pc2 = await start(br, ctx)
            local = await ev(pc2, "loadCompany('westmore');return (db.workorders.find(x=>x.id==='W1')||{}).notes")
            rec('M5', 'Local database quota forced to 300 KB (CDP Storage.overrideQuotaForOrigin); 1 MB safety copy waiting to move; edit + restart',
                'the 1 MB item cannot move and stays readable in browser storage (no loss); writes that do not fit fall back to browser storage; the edit is in the database and on this computer after restart',
                {'start': V, 'save': r, 'after_edit': V2, 'status': st, 'details_local_db': [l for l in txt.split('\n') if 'Local database' in l or 'could not be moved' in l][:3],
                 'backup_identical': bk == before['tms_local_backup_westmore'], 'server_has_edit': (swo('W1') or {}).get('notes'), 'local_after_restart': local},
                V['ok'] and V['mig']['failed'] >= 1 and bk == before['tms_local_backup_westmore'] and (swo('W1') or {}).get('notes') == 'tiny quota edit' and local == 'tiny quota edit')
            await ctx.close()
        # ---------------- M6 tiny quota AND browser storage full ----------------
        if want('M6'):
            seed(); ctx = await newctx(br); sp = await seedpage(ctx); cdp = await ctx.new_cdp_session(sp)
            await cdp.send('Storage.overrideQuotaForOrigin', {'origin': 'http://localhost:8765', 'quotaSize': 300000})
            await fill_junk(ctx, leave=0)
            seed(n_wo=1500, random_notes=True); pc = await start(br, ctx)
            r = await edit_wo(pc, 'W1', "w.notes='nowhere to store'"); await settle(pc, 20000); await pc.pg.wait_for_timeout(1500)
            V = await ev(pc, "return {full:V964.full,writeErr:V964.writeErr}"); st = await status(pc); txt = await details(pc)
            await pc.pg.screenshot(path=SHOTS + 'M6_nowhere_to_store.png')
            rec('M6', 'Both the local database (300 KB quota) and browser storage are full; edit a work order',
                'no pop-up; status says computer storage is full and that everything is saved in the database; Sync details explains; the edit reaches the database',
                {'save': r, 'layer': V, 'status': st, 'dialogs': pc.dialogs[:3], 'details_local_db': [l for l in txt.split('\n') if 'Local database' in l or 'Could not write' in l][:3], 'server_has_edit': (swo('W1') or {}).get('notes')},
                V['full'] and 'computer storage is full' in st and not pc.dialogs and (swo('W1') or {}).get('notes') == 'nowhere to store')
            await ctx.close()
        # ---------------- M7 IndexedDB unavailable ----------------
        if want('M7'):
            seed(); ctx = await newctx(br)
            await ctx.add_init_script("try{Object.defineProperty(window,'indexedDB',{get:()=>undefined,configurable:true});}catch(e){}")
            pc = await start(br, ctx)
            V = await ev(pc, "return {ok:V964.ok,ready:V964.ready,err:V964.err}")
            r = await edit_wo(pc, 'W1', "w.notes='no idb edit'"); await settle(pc); st = await status(pc); txt = await details(pc)
            await pc.pg.screenshot(path=SHOTS + 'M7_no_indexeddb.png')
            inls = await ev(pc, "return Storage.prototype.getItem.call(localStorage,'" + ST + "')!=null")
            rec('M7', 'IndexedDB not available in the browser', 'the app works exactly like 963 (browser storage); status says computer storage is limited; Sync details explains; the edit reaches the database',
                {'layer': V, 'save': r, 'status': st, 'details_local_db': [l for l in txt.split('\n') if 'Local database' in l or 'Not available' in l][:3], 'data_in_browser_storage': inls, 'server': (swo('W1') or {}).get('notes'), 'errors': pc.errs[:3]},
                V['ready'] and not V['ok'] and 'limited' in st and inls and r['ok'] and (swo('W1') or {}).get('notes') == 'no idb edit')
            await ctx.close()
        # ---------------- M8 interrupted migration ----------------
        if want('M8'):
            res = []
            for delay in (5, 25, 60, 120, 250):
                ctx = await newctx(br); pg = await seedpage(ctx)
                items = await pg.evaluate("()=>{const o={};for(let i=0;i<5;i++)o['" + ST + "_part'+i]=String(i).repeat(600000);o['" + ST + "']=" + bigdb(3000) + ";return o;}"); await pg.close()
                before = await put_ls(ctx, items)
                pg = await ctx.new_page(); await pg.goto(U964, wait_until='commit'); await pg.wait_for_timeout(delay)
                await pg.goto(SEEDP)  # leave the page mid-migration
                mid = await pg.evaluate(IDBDUMP); midls = [k for k in await pg.evaluate(LSDUMP) if k in items]; await pg.close()
                pg = await openraw(ctx)
                after = await pg.evaluate("ks=>{const o={};ks.forEach(k=>o[k]=__H(localStorage.getItem(k)));return o;}", list(items))
                lsl = [k for k in await pg.evaluate(LSDUMP) if k in items]
                res.append({'abort_after_ms': delay, 'in_localStorage_at_abort': len(midls), 'in_idb_at_abort': len([k for k in (mid or {}) if k in items]), 'identical_after_restart': all(after[k] == before[k] for k in items), 'left_in_localStorage': len(lsl)})
                await ctx.close()
            rec('M8', 'Migration interrupted by leaving the page 5–250 ms after opening (6 items, 4.4 M characters), then reopened',
                'every item identical after the next start, whatever the moment of interruption; nothing left behind in browser storage', res,
                all(r['identical_after_restart'] and r['left_in_localStorage'] == 0 for r in res))
        # ---------------- M9 a move that fails, then succeeds ----------------
        if want('M9'):
            ctx = await newctx(br)
            if big is None: big = await mkbig(ctx)
            before = await put_ls(ctx, {ST: big['db'], ST + '_trucks': big['trucks']})
            pg = await openraw(ctx, init="(()=>{const p=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){if(String(k).endsWith('_trucks'))throw new DOMException('test: refused','UnknownError');return p.apply(this,arguments);};})()")
            V = await pg.evaluate("({ok:V964.ok,mig:V964.mig})"); ls1 = [k for k in await pg.evaluate(LSDUMP) if k.startswith(ST)]
            r1 = await aev(pg, "loadCompany('westmore');return [db.workorders.length,trucksData.length]"); await pg.close()
            pg = await openraw(ctx)
            V2 = await pg.evaluate("({ok:V964.ok,mig:V964.mig})"); ls2 = [k for k in await pg.evaluate(LSDUMP) if k.startswith(ST)]
            after = await pg.evaluate("ks=>{const o={};ks.forEach(k=>o[k]=__H(localStorage.getItem(k)));return o;}", [ST, ST + '_trucks'])
            rec('M9', 'Moving the trucks list fails (local database refuses), next start it works',
                'the failed item stays in browser storage and the app still reads it; next start moves it; both identical',
                {'first': V, 'left_first': ls1, 'app_first': r1, 'second': V2, 'left_second': ls2, 'identical': after == before},
                V['mig']['failed'] == 1 and ST + '_trucks' in ls1 and r1 == [6000, 86] and V2['mig']['moved'] == 1 and not ls2 and after == before)
            await ctx.close()
        # ---------------- M10 writes and removals while the local database is still loading ----------------
        if want('M10'):
            ctx = await newctx(br)
            await put_ls(ctx, {ST: '{"drivers":[],"workorders":[{"id":"v1"}]}', ST + '_listdata': '{"x":1}', ST + '_fuel': '{"f":1}'})
            pg = await openraw(ctx); await pg.close()  # moved to the local database
            slow = "(()=>{const d=Object.getOwnPropertyDescriptor(IDBRequest.prototype,'onsuccess');const o=IDBFactory.prototype.open;IDBFactory.prototype.open=function(){const r=o.apply(this,arguments);Object.defineProperty(r,'onsuccess',{configurable:true,set(f){d.set.call(r,e=>setTimeout(()=>f.call(r,e),1500));},get(){return d.get.call(r);}});return r;};})()"
            pg = await ctx.new_page(); await pg.add_init_script(slow); await pg.goto(U964, wait_until='domcontentloaded')
            during = await pg.evaluate("()=>{const r=V964.ready;localStorage.setItem('" + ST + "','{\"drivers\":[],\"workorders\":[{\"id\":\"v2-written-while-loading\"}]}');localStorage.removeItem('" + ST + "_listdata');return r;}")
            t = time.time(); await pg.evaluate("()=>v964Ready()"); waited = round((time.time() - t) * 1000)
            now = await pg.evaluate("()=>[localStorage.getItem('" + ST + "'),localStorage.getItem('" + ST + "_listdata'),localStorage.getItem('" + ST + "_fuel')]")
            await pg.wait_for_timeout(300); await pg.close()
            pg = await openraw(ctx); later = await pg.evaluate("()=>[localStorage.getItem('" + ST + "'),localStorage.getItem('" + ST + "_listdata'),localStorage.getItem('" + ST + "_fuel'),V964.mig.late]")
            exp = ['{"drivers":[],"workorders":[{"id":"v2-written-while-loading"}]}', None, '{"f":1}']
            rec('M10', 'A save and a removal happen while the local database is still loading (load delayed 1.5 s)',
                'the save made during loading wins over the older stored copy; the removed item stays removed; untouched items unchanged; same after another restart; v964Ready() waits for the load',
                {'ready_when_written': during, 'v964Ready_waited_ms': waited, 'right_after': now, 'after_restart': later[:3]},
                (not during) and waited >= 200 and now == exp and later[:3] == exp)  # part of the 1.5 s delay passes while the page loads
            await ctx.close()
        # ---------------- M11 rollback to 963 ----------------
        if want('M11'):
            seed(); ctx = await newctx(br)
            pc = await start(br, ctx, U964); await settle(pc)
            await ev(pc, "localStorage.setItem('tms_local_backup_westmore','{\"b\":1}');return 1")
            T.cfg(fail_all=1); await edit_wo(pc, 'W2', "w.po='PO-QUEUED-IN-964'"); await pc.pg.wait_for_timeout(2000)
            q964 = await ev(pc, "return Storage.prototype.getItem.call(localStorage,'tms_cloud_outbox_v1')||''")
            await pc.pg.close(); T.cfg(fail_all=0)
            pc3 = await start(br, ctx, U963); await settle(pc3, 20000); await pc3.pg.wait_for_timeout(1500)
            r963 = {'build': await ev(pc3, "return APP_BUILD"), 'server_po': (swo('W2') or {}).get('po'), 'wos_on_screen': await ev(pc3, "return db.workorders.length"),
                    'po_on_screen': await ev(pc3, "return (db.workorders.find(x=>x.id==='W2')||{}).po"), 'status': await status(pc3), 'errors': pc3.errs[:3]}
            await edit_wo(pc3, 'W1', "w.notes='edited in 963 after rollback'"); await settle(pc3); await pc3.pg.close()
            pc4 = await start(br, ctx, U964); await settle(pc4)
            r964 = {'build': await ev(pc4, "return APP_BUILD"), 'w1_notes': await ev(pc4, "return (db.workorders.find(x=>x.id==='W1')||{}).notes"), 'mig': await ev(pc4, "return V964.mig"),
                    'status': await status(pc4)}
            rec('M11', 'Rollback: 964 queues a change it cannot send, the computer goes back to 963, then forward to 964 again',
                '963 finds the queued change and sends it; 963 shows the data (from the database); back on 964 the 963 edit is there',
                {'queue_kept_in_browser_storage_by_964': 'PO-QUEUED-IN-964' in q964, 'on_963': r963, 'back_on_964': r964},
                'PO-QUEUED-IN-964' in q964 and r963['server_po'] == 'PO-QUEUED-IN-964' and r963['po_on_screen'] == 'PO-QUEUED-IN-964' and r964['w1_notes'] == 'edited in 963 after rollback')
            await ctx.close()
        # ---------------- M12 sign-in waits / static checks ----------------
        # ---------------- M13 memory stays bounded under a write loop when browser storage is full ----------------
        if want('M13'):
            LOOP_A = """lim=>{const t0=performance.now();let i=0,threw=0,s=1<<20,guard=0;const big='x'.repeat(1<<20);
              for(;i<200;i++){if(performance.now()-t0>lim)break;try{localStorage.setItem('__run'+i,big)}catch(e){threw++;break}}
              while(s>=512&&guard++<200000&&performance.now()-t0<lim){try{localStorage.setItem('__run'+(i++),'x'.repeat(s))}catch(e){threw++;s>>=1}}
              return {writes:i,threw,ended_by_refusal:s<512,timed_out:performance.now()-t0>=lim,ms:Math.round(performance.now()-t0)}}"""
            LOOP_B = """lim=>{const t0=performance.now();let v='',prev=null,err='';for(let k=0;k<400&&performance.now()-t0<lim;k++){v+='y'.repeat(65536);
              try{localStorage.setItem('__grow',v);prev=v.length}catch(e){err=e.name;break}}
              const kept=(localStorage.getItem('__grow')||'').length;return {last_accepted_len:prev,refused_len:err?v.length:null,error:err,kept_len:kept}}"""
            async def heap(cdp):
                await cdp.send('HeapProfiler.collectGarbage'); await asyncio.sleep(0.3); h = await cdp.send('Runtime.getHeapUsage'); return round(h['usedSize'] / 1048576, 1)
            async def m13(url, lim, full=True):
                seed(n_wo=3); ctx = await newctx(br); junk = await fill_junk(ctx, leave=0)
                pc = await start(br, ctx, url); cdp = await ctx.new_cdp_session(pc.pg); await cdp.send('HeapProfiler.enable')
                r = {'build': await ev(pc, "return APP_BUILD"), 'junk': junk}
                r['keep_written'] = await ev(pc, "try{localStorage.setItem('m13_keep','KEEP-1');return localStorage.getItem('m13_keep')}catch(e){return 'ERR '+e.name}")
                r['heap_before_mb'] = await heap(cdp)
                # B first (one value growing past the per-item limit, on an empty budget), then A (write until refused)
                r['loop_B'] = await pc.pg.evaluate(LOOP_B, lim); r['loop_B']['why'] = await ev(pc, "return window.V964&&V964.capped?V964.capped.why:null")
                r['loop_A'] = await pc.pg.evaluate(LOOP_A, lim)
                await pc.pg.wait_for_timeout(800); r['heap_after_mb'] = await heap(cdp)
                r['heap_growth_mb'] = round(r['heap_after_mb'] - r['heap_before_mb'], 1)
                r['layer'] = await ev(pc, "const V=window.V964;return V?{overBytes:V.overBytes,overBy:V.overBy||null,overKeys:V.over?V.over.size:0,cap:V.cap||null,capped:V.capped||null,refused:V.refused?V.refused.size:null}:null")
                r['status'] = await status(pc); r['status_red'] = await ev(pc, "const e=document.getElementById('cloudStat');return e?getComputedStyle(e).color:''")
                txt = await details(pc); r['details'] = [l for l in txt.split('\n') if 'Local database' in l or 'storage is full' in l][:3]
                r['keep_after_loops'] = await ev(pc, "return localStorage.getItem('m13_keep')")
                await pc.pg.screenshot(path=SHOTS + f"M13_write_loop_{r['build'].replace('.', '_')}{'' if url == U964 else '_precap'}.png")
                if not full: await ctx.close(); return r
                # a change made now (offline, so it must wait in the upload queue) is kept and reaches the database after a restart
                await ctx.set_offline(True); r['edit'] = await edit_wo(pc, 'W1', "w.po='M13-AFTER-CAP'"); await pc.pg.wait_for_timeout(1500)
                r['queued'] = 'M13-AFTER-CAP' in (await ev(pc, "return localStorage.getItem('tms_cloud_outbox_v1')||''"))
                await pc.pg.close(); await ctx.set_offline(False)
                pc2 = await start(br, ctx, url); await settle(pc2, 20000); await pc2.pg.wait_for_timeout(1500)
                r['server_po_after_restart'] = (swo('W1') or {}).get('po'); r['keep_after_restart'] = await ev(pc2, "return localStorage.getItem('m13_keep')")
                r['dialogs'] = pc.dialogs[:3] + pc2.dialogs[:3]; r['errs'] = (pc.errs + pc2.errs)[:3]
                await ctx.close(); return r
            a = await m13(U964, 60000)
            cap = (a['layer'] or {}).get('cap') or {}
            hard = cap.get('other', 0)  # the loops write keys of the 'other' class
            ok = (a['loop_A']['ended_by_refusal'] and not a['loop_A']['timed_out'] and a['loop_B']['error'] == 'QuotaExceededError' and a['loop_B']['why'] == 'item'
                  and a['loop_B']['last_accepted_len'] == cap.get('key') and a['loop_B']['kept_len'] == a['loop_B']['last_accepted_len'] and (a['layer']['overBy'] or {}).get('other', 1 << 40) <= hard
                  and a['heap_growth_mb'] < 48 and 'Computer storage is full' in a['status'] and a['status_red'] == 'rgb(204, 0, 0)'
                  and any('Computer storage is full' in d for d in a['details']) and a['keep_after_loops'] == 'KEEP-1' and a['keep_after_restart'] == 'KEEP-1'
                  and a['queued'] and a['server_po_after_restart'] == 'M13-AFTER-CAP' and not a['dialogs'] and not a['errs'])
            out = {'964': a}
            pre = os.environ.get('U964PRE')  # optional reference: the same loops on the build without the cap (time-boxed)
            if pre:
                try: out['964_precap_reference'] = await asyncio.wait_for(m13(pre, 3000, full=False), 120)
                except asyncio.TimeoutError: out['964_precap_reference'] = {'FAILED': 'page stopped answering within 120 s (the writes are never refused)'}
                except Exception as e: out['964_precap_reference'] = {'FAILED': type(e).__name__ + ': ' + str(e).split('\n')[0][:300]}
            rec('M13', 'Browser storage full; a page keeps writing (write-until-error loop, and one value growing past 1 M characters)',
                'both loops end because the write is refused; kept size within the limit of their class; page memory stays bounded (< 48 MB growth); '
                'status red "Computer storage is full" and Sync details explain it; values kept before are untouched; a change made afterwards (offline) is kept and reaches the database after a restart; no pop-ups',
                out, ok)
        # ---------------- M14 after the cap has refused writes, nothing the user typed is lost ----------------
        if want('M14'):
            LOOPS = """()=>{let v='';for(let k=0;k<40;k++){v+='y'.repeat(65536);try{localStorage.setItem('__grow',v)}catch(e){break}}
              let i=0,s=1<<20,g=0;while(s>=512&&g++<200000){try{localStorage.setItem('__run'+(i++),'x'.repeat(s))}catch(e){s>>=1}}
              return {capped:!!(V964.capped),refused:V964.refused.size,overBytes:V964.overBytes}}"""
            seed(n_wo=3); ctx = await newctx(br); junk = await fill_junk(ctx, leave=0)
            pc = await start(br, ctx, U964); r = {'build': await ev(pc, "return APP_BUILD"), 'junk': junk}
            est_id = await pc.use(); await pc.settle(); r['est_created_on_server'] = bool(T.rec(est_id))
            r['cap_hit'] = await pc.pg.evaluate(LOOPS)
            await ctx.set_offline(True)
            r['wo_save'] = await edit_wo(pc, 'W1', "w.po='M14-WO-AFTER-CAP'")
            await pc.type(' M14-TYPED-EST', delay=40); await pc.pg.wait_for_timeout(3000)  # real keystrokes in the estimate's customer field
            dk = await ev(pc, "return estDraftPre()+'-'+EST.session"); old_session = await ev(pc, "return EST.session")
            r['est_on_screen'] = 'M14-TYPED-EST' in json.dumps(await pc.cur())
            r['draft_kept_on_this_computer'] = 'M14-TYPED-EST' in (await ev(pc, "return localStorage.getItem(" + json.dumps(dk) + ")||''"))
            r['draft_refused_by_cap'] = await ev(pc, "return V964.refused.has(" + json.dumps(dk) + ")")
            r['wo_queued'] = 'M14-WO-AFTER-CAP' in (await ev(pc, "return localStorage.getItem('tms_cloud_outbox_v1')||''"))
            r['status_offline'] = await status(pc); r['est_status_offline'] = (await pc.info())['status']
            await pc.pg.screenshot(path=SHOTS + 'M14_typed_after_cap_offline.png')
            await pc.pg.close(); await ctx.set_offline(False)  # the app is closed while offline; then the computer is back online
            pc2 = await start(br, ctx, U964); await settle(pc2, 20000); await pc2.settle(4000); await pc2.pg.wait_for_timeout(2000)
            r['diag_after_reopen'] = await ev(pc2, "return {draft_key_visible:v964Keys().includes(" + json.dumps(dk) + "),draft_still_stored:!!localStorage.getItem(" + json.dumps(dk) + "),"
                                              "old_window:estLocalState(" + json.dumps(old_session) + "),merged_drafts:(EST.dropDrafts||[]).length,"
                                              "customer_on_screen:((EST.ed.getState().estimates.find(e=>e.id===" + json.dumps(est_id) + ")||{}).customer||'').slice(-40),est_status:(document.querySelector('.est-host .sbs')||{}).innerText||''}")
            srv = T.rec(est_id) or {}
            r['server_wo_po'] = (swo('W1') or {}).get('po'); r['server_est_customer'] = ((srv.get('e') or {}).get('customer') or '')[-40:]
            r['status_after'] = await status(pc2); r['dialogs'] = pc.dialogs[:3] + pc2.dialogs[:3]; r['errs'] = (pc.errs + pc2.errs)[:3]
            await pc2.pg.screenshot(path=SHOTS + 'M14_after_restart_online.png')
            await ctx.close()
            ok = (r['cap_hit']['capped'] and r['est_created_on_server'] and r['wo_save']['ok'] and r['est_on_screen']
                  and r['draft_kept_on_this_computer'] and not r['draft_refused_by_cap'] and r['wo_queued']
                  and r['server_wo_po'] == 'M14-WO-AFTER-CAP' and 'M14-TYPED-EST' in r['server_est_customer'] and not r['dialogs'] and not r['errs'])
            rec('M14', 'Storage cap already refusing writes; offline, the user saves a work order and types into an estimate; the app is closed, then reopened online',
                'the work-order change waits in the upload queue and the typed estimate text is kept on this computer (never refused by the cap); '
                'after reopening online both reach the database without any user action; no pop-ups or errors', r, ok)
        # ---------------- M15 every key walk sees keys kept in the local database; other windows see them too ----------------
        if want('M15'):
            seed(n_wo=3); ctx = await newctx(br); junk = await fill_junk(ctx, leave=0); r = {'junk': junk}
            K = lambda w: ST + '_wo_edit_lock_' + w
            async def raw_ls(pc, k): return await pc.pg.evaluate("k=>{for(let i=0;i<localStorage.length;i++)if(localStorage.key(i)===k)return true;return false}", k)
            async def in_idb(pc, k): await pc.pg.wait_for_timeout(600); d = await pc.pg.evaluate(IDBDUMP); return bool(d and k in d)
            async def where(pc, k): return {'browser_storage': await raw_ls(pc, k), 'local_db_only': await ev(pc, "return V964.over.has(" + json.dumps(k) + ")")}
            async def owner(pc, w): return await ev(pc, "const o=v16LockOwner(" + json.dumps(w) + ");return o?o.user:null")
            A = await start(br, ctx, user='izzy', uid='uid-a'); B = await start(br, ctx, user='wade', uid='uid-b', admin=False)
            wins = [A, B]
            # 1) izzy opens W1: the edit lock can only be kept in the local database (browser storage full)
            await ev(A, "v9OpenWO('W1');return 1"); await A.pg.wait_for_timeout(900)
            r['1_lock_W1_where'] = await where(A, K('W1')); r['1_lock_W1_in_idb'] = await in_idb(A, K('W1'))
            # 2) wade, in another window of the same computer, opens W1: read-only, held by izzy
            r['2_wade_sees_owner'] = await owner(B, 'W1')
            await ev(B, "v9OpenWO('W1');return 1"); await B.pg.wait_for_timeout(700)
            r['2_wade_read_only'] = await ev(B, "return v16WOReadOnly.has('W1')")
            await ev(B, "mdiTryClose('wo-detail:W1',true);return 1")
            # 3) izzy closes W1 (real close): the lock is released everywhere
            await ev(A, "mdiTryClose('wo-detail:W1',true);return 1"); await A.pg.wait_for_timeout(900)
            r['3_after_close'] = {'wade_sees_owner': await owner(B, 'W1'), 'key_listed_A': await ev(A, "return v964Keys().includes(" + json.dumps(K('W1')) + ")"),
                                  'key_listed_B': await ev(B, "return v964Keys().includes(" + json.dumps(K('W1')) + ")"), 'in_idb': await in_idb(A, K('W1'))}
            # 4) izzy opens W2, then signs out (real sign-out path: v70ReleaseAllLocks)
            await ev(A, "v9OpenWO('W2');return 1"); await A.pg.wait_for_timeout(900)
            r['4_lock_W2_where'] = await where(A, K('W2'))
            r['4_signout'] = await ev(A, "try{logoutFinish();return 'logoutFinish'}catch(e){v70ReleaseAllLocks();return 'v70ReleaseAllLocks after: '+String(e&&e.message||e).slice(0,80)}")
            await B.pg.wait_for_timeout(900)
            r['4_after_signout'] = {'wade_sees_owner': await owner(B, 'W2'), 'key_listed_B': await ev(B, "return v964Keys().includes(" + json.dumps(K('W2')) + ")"), 'in_idb': await in_idb(B, K('W2'))}
            # 5) izzy (new window) opens W3 and closes the window without signing out (pagehide release)
            A2 = await start(br, ctx, user='izzy', uid='uid-a'); wins.append(A2)
            await ev(A2, "v9OpenWO('W3');return 1"); await A2.pg.wait_for_timeout(900)
            r['5_lock_W3_where'] = await where(A2, K('W3'))
            await A2.pg.close(); await B.pg.wait_for_timeout(1200)
            r['5_after_window_closed'] = {'wade_sees_owner': await owner(B, 'W3'), 'in_idb': await in_idb(B, K('W3'))}
            # the lock is also shared with other computers through the database (key lock:W3). Closing the whole app with a
            # work order open does not delete that copy (the same in 963, measured: dbg d15d); it runs out after 60 s.
            cl = [x['value'] for x in T.http('/dump')['rows'] if x['key'] == 'lock:W3' and x['value']]
            r['5_database_copy_after_app_closed'] = {'present': bool(cl), 'expires_in_s': round((cl[0]['expires'] / 1000 - time.time()), 1) if cl else None}
            C = await start(br, ctx, user='wade', uid='uid-b', admin=False); wins.append(C)
            await ev(C, "v9OpenWO('W3');return 1"); await C.pg.wait_for_timeout(700)
            r['5_new_window_wade_W3_at_once'] = {'owner': await owner(C, 'W3'), 'read_only': await ev(C, "return v16WOReadOnly.has('W3')")}
            await ev(C, "mdiTryClose('wo-detail:W3',true);return 1")
            if cl:  # wait until the database copy has run out, then wade opens it again
                await C.pg.wait_for_timeout(int(max(0, cl[0]['expires'] / 1000 - time.time()) * 1000) + 4000)
            await ev(C, "v9OpenWO('W3');return 1"); await C.pg.wait_for_timeout(700)
            r['5_new_window_wade_W3_after_expiry'] = {'owner': await owner(C, 'W3'), 'read_only': await ev(C, "return v16WOReadOnly.has('W3')")}
            await ev(C, "mdiTryClose('wo-detail:W3',true);return 1")
            # 6) an expired lock kept only in the local database is removed by the 3-second clean-up
            await ev(B, "localStorage.setItem(" + json.dumps(K('W9')) + ",JSON.stringify({user:'ghost',token:'t',expires:Date.now()-1000}));return 1")
            r['6_expired_where'] = await where(B, K('W9')); await B.pg.wait_for_timeout(4000)
            r['6_after_cleanup'] = {'listed_B': await ev(B, "return v964Keys().includes(" + json.dumps(K('W9')) + ")"), 'listed_C': await ev(C, "return v964Keys().includes(" + json.dumps(K('W9')) + ")"), 'in_idb': await in_idb(B, K('W9'))}
            # 7) notification history kept only in the local database is listed (in another window too)
            NK = 'v65_hist_m15_izzy'
            await ev(B, "localStorage.setItem('" + NK + "',JSON.stringify([{t:'M15-NOTE',at:Date.now()}]));return 1"); await B.pg.wait_for_timeout(500)
            r['7_note_where'] = await where(B, NK)
            Dn = await start(br, ctx, user='izzy', uid='uid-a'); wins.append(Dn)
            r['7_izzy_history'] = await ev(Dn, "return {keys:v65Keys('hist'),has:JSON.stringify(v65Rd('hist',[])).includes('M15-NOTE')}")
            # 8) an old estimate-window heartbeat and 9) a local-only estimate, both kept only in the local database, then a new window opens
            AK = 'tms937-alive:m15old'; LK = 'tms937est:westmore:est:M15LOCAL'
            rec_local = {'v': 937, 'm': {'id': 'M15LOCAL', 'owner': 'local:izzy', 'ownerName': 'Izzy', 'created': '2026-12-07T10:00:00.000Z', 'createdBy': 'local:izzy', 'modBy': '', 'modByName': '', 'modAt': '2026-12-07T10:00:00.000Z', 'rev': 1, 'session': 'oldsess1', 'tpl': ''},
                         'e': {'id': 'M15LOCAL', 'number': 'M15', 'customer': 'M15-LOCAL-ONLY', 'date': '2026-12-07', 'items': []}, 'w': None}
            await ev(B, "localStorage.setItem('" + AK + "',String(Date.now()-2*86400000));localStorage.setItem('" + LK + "'," + json.dumps(json.dumps(rec_local)) + ");return 1")
            r['8_alive_where'] = await where(B, AK); r['9_local_est_where'] = await where(B, LK)
            r['9_listed_by_ESTB'] = await ev(Dn, "return ESTB.lkeys('est:')")
            r['8_9_in_idb_before'] = {'alive': await in_idb(B, AK), 'local_est': await in_idb(B, LK)}
            D = await start(br, ctx, user='izzy', uid='uid-a'); wins.append(D); await D.pg.wait_for_timeout(2500)
            r['8_after_new_window'] = {'listed': await ev(D, "return v964Keys().includes('" + AK + "')"), 'in_idb': await in_idb(D, AK)}
            srv = T.rec('M15LOCAL') or {}
            r['9_local_est_on_server'] = ((srv.get('e') or {}).get('customer'))
            r['dialogs'] = sum([w.dialogs for w in wins], [])[:3]; r['errs'] = sum([w.errs for w in wins], [])[:3]
            await D.pg.screenshot(path=SHOTS + 'M15_new_window.png')
            await ctx.close()
            ok = (r['1_lock_W1_where'] == {'browser_storage': False, 'local_db_only': True} and r['1_lock_W1_in_idb']
                  and r['2_wade_sees_owner'] == 'izzy' and r['2_wade_read_only']
                  and r['3_after_close'] == {'wade_sees_owner': None, 'key_listed_A': False, 'key_listed_B': False, 'in_idb': False}
                  and r['4_lock_W2_where']['local_db_only'] and r['4_after_signout'] == {'wade_sees_owner': None, 'key_listed_B': False, 'in_idb': False}
                  and r['5_lock_W3_where']['local_db_only'] and r['5_after_window_closed'] == {'wade_sees_owner': None, 'in_idb': False}
                  and (r['5_new_window_wade_W3_at_once'] == {'owner': None, 'read_only': False} or (r['5_database_copy_after_app_closed']['present'] and r['5_new_window_wade_W3_at_once']['owner'] == 'izzy'))
                  and r['5_new_window_wade_W3_after_expiry'] == {'owner': None, 'read_only': False}
                  and r['6_expired_where']['local_db_only'] and r['6_after_cleanup'] == {'listed_B': False, 'listed_C': False, 'in_idb': False}
                  and r['7_note_where']['local_db_only'] and NK in r['7_izzy_history']['keys'] and r['7_izzy_history']['has']
                  and r['8_alive_where']['local_db_only'] and r['9_local_est_where']['local_db_only'] and 'est:M15LOCAL' in (r['9_listed_by_ESTB'] or [])
                  and r['8_9_in_idb_before'] == {'alive': True, 'local_est': True}
                  and r['8_after_new_window'] == {'listed': False, 'in_idb': False} and r['9_local_est_on_server'] == 'M15-LOCAL-ONLY'
                  and not r['dialogs'] and not r['errs'])
            rec('M15', 'Browser storage full, so locks and small settings are kept only in the local database; two users in two windows of one computer: '
                'lock seen by the other window, released by close / sign-out / closing the window, expired lock cleaned up, notification history, '
                'old estimate-window heartbeat, local-only estimate',
                'each key is really only in the local database; every listing sees it; the other window sees each lock and each release at once; '
                'after a release no copy is left in the local database; a new window can edit at once, or - when the app was closed with the work order open and its '
                'database copy (shared with other computers, unchanged since 963) is still there - as soon as that copy runs out (60 s); the old heartbeat is removed; the local-only estimate is listed '
                'and uploaded when Estimates opens; no pop-ups or errors', r, ok)
        if want('M12'):
            src = open('C:/Users/USER/Desktop/PCS/h/index.html', encoding='utf-8').read()
            head_pos = src.find('V964: local storage layer'); first_app_script = src.find('<script', src.find('V964: local storage layer') + 10)
            rec('M12', 'Build checks: the storage layer is the first script of the page; sign-in waits for it; key listings include the local database',
                'storage layer inside the document <head> before any other script; await v964Ready() before signInWithPassword; 3 key listings use v964Keys()',
                {'layer_offset': head_pos, 'first_script_is_layer': src.find('<script') < head_pos < first_app_script, 'signin_waits': 'await v964Ready();}catch(e){}\n   const a=await sb.auth.signInWithPassword' in src,
                 'v964Keys_uses': src.count('window.v964Keys?v964Keys():Object.keys(localStorage)')},
                0 < head_pos < 400 and 'await v964Ready();}catch(e){}\n   const a=await sb.auth.signInWithPassword' in src and src.count('window.v964Keys?v964Keys():Object.keys(localStorage)') == 3)
        await br.close()
    print('SUMMARY', sum(r['result'] == 'PASS' for r in RES), '/', len(RES))
if __name__ == '__main__': asyncio.run(main())
