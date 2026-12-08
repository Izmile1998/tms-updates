"""1.0.972 notes dates: manual dates, per-entry date, ordering, Last update, two computers at once, reload, another
computer, idle uploads. usage: python3 t972notes.py <label> <url>"""
import asyncio, json, sys, collections
import tmulti as T, t964 as X
from playwright.async_api import async_playwright
L, URL = sys.argv[1], sys.argv[2]
def cit(i, notes): return {'id': i, 'date': '2026-09-25', 'driver': 'TEST DRIVER', 'state': 'NJ', 'cit': 'E0' + i, 'code': '', 'desc': 'TEST', 'vtype': 'Moving', 'oos': 'No', 'truck': '1', 'status': 'Open', 'outcome': 'Pending', 'files': [], 'notes': notes}
SEED = [cit('CT-T1', [{'ts': '2026-12-08T19:12:00.000Z', 'text': 'first note', 'user': 'Izzy'}, {'ts': '2026-12-08T19:18:00.000Z', 'text': 'second note', 'user': 'Izzy'}]),
        cit('CT-T2', [{'ts': '2026-03-17T12:00:00', 'text': 'imported (no zone)', 'user': ''}, {'ts': '2026-03-17T18:30:00.000Z', 'text': 'later same day', 'user': 'Izzy'}, {'ts': '2026-03-18T01:00:00.000Z', 'text': 'evening (next UTC day)', 'user': 'Izzy'}]),
        cit('CT-T3', [{'ts': '2026-11-01T15:00:00.000Z', 'text': 'base note', 'user': 'Izzy'}])]
R = []
def chk(name, ok, got=None): R.append({'check': name, 'ok': bool(ok), 'got': got}); print(('PASS ' if ok else 'FAIL ') + name, '' if ok else json.dumps(got)[:400])
NOTES = "(id=>{const D=((t)=>{const d=new Date(t),p=x=>String(x).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())});const c=db.citations.find(x=>x.id===id);return (c.notes||[]).map(n=>[D(n.ts),n.text]).sort()})"
GROUPS = "(id=>[...document.querySelectorAll('.v80-nb[data-id=\"'+id+'\"] .v80-nh span')].map(s=>s.textContent))"
ORDER = "(id=>[...document.querySelectorAll('.v80-nb[data-id=\"'+id+'\"] .v30-n .v30-x')].map(s=>s.textContent))"
def srv(id):
    for r in T.http('/dump')['rows']:
        if r['key'] == 'db:citations': return sorted([n['ts'], n['text']] for c in r['value'] if c['id'] == id for n in c.get('notes', []))
async def pop(pc, id):
    await pc.ev(f"(()=>{{const cell=document.querySelector('.v80-date[data-id=\"{id}\"]');V80.pop?V80.pop('{id}',cell):v80PopShow('{id}',cell);return 1}})()"); await pc.pg.wait_for_timeout(500)
async def add(pc, id, text, date=''):
    return await pc.ev(f"(()=>{{const nb=document.querySelector('.v80-nb[data-id=\"{id}\"]');nb.querySelector('.v30-notein').value={json.dumps(text)};const d=nb.querySelector('.v972-nd');if(d)d.value={json.dumps(date)};else if({json.dumps(date)})return 'no date box';V80.addNote('{id}',nb.querySelector('.v30-addnote'));return 1}})()")
async def setday(pc, id, old, new):
    await pc.ev(f"(()=>{{document.querySelector('.v80-nb[data-id=\"{id}\"] .v80-nhe[data-day=\"{old}\"]').click();return 1}})()"); await pc.pg.wait_for_timeout(200)
    await pc.ev(f"(()=>{{const i=document.querySelector('.v80-nb[data-id=\"{id}\"] .v80-nh .v94-ded input');i.value='{new}';i.dispatchEvent(new KeyboardEvent('keydown',{{key:'Enter',bubbles:true}}));return 1}})()"); await pc.pg.wait_for_timeout(400)
async def entryday(pc, id, text, new):
    r = await pc.ev(f"(()=>{{const row=[...document.querySelectorAll('.v80-nb[data-id=\"{id}\"] .v30-n')].find(r=>r.querySelector('.v30-x').textContent==={json.dumps(text)});if(!row)return 'no row';const b=row.querySelector('.v972-dt');if(!b)return 'no button';b.click();const i=row.querySelector('.v94-ded input');i.value='{new}';i.dispatchEvent(new KeyboardEvent('keydown',{{key:'Enter',bubbles:true}}));return 1}})()")
    await pc.pg.wait_for_timeout(400); return r
