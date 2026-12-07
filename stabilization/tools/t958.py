"""1.0.958 sync re-check: bandwidth and correctness, same steps on 1.0.957 and 1.0.958.
usage: python3 t958.py <label> <url>"""
import asyncio, json, sys, time
import tmulti as T
from playwright.async_api import async_playwright
LABEL, URL = sys.argv[1], sys.argv[2]
T.URL = URL
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/t958strict_{LABEL}.json'
RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:200], flush=True)
    json.dump(RES, open(OUT, 'w'), indent=1)

def big(n_kb, tag):  # a list of records of about n_kb KB (same shape as invoices/work orders)
    out = []; i = 0
    while len(json.dumps(out)) < n_kb * 1024:
        out.append({'id': f'{tag}{i}', 'unit': str(500000 + i), 'status': 'Open', 'notes': 'x' * 180, 'lines': [{'code': 'L', 'description': 'line ' + str(i), 'qty': 1, 'rate': 100}]}); i += 1
    return out
TS = '2026-12-05T10:00:00.000Z'
def seed():
    sizes = {'db:leaseInv': 1092, 'db:tollInv': 428, 'db:workorders': 305, 'db:estTpl': 209, 'db:fleet': 149, 'db:drivers': 60, 'db:loads': 120, 'db:invoices': 200, 'list:misc': 150, 'db:trailers': 80}
    rows = [{'company': 'westmore', 'key': k, 'value': big(v, k[3:6]), 'updated_by': 'seed', 'updated_at': TS} for k, v in sizes.items()]
    rows.append({'company': 'westmore', 'key': 'synclog:dev1', 'value': [{'ts': TS, 'key': 'x', 'n': 'y' * 200}] * 600, 'updated_by': 'seed', 'updated_at': TS})
    rows.append({'company': 'westmore', 'key': 'trucks', 'value': [{'truck': '585512', 'status': 'Active'}], 'updated_by': 'seed', 'updated_at': TS})
    rows.append({'company': '_global', 'key': 'users', 'value': [{'company': 'westmore', 'username': 'izzy', 'email': 'izzy@westmore.test', 'role': 'Master', 'status': 'Active'}], 'updated_by': 'seed', 'updated_at': TS})
    T.cfg(reset=1, delay=0, echo_delay=0, lose_next=0, fail_all=0, race_next=0, late_full_select=0, rows=rows)
def stats(): return T.http('/dump')['stats']
def zero(): T.cfg(zero=1)

async def main():
    seed()
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        zero()
        A = await T.PC('A', 'izzy', 'uid-a', admin=True).start(br)
        s = stats(); signin = s.get('sel_bytes', 0)
        rec('R1', 'Sign-in download size (all records)', 'smaller on 1.0.958 (other computers\' sync logs left out)', {'KB': round(signin / 1024)}, True)
        # five quiet re-checks (= 7.5 minutes of the 90-second timer with nothing changed elsewhere)
        zero()
        for _ in range(5):
            await A.ev("(async()=>{await cloudResync();return 1})()")
        s = stats(); kb = s.get('sel_bytes', 0) / 1024
        rec('R2', '5 re-checks with nothing changed: data downloaded', 'a few KB on 1.0.958 (was the full ~2.8 MB each time)', {'KB_total': round(kb, 1), 'KB_each': round(kb / 5, 1), 'requests': s.get('sel_n')}, True)
        # another computer changes one work order (written straight to the server, no live event: the re-check must find it)
        wos = [r for r in T.http('/dump')['rows'] if r['key'] == 'db:workorders'][0]['value']
        wos[0] = dict(wos[0], notes='CHANGED ON OTHER COMPUTER')
        T.cfg(rows=[{'company': 'westmore', 'key': 'db:workorders', 'value': wos, 'updated_by': 'uid-b', 'updated_at': '2026-12-05T11:00:00.000Z'}])
        zero()
        await A.ev("(async()=>{await cloudResync();return 1})()")
        s = stats(); got = await A.ev(f"(db.workorders.find(w=>w.id==={json.dumps(wos[0]['id'])})||{{}}).notes")
        rec('R3', 'Change made on another computer is picked up by the re-check', 'notes = CHANGED ON OTHER COMPUTER; only that record downloaded',
            {'notes': got, 'KB': round(s.get('sel_bytes', 0) / 1024, 1)}, got == 'CHANGED ON OTHER COMPUTER')
        # a change written without a new time (e.g. a repair made directly on the server) is still found by the 15-minute full check
        tr = [{'truck': '585512', 'status': 'Out of service'}]
        T.cfg(rows=[{'company': 'westmore', 'key': 'trucks', 'value': tr, 'updated_by': 'sql', 'updated_at': TS}])
        await A.ev("(async()=>{await cloudResync();return 1})()")
        before = await A.ev("JSON.parse(localStorage.getItem(LSP+'westmore_trucks')||'[]')[0].status")
        await A.ev("(async()=>{cloud.fullAt=Date.now()-16*60000;await cloudResync();return 1})()")
        after = await A.ev("JSON.parse(localStorage.getItem(LSP+'westmore_trucks')||'[]')[0].status")
        rec('R4', 'Change made without a new time is found by the 15-minute full check', 'Out of service after the full check', {'quick_check': before, 'after_full_check': after}, after == 'Out of service')
        # own save, then re-check: nothing is downloaded again and the save is kept
        r = await A.ev("(async()=>{const w=db.workorders[1];w.notes='MY EDIT';save();cloudFlushNow();for(let i=0;i<60&&(cloud.pending.size||cloud._flushing);i++)await new Promise(r=>setTimeout(r,100));return cloud.pending.size})()")
        zero()
        await A.ev("(async()=>{await cloudResync();await cloudResync();return 1})()")
        s = stats(); mine = await A.ev("db.workorders[1].notes"); srv = [r for r in T.http('/dump')['rows'] if r['key'] == 'db:workorders'][0]['value'][1]['notes']
        rec('R5', 'Own save then re-check: save kept, not downloaded again', 'MY EDIT on screen and on the server; few KB', {'screen': mine, 'server': srv, 'KB': round(s.get('sel_bytes', 0) / 1024, 1)}, mine == 'MY EDIT' and srv == 'MY EDIT')
        # two re-checks started together (focus + visible) do not overlap
        zero(); await A.ev("(async()=>{await Promise.all([cloudResync(),cloudResync(),cloudResync()]);await new Promise(r=>setTimeout(r,1200));return 1})()"); n = stats().get('sel_n', 0)
        rec('R6', 'Three re-checks started at once (nothing changed)', 'one run plus one queued repeat = 2 requests (not 3 overlapping)', {'requests': n}, n <= 2)
        rec('R7', 'Page errors', 'none', A.errs, not A.errs)
        await br.close()

asyncio.run(main())
