"""1.0.969 one truck per truck number (owner's rule of 8 Dec 2026) against the REAL isolated test branch: real sign-ins
(izzy = master, wade = standard user), the real app, real live updates. Separate browser contexts = separate computers.
The data seeded is the production shape of truck 273006 (three names, two work orders, fleet / PTI / last-odometer /
sheet-sync entries) with made-up VINs and notes, plus decoys 2730061 and 73006 and the 489872 names (merged since the owner's OK).
The Google Sheet and Samsara are not reachable from the test branch: their rows / vehicles are handed to the same
app functions the sync and the Samsara poll use (v965SheetRemote, v92Sync, fmAutoAdd, fmAutoApply).
usage: REAL_APP=http://localhost:8791/v969.html python3 tT969.py <label> [ids]"""
import asyncio, json, os, sys, time, copy
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1] if len(sys.argv) > 1 else 'x'; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
EV = '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/up/evidence'; OUT = f'{EV}/tT969_{LABEL}.json'; RES = []
BAK = '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real/bak'
OLD = os.environ.get('OLD_APP', 'http://localhost:8791/v962.html'); NEW = os.environ.get('REAL_APP', 'http://localhost:8791/v969.html')
def want(i): return ONLY is None or i in ONLY
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated test branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:500], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
def bak(k): return (json.load(open(f'{BAK}/{k}.json')) or {}).get('value')
def T(name, **k):
    t = {'truck': name, 'type': 'CS', 'year': '2024', 'make': 'Volvo', 'model': 'VNL', 'license': '', 'state': '', 'vin': '', 'inSvc': '', 'status': 'Active',
         'off': '', 'odom': '0', 'lastSvc': '', 'nextSvc': '', 'down': '', 'scheduled': [], 'completed': [], 'registrationExp': '', 'dotDue': ''}
    t.update(k); return t
def WO(i, unit, st='Completed'):
    return {'id': i, 'unit': unit, 'truck': unit, 'unitType': 'Truck', 'status': st, 'opened': '2026-11-13', 'notes': 'test ' + i, 'vendor': 'V0', 'po': '', 'odom': '',
            'problem': 'p', 'lines': [], 'services': [], 'files': [], '_cid': 'c-' + i}