async def main():
    T.cfg(jsonb=1); X.seed(n_wo=1); T.cfg(delay=20, echo_delay=60, rows=[{'company': 'westmore', 'key': 'db:citations', 'value': SEED, 'updated_by': 'seed', 'updated_at': X.TS}])
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=X.CHROME, headless=True, args=['--no-sandbox'])
        A = await X.start(br, await X.newctx(br), url=URL, uid='uid-a'); B = await X.start(br, await X.newctx(br), url=URL, user='wade', uid='uid-b')
        for pc in (A, B): await pc.ev("mdiOpen('citations')"); await pc.pg.wait_for_timeout(1500)
        today = await A.ev("((t)=>{const d=new Date(t),p=x=>String(x).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())})(new Date().toISOString())")
        await pop(A, 'CT-T1')
        # the owner's steps: group to 10/05, add an entry dated 10/27, add one with no date, then one entry re-dated alone
        await setday(A, 'CT-T1', '2026-12-08', '10/05/2026')
        chk('add with a typed date', (await add(A, 'CT-T1', 'third note', '10/27/2026')) == 1)
        await A.pg.wait_for_timeout(1500)
        await add(A, 'CT-T1', 'fourth note', ''); await A.pg.wait_for_timeout(1500)
        chk('one entry re-dated alone', (await entryday(A, 'CT-T1', 'second note', '09/15/2026')) == 1)
        bad = await add(A, 'CT-T1', 'should not be added', '13/45/2026')
        stay = await A.ev("(()=>document.querySelector('.v80-nb[data-id=\"CT-T1\"] .v30-notein').value)()")
        chk('invalid date: nothing added, text kept', stay == 'should not be added', stay)
        await A.ev("(()=>{document.querySelector('.v80-nb[data-id=\"CT-T1\"] .v30-notein').value='';return 1})()")
        want = sorted([['2026-10-05', 'first note'], ['2026-09-15', 'second note'], ['2026-10-27', 'third note'], [today, 'fourth note']])
        await X.settle(A, 20000); await X.settle(B, 20000); await A.pg.wait_for_timeout(2500)
        chk('A: each entry keeps its own date', await A.ev(NOTES + "('CT-T1')") == want, await A.ev(NOTES + "('CT-T1')"))
        g = await A.ev(GROUPS + "('CT-T1')")
        chk('groups newest first', g == ['Update ' + '/'.join([today[5:7], today[8:10], today[:4]]), 'Update 10/27/2026', 'Update 10/05/2026', 'Update 09/15/2026'], g)
        an = await A.ev("(()=>db.citations.find(x=>x.id==='CT-T1').notes.map(n=>[n.ts,n.text]).sort())()")
        chk('server has the same dates and times', an == srv('CT-T1'), [an, srv('CT-T1')])
        chk('B (other computer) has the same dates', await B.ev(NOTES + "('CT-T1')") == want, await B.ev(NOTES + "('CT-T1')"))
        lu = await A.ev("v80Upd(db.citations.find(x=>x.id==='CT-T1'))")
        chk('Last update = newest entry day', lu == today, lu)
        # ordering by real time; Last update uses the local day
        await pop(A, 'CT-T2'); o = await A.ev(ORDER + "('CT-T2')")
        exp = await A.ev("(()=>db.citations.find(x=>x.id==='CT-T2').notes.slice().sort((a,b)=>Date.parse(b.ts)-Date.parse(a.ts)).map(n=>n.text))()")
        chk('entries in real time order (mixed stored formats)', o == exp, [o, exp])
        lu2 = await A.ev("v80Upd(db.citations.find(x=>x.id==='CT-T2'))"); lexp = await A.ev("((t)=>{const d=new Date(t),p=x=>String(x).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())})('2026-03-18T01:00:00.000Z')")
        chk('Last update is the local day', lu2 == lexp, [lu2, lexp])
        # two computers at once on CT-T3: A re-dates the entry, B adds one; slow network so neither sees the other first
        await pop(B, 'CT-T3'); await pop(A, 'CT-T3')
        T.cfg(delay=1500, echo_delay=2500)
        await asyncio.gather(entryday(A, 'CT-T3', 'base note', '10/20/2026'), add(B, 'CT-T3', 'B added', '11/02/2026'))
        await asyncio.sleep(1); T.cfg(delay=20, echo_delay=60)
        for _ in range(3): await X.settle(A, 20000); await X.settle(B, 20000); await A.pg.wait_for_timeout(2000)
        w3 = [['2026-10-20', 'base note'], ['2026-11-02', 'B added']]
        chk('both changes kept on A', await A.ev(NOTES + "('CT-T3')") == w3, await A.ev(NOTES + "('CT-T3')"))
        chk('both changes kept on B', await B.ev(NOTES + "('CT-T3')") == w3, await B.ev(NOTES + "('CT-T3')"))
        chk('both changes kept on the server', sorted([x[1] for x in srv('CT-T3')]) == ['B added', 'base note'] and len(srv('CT-T3')) == 2, srv('CT-T3'))
        # idle: background saves every 8 s, nothing changed -> no citation uploads
        await A.ev("(window.__tk=setInterval(()=>{try{db.truckLast={'585512':{t:Date.now()}};save();}catch(e){}},8000),1)")
        n0 = len(T.http('/ev?since=0')['ev']); await A.pg.wait_for_timeout(60000)
        idle = dict(collections.Counter(e['new']['key'] for e in T.http(f'/ev?since={n0}')['ev'] if e.get('new')))
        chk('idle 60 s: no citation uploads', idle.get('db:citations', 0) == 0, idle)
        # reload, and a third computer signing in
        await A.pg.close()
        A1 = await X.start(br, A.pg.context, url=URL, uid='uid-a')
        await A1.ev("mdiOpen('citations')"); await A1.pg.wait_for_timeout(1500); await X.settle(A1, 20000)
        r2 = await A1.ev(NOTES + "('CT-T1')"); chk('same computer, app opened again: same dates', r2 == want, r2)
        A2 = await X.start(br, await X.newctx(br), url=URL, uid='uid-c')
        for pc in (A2,):
            await pc.ev("mdiOpen('citations')"); await pc.pg.wait_for_timeout(1500); await X.settle(pc, 20000); await pop(pc, 'CT-T1')
            chk('another computer: same dates', await pc.ev(NOTES + "('CT-T1')") == want, await pc.ev(NOTES + "('CT-T1')"))
            g2 = await pc.ev(GROUPS + "('CT-T1')"); chk('another computer: same groups', g2 == g, g2)
        res = {'label': L, 'build': await A2.ev('APP_BUILD'), 'checks': R, 'idle60': idle, 'errs': (A.errs + B.errs + A2.errs)[:8]}
        print('PASS', sum(r['ok'] for r in R), 'of', len(R), 'errs', res['errs'])
        json.dump(res, open(f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit972_t972notes_{L}.json', 'w'), indent=1)
        await br.close()
asyncio.run(main())