def seed():
    trucks = [T('585512', odom='271,934', odomDate='12/01/2026', vin='TESTVIN585512'),
              T('273006 SUB', off='Penske', notes='rental notes', completed=[{'code': 'WO', 'cost': '0.00', 'date': '11/19/26', 'woId': '108', 'notes': 'tire hub', 'lineIndex': 0, 'description': 'tire hub'}]),
              T('273006', make='VOLVO TRUCK', odom='570,338', odomDate='11/13/2026', license='3405089', vin='TESTVIN273006'),
              T('SUBUNIT 273006', odom='451,903', odomDate='12/07/2026', lastSvc='11/17/26', vin='TESTVIN273006', notes='chains bought',
                completed=[{'code': 'Snow Chains', 'cost': '405.94', 'date': '11/16/2026', 'woId': '123', 'notes': 'Snow Chains', 'lineIndex': 0, 'description': 'Snow Chains'}]),
              T('2730061', odom='100,001', odomDate='12/01/2026'), T('73006', odom='200,002', odomDate='12/01/2026'),
              T('489872 (Sub)', status='Inactive', odom='314,385', odomDate='11/01/2026', down='Y')]
    trucks += [T(str(600100 + i), odom='%d' % (100000 + i), odomDate='12/01/2026') for i in range(80)] + [T('699999', odom='1', odomDate='12/01/2026')]   # production has 86 trucks: the list scrolls
    fleet = [f for f in (bak('db:fleet') or []) if f.get('id') != '273006']
    base = next(f for f in bak('db:fleet') if f['id'] == '273006')
    for nm, h in (('273006', 3), ('273006 SUB', 1), ('SUBUNIT 273006', 2)):
        e = copy.deepcopy(base); e['id'] = nm; e['hist'] = [{'ts': '2026-11-1%dT00:00:00Z' % i, 'by': 't', 'text': nm + ' note %d' % i} for i in range(h)]; fleet.append(e)
    pti = [r for r in (bak('db:pti') or []) if '273006' not in str(r.get('t'))]
    for w in ('2026-11-16', '2026-11-23'):
        for nm in ('273006 SUB', '273006', 'SUBUNIT 273006'):
            pti.append({'d': '', 'k': 'truck', 'n': '', 't': nm, 'w': w, 'dt': '', 'id': 'p' + nm[:3] + w[-2:] + str(len(pti)), 'ok': 1 if nm == '273006' and w.endswith('16') else 0, 'req': '', 'asked': 0})
    last = {k: v for k, v in (bak('db:truckLast') or {}).items() if '273006' not in k}
    last['273006'] = {'odom': 570338, 'at': '2026-11-13', 'off': False}; last['SUBUNIT 273006'] = {'odom': 451903, 'at': '2026-12-07', 'off': False}
    ss = copy.deepcopy(bak('db:sheetSync') or {}); ss.setdefault('ids', [])
    ss['ids'] = [x for x in ss['ids'] if '273006' not in x] + ['273006', '273006 SUB', 'SUBUNIT 273006', '273006 SUB-2']
    fo = [f for f in (bak('db:fleetOff') or []) if f.get('id') not in ('273006',)]
    rows = [('trucks', trucks), ('db:fleet', fleet), ('db:pti', pti), ('db:truckLast', last), ('db:sheetSync', ss), ('db:fleetOff', fo),
            ('db:workorders', [WO('W1', '585512', 'Open'), WO('108', '273006 SUB'), WO('123', 'SUBUNIT 273006')]), ('db:fleetDeleted', []),
            ('db:truckAlias', bak('db:truckAlias') or {}), ('db:fleetSheetOut', bak('db:fleetSheetOut') or [])]
    for k, v in rows:   # the server refuses to shrink a list below 75% in one write: shrink in steps first
        cur = R.get(k)
        while isinstance(cur, list) and isinstance(v, list) and len(cur) > max(len(v), 9) and len(cur) - len(v) >= 3 and len(v) < len(cur) * 0.75:
            cur = cur[:max(len(v), -(-len(cur) * 76 // 100))]; print('step', k, len(cur), R.seed([{'company': 'westmore', 'key': k, 'value': cur}]))
    r = R.seed([{'company': 'westmore', 'key': k, 'value': v} for k, v in rows]); print('seed', r)
    assert r.get('ok') == len(rows), r
    R.db('del', 'westmore', 'db:truckMergeOK')
def same(name):   # trucks in the database whose number is 273006 (exact number, sub-unit words ignored)
    import re
    out = []
    for t in (R.get('trucks') or []):
        s = re.sub(r'(?<![a-z])(sub[\s\-_.]*unit|subunit|substitute|sub)(?![a-z])', ' ', str(t.get('truck')).lower())
        tk = [x for x in re.split(r'[\s\-_.#:/()\[\],]+', s) if x]
        if tk == [name]: out.append(t)
    return out
async def until(pc, js, secs):
    t = time.time()
    while time.time() - t < secs:
        try:
            if await pc.js(js): return round(time.time() - t, 1)
        except Exception: pass
        await pc.pg.wait_for_timeout(500)
    return None
def dbwait(fn, secs=40):
    t = time.time()
    while time.time() - t < secs:
        try:
            v = fn()
            if v: return v
        except Exception: pass
        time.sleep(1.5)
    return None
NOTICE = "const sh=document.getElementById('v13Notice');return sh&&!sh.hidden?((document.getElementById('v13NoticeMessage')||{}).textContent||''):''"
OKN = "const b=document.getElementById('v13NoticeOk');if(b)b.click();return 1"
YES = "const s=document.getElementById('v11ConfirmShade');if(!s||s.hidden)return 'no dialog';const m=s.querySelector('#v11ConfirmText').textContent;s.querySelector('#v11ConfirmYes').click();return m"
async def trucks_shot(pc, fn):
    await pc.js("setRibbon('lists');if(!mdiWindows.has('listtrucks'))mdiOpen('listtrucks');else v5Rerender('listtrucks');v5Filters.listtrucks='All';v5Rerender('listtrucks');return 1")
    await pc.pg.wait_for_timeout(1500)
    await pc.pg.screenshot(path=f'{EV}/' + fn.replace('.png', '_top.png'), full_page=False)
    await pc.js("const w=mdiWindows.get('listtrucks');if(w&&w.el){w.el.querySelectorAll('*').forEach(e=>{if(e.scrollHeight>e.clientHeight+4&&getComputedStyle(e).overflowY!=='visible')e.scrollTop=e.scrollHeight;});}return 1")
    await pc.pg.wait_for_timeout(600)
    await pc.pg.screenshot(path=f'{EV}/{fn}', full_page=False)
    # the last row of the grid is inside the visible part of its scroll box
    return await pc.js("""const w=mdiWindows.get('listtrucks');if(!w||!w.el)return {err:'no window'};
      const rows=[...w.el.querySelectorAll('tbody tr')].filter(r=>r.offsetParent);if(!rows.length)return {err:'no rows'};const last=rows[rows.length-1];
      let box=last.parentElement;while(box&&box!==w.el&&!(box.scrollHeight>box.clientHeight+2&&getComputedStyle(box).overflowY!=='visible'))box=box.parentElement;
      const rb=last.getBoundingClientRect(),bb=(box||w.el).getBoundingClientRect(),wb=w.el.getBoundingClientRect();
      return {rows:rows.length,last:last.textContent.trim().slice(0,60),lastBottom:Math.round(rb.bottom),boxBottom:Math.round(bb.bottom),winBottom:Math.round(wb.bottom),visible:rb.bottom<=Math.min(bb.bottom,wb.bottom)+1,
              names:rows.map(r=>(r.querySelector('td')||{}).textContent||'').map(s=>s.trim())}""")
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        async def pc(n, e, app):
            R.APP = app; return await R.PC(n, e).start(br)
        seed()
        # ---------- before: what users see today (production build 1.0.962) ----------
        W0 = await pc('Wade-962', 'wade@pcs.test', OLD)
        b = await trucks_shot(W0, f'tT969_{LABEL}_trucks_before.png'); print('before', b)
        await W0.ctx.close()
        rec('T0', 'Trucks list before (1.0.962, production build)', '273006 appears three times', {'names': b.get('names'), 'last_row_visible': b.get('visible'), 'geom': {k: b.get(k) for k in ('lastBottom', 'boxBottom', 'winBottom')}},
            sum(1 for n in (b.get('names') or []) if '273006' in n and n not in ('2730061',)) == 3)
        # ---------- T1 merge on the master's computer ----------
        I = await pc('Izzy', 'izzy@pcs.test', NEW)
        dt = dbwait(lambda: len(same('273006')) == 1 and same('273006')[0]['truck'] == '273006 Sub', 60)
        await I.settle()
        t = (same('273006') or [{}])[0]; wos = {w['id']: w['unit'] for w in (R.get('db:workorders') or [])}
        fl = [f['id'] for f in (R.get('db:fleet') or []) if '273006' in f['id'] and f['id'] != '2730061']
        pti = [(r['t'], r['w'], r.get('ok')) for r in (R.get('db:pti') or []) if '273006' in str(r['t'])]
        tl = {k: v for k, v in (R.get('db:truckLast') or {}).items() if '273006' in k and k != '2730061'}
        ss = [x for x in (R.get('db:sheetSync') or {}).get('ids', []) if '273006' in x]
        allt = {x['truck']: x for x in (R.get('trucks') or [])}
        act = {'secs': dt, 'trucks_with_number_273006': [x['truck'] for x in same('273006')], 'odom': t.get('odom'), 'odomDate': t.get('odomDate'), 'license': t.get('license'),
               'off': t.get('off'), 'vin': t.get('vin'), 'notes': t.get('notes'), 'completed_woIds': sorted(c.get('woId') for c in t.get('completed', [])), 'mergedFrom': t.get('mergedFrom'),
               'wo_units': wos, 'fleet_ids': fl, 'pti': pti, 'truckLast': tl, 'sheet_ids': ss,
               'decoys': {k: allt.get(k, {}).get('odom') for k in ('2730061', '73006')}, 'trucks_489872': {k: (v.get('status'), v.get('odom')) for k, v in allt.items() if '489872' in k},
               'fleetOff_489872': [f['id'] for f in (R.get('db:fleetOff') or []) if '489872' in f['id']]}
        rec('T1', '273006 SUB + 273006 + SUBUNIT 273006 become one truck "273006 Sub" everywhere; nothing lost; decoys untouched; 489872 (Sub) / Sub Unit489872 become one inactive "489872 Sub" (owner OK 8 Dec)',
            'one record 273006 Sub, odometer 451,903 (latest reading), license/ownership/notes kept, WOs 108+123 on it, one fleet entry, PTI one row per week, decoys unchanged; one 489872 Sub, still Inactive, odometer 314,385, one inactive-list entry', act,
            dt is not None and act['trucks_with_number_273006'] == ['273006 Sub'] and t.get('odom') == '451,903' and t.get('license') == '3405089' and t.get('off') == 'Penske'
            and 'rental notes' in (t.get('notes') or '') and 'chains bought' in (t.get('notes') or '') and act['completed_woIds'] == ['108', '123']
            and wos.get('108') == '273006 Sub' and wos.get('123') == '273006 Sub' and fl == ['273006 Sub'] and sorted(pti) == [('273006 Sub', '2026-11-16', 1), ('273006 Sub', '2026-11-23', 0)]
            and list(tl) == ['273006 Sub'] and ss == ['273006 Sub'] and act['decoys'] == {'2730061': '100,001', '73006': '200,002'} and act['trucks_489872'] == {'489872 Sub': ('Inactive', '314,385')}
            and act['fleetOff_489872'] == ['489872 Sub'])
        fh = next((f for f in (R.get('db:fleet') or []) if f['id'] == '273006 Sub'), {})
        rec('T1b', 'fleet history of the three names joined', '3+1+2 notes kept', len([h for h in fh.get('hist', []) if '273006' in h.get('text', '')]),
            len([h for h in fh.get('hist', []) if 'note' in h.get('text', '')]) == 6)
        a = await trucks_shot(I, f'tT969_{LABEL}_trucks_after.png'); print('after', a)
        rec('T1c', 'Trucks list after: one 273006 Sub row; last row not cut off', 'one row, last row inside the visible box', {k: a.get(k) for k in ('names', 'visible', 'lastBottom', 'boxBottom', 'winBottom', 'last')},
            [n for n in (a.get('names') or []) if '273006' in n and n != '2730061'] == ['273006 Sub'] and a.get('visible'))
        # ---------- T2 every source lands on the one truck (standard user's computer) ----------
        W = await pc('Wade', 'wade@pcs.test', NEW)
        await until(W, "return trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').length===1", 20)
        r = await W.js("""const out={};
          const rem=new Map(['SUB 273006','273006 SUB','Sub-273006','subunit273006','SUBUNIT 273006','273006','273006 sub','Sub Unit 273006'].map(k=>[k,{Truck:k}]));
          v965SheetRemote(rem);out.sheet=[...rem.keys()].filter(k=>/273006/.test(k));
          v92Sync({id:'SUBUNIT 273006',type:'CS',vin:'TESTVIN273006'},false,false);v92Sync({id:'Sub-273006'},false,false);
          out.mileage=v65MNewTrucks([{unit:'SUBUNIT 273006'},{unit:'273006 SUB'}]);
          out.find={};for(const k of ['SUB 273006','273006 SUB','Sub-273006','sub 273006','SUBUNIT 273006','Sub Unit273006','273006','2730061','73006','027300 6'])out.find[k]=(TMSTRUCK.find(k)||{}).truck||null;
          out.parse={};for(const k of ['SUBUNIT 123456','SUB 123456','123456 SUB','Sub-123456','sub123456','123456sub','123456 (Sub)','Sub Unit123456','SUBSTITUTE 123456','123456 SUB-2','T-12 A','123456 Rental','12345678901'])out.parse[k]=TMSTRUCK.canon(k);
          out.count=trucksData.filter(t=>TMSTRUCK.parse(t.truck)&&TMSTRUCK.parse(t.truck).n==='273006').map(t=>t.truck);save();cloudFlushNow();return out""")
        await W.js("TMSV5.equipment('trucks','new');return 1"); await W.pg.wait_for_timeout(800)
        await W.js("const f=document.getElementById('v5EquipForm');f.querySelector('[name=truck]').value='Sub 273006';f.requestSubmit();return 1"); await W.pg.wait_for_timeout(800)
        r['add_alert'] = await W.js(NOTICE); await W.js(OKN)
        await W.js("try{TMS.closeEditor(true)}catch(e){}return 1"); await W.settle()
        n_db = [x['truck'] for x in same('273006')]
        rec('T2', 'sheet rows, fleet sync, mileage import, Lists Add with SUB / SUBUNIT / Sub- / no-space variants all land on "273006 Sub"; exact number only',
            'one truck; 2730061 and 73006 never matched', dict(r, db=n_db),
            set(r['sheet']) == {'273006 Sub'} and r['mileage'] == 0 and all(v == '273006 Sub' for k, v in r['find'].items() if k not in ('2730061', '73006', '027300 6'))
            and r['find']['2730061'] == '2730061' and r['find']['73006'] == '73006' and r['find']['027300 6'] is None and r['count'] == ['273006 Sub'] and n_db == ['273006 Sub']
            and ('already has number 273006' in (r['add_alert'] or '') or '273006 Sub already exists' in (r['add_alert'] or ''))
            and r['parse']['SUBUNIT 123456'] == '123456 Sub' and all(r['parse'][k] == '123456 Sub' for k in ['SUB 123456', '123456 SUB', 'Sub-123456', 'sub123456', '123456sub', '123456 (Sub)', 'Sub Unit123456', 'SUBSTITUTE 123456', '123456 SUB-2'])
            and r['parse']['T-12 A'] == 'T-12 A' and r['parse']['123456 Rental'] == '123456 Rental')
        # ---------- T3 brand-new sub-units get "123456 Sub" ----------
        r = await W.js("""v92Sync({id:'SUBUNIT 555001',type:'CS',vin:'TESTVIN555001'},false,false);v65MNewTrucks([{unit:'555003 SUB'}]);save();cloudFlushNow();return 1""")
        await W.js("TMSV5.equipment('trucks','new');return 1"); await W.pg.wait_for_timeout(800)
        await W.js("const f=document.getElementById('v5EquipForm');f.querySelector('[name=truck]').value='sub-555002';f.requestSubmit();return 1"); await W.pg.wait_for_timeout(1000)
        await W.settle()
        names = sorted(x['truck'] for x in (R.get('trucks') or []) if '55500' in x['truck'])
        rec('T3', 'new sub-units from the fleet sync, Lists > Add and the mileage import are named "N Sub"', '555001 Sub, 555002 Sub, 555003 Sub', names,
            names == ['555001 Sub', '555002 Sub', '555003 Sub'])
        # ---------- T4 Samsara link by id, odometer from Samsara ----------
        r = await I.js("""const o={};const V=(id,name,miles)=>({id,name,miles,kind:'truck'});
          let d=[V('281474976710901','SUBUNIT 273006',452100)];d.forEach(v=>v.t=v969Match(v));fmAutoApply(d);
          let t=TMSTRUCK.find('273006 Sub');o.linked=t.samsaraId;o.odom1=t.odom;
          d=[V('281474976710901','SUBUNIT 273006',451000)];d.forEach(v=>v.t=v969Match(v));fmAutoApply(d);o.odom_lower=t.odom;
          d=[V('281474976710901','TRK A (renamed in Samsara)',451050)];d.forEach(v=>v.t=v969Match(v));o.renamedSamsara=(d[0].t||{}).truck;fmAutoApply(d);o.odom2=t.odom;
          v92Sync({id:'273006 Sub',odom:'570,338'},true,true);o.after_sheet=t.odom;
          return o""")
        await I.settle()
        # app-side rename: a plain truck linked to Samsara is renamed to a sub-unit name, the link and odometer survive
        r2 = await I.js("""const V=(id,name,miles)=>({id,name,miles,kind:'truck'});trucksData.push({truck:'555004',status:'Active',odom:'0',scheduled:[],completed:[]});
          let d=[V('281474976710904','555004',120000)];d.forEach(v=>v.t=v969Match(v));fmAutoApply(d);
          const t=trucksData.find(x=>x.truck==='555004');t.truck='SUB 555004';save();TMSTRUCK.run();
          d=[V('281474976710904','555004',120500)];d.forEach(v=>v.t=v969Match(v));fmAutoApply(d);
          const u=TMSTRUCK.find('555004');return {name:u.truck,id:u.samsaraId,odom:u.odom,count:trucksData.filter(x=>/555004/.test(x.truck)).length}""")
        await I.settle()
        # another copy writes another reading: it is put back to the Samsara reading
        r['wade_sees_link_secs'] = await until(W, "return TMSTRUCK.find('273006').samsaraId==='281474976710901'&&TMSTRUCK.find('273006').odom==='451,050'", 30)
        await W.js("const t=TMSTRUCK.find('273006');t.odom='0';save();cloudFlushNow();return 1"); await W.settle()
        back = await until(W, "return TMSTRUCK.find('273006').odom==='451,050'", 30); await W.settle(); await I.settle()
        t = (same('273006') or [{}])[0]
        r.update({'rename': r2, 'other_copy_0_restored_secs': back, 'db_odom': t.get('odom'), 'db_samsaraId': t.get('samsaraId')})
        rec('T4', 'Samsara: linked by vehicle id (survives renaming on either side), odometer = Samsara reading also when lower, other copies do not override',
            '452,100 then 451,000 then 451,050; sheet 570,338 ignored; a 0 written elsewhere is put back', r,
            r['linked'] == '281474976710901' and r['odom1'] == '452,100' and r['odom_lower'] == '451,000' and r['renamedSamsara'] == '273006 Sub' and r['odom2'] == '451,050'
            and r['after_sheet'] == '451,050' and r2 == {'name': '555004 Sub', 'id': '281474976710904', 'odom': '120,500', 'count': 1} and back is not None
            and t.get('odom') == '451,050' and t.get('samsaraId') == '281474976710901')
        # ---------- T5 Inactivate the merged truck: it stays inactive ----------
        m = None
        await I.js("v19Inactivate('trucks','273006 Sub');return 1"); await I.pg.wait_for_timeout(500); await W.js("const t=trucksData.find(x=>x.truck==='600100');t.notes='race '+Date.now();save();cloudFlushNow();return 1"); await W.settle(); await I.pg.wait_for_timeout(4000); m = await I.js(YES); await I.settle()
        r = await I.js("""const rem=new Map(['273006','SUBUNIT 273006','273006 SUB'].map(k=>[k,{Truck:k}]));v965SheetRemote(rem);
          v92Sync({id:'SUBUNIT 273006'},true,true);const d=[{id:'281474976710901',name:'SUBUNIT 273006',miles:451100,kind:'truck'}];d.forEach(v=>v.t=v969Match(v));fmAutoAdd(d);fmAutoApply(d);
          TMSTRUCK.run();save();cloudFlushNow();return {sheet_left:[...rem.keys()],skipped:V965.sheetSkip,status:TMSTRUCK.find('273006').status,n:trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').length}""")
        await I.settle(); W2 = await pc('Wade-2', 'wade@pcs.test', NEW)
        await W2.pg.wait_for_timeout(12000)
        st = [(x['truck'], x.get('status')) for x in same('273006')]
        w2 = await W2.js("return trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').map(t=>[t.truck,t.status])")
        rec('T5', 'Inactivate works on the merged truck and sticks after sheet rows, fleet sync, Samsara and another computer', 'Inactive, sheet rows left out, one truck',
            dict(r, ask=m, db=st, other_pc=w2), 'Mark Truck 273006 Sub as Inactive' in (m or '') and r['sheet_left'] == [] and sorted(r['skipped']) == ['273006 Sub']
            and r['status'] == 'Inactive' and r['n'] == 1 and st == [('273006 Sub', 'Inactive')] and w2 == [['273006 Sub', 'Inactive']])
        await W2.ctx.close()
        # ---------- T6 Delete the merged truck: it does not come back ----------
        n_before = await I.js("return trucksData.length")
        await I.js("TMSUNIT.del('trucks','273006 Sub');return 1"); await I.pg.wait_for_timeout(500); await W.js("const t=trucksData.find(x=>x.truck==='600100');t.notes='race '+Date.now();save();cloudFlushNow();return 1"); await W.settle(); await I.pg.wait_for_timeout(4000); m = await I.js(YES); await I.pg.wait_for_timeout(800); await I.settle()
        r = await I.js("""const rem=new Map(['273006','SUBUNIT 273006','273006 SUB','Sub-273006'].map(k=>[k,{Truck:k}]));v965SheetRemote(rem);
          v92Sync({id:'SUBUNIT 273006',type:'CS'},true,true);v92Sync({id:'273006'},false,false);
          const d=[{id:'281474976710901',name:'SUBUNIT 273006',miles:451100,kind:'truck'},{id:'281474976710902',name:'273006',miles:1,kind:'truck'}];d.forEach(v=>v.t=v969Match(v));fmAutoAdd(d);fmAutoApply(d);
          v65MNewTrucks([{unit:'273006 SUB'}]);TMSTRUCK.run();save();cloudFlushNow();
          return {others:trucksData.length,last:trucksData[trucksData.length-1].truck,sheet_left:[...rem.keys()],cand:[...(fm.cand||new Map()).keys()],left:trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').map(t=>t.truck),deleted:db.fleetDeleted}""")
        await I.settle(); time.sleep(12)
        W3 = await pc('Wade-3', 'wade@pcs.test', NEW); await W3.pg.wait_for_timeout(12000)
        w3 = await W3.js("return trucksData.filter(t=>/273006/.test(t.truck)&&t.truck!=='2730061').map(t=>t.truck)")
        dbl = [x['truck'] for x in same('273006')]
        rec('T6', 'Delete works on the merged truck and it does not come back from the sheet, fleet sync, Samsara, mileage import or another computer', 'gone everywhere',
            dict(r, ask=m, db=dbl, other_pc=w3), 'Delete truck 273006 Sub permanently' in (m or '') and r['sheet_left'] == [] and '273006' not in r['cand'] and r['left'] == []
            and dbl == [] and w3 == [] and r['deleted'] == ['273006 Sub'] and r['others'] == n_before - 1)
        errs = [e for x in (I, W, W3) for e in x.errs if 'ERR_FAILED' not in e]
        rec('T7', 'no page errors', '[]', errs[:5], not errs)
        await br.close()
    print(sum(1 for r in RES if r['result'] == 'PASS'), '/', len(RES))
if __name__ == '__main__':
    asyncio.run(main())
