"""Stage F: one scripted 6-minute working session on the REAL test branch, to count the database queries a build causes
(read pg_stat_statements before and after, outside this script). Two computers (izzy, wade): sign in, open the Work
Orders window, 4 saves each, one 40 s network drop + reconnect on wade's computer, one page reload on izzy's, idle rest.
usage: REAL_APP=http://localhost:8791/v963.html python3 tF_traffic.py <label>"""
import asyncio, json, sys, time
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; T0 = time.time(); LOG = []; REQ = {}
import re, collections
def kind(req):
    u = req.url
    if '.supabase.co' not in u: return None
    if '/realtime/' in u: return 'live connection (websocket open)'
    if '/auth/' in u: return 'sign-in / token'
    m = re.search(r'/rest/v1/rpc/([a-z_0-9]+)', u)
    if m: return 'function: ' + m.group(1)
    m = re.search(r'/rest/v1/([a-z_0-9]+)', u)
    if m:
        if req.method == 'GET':
            sel = re.search(r'select=([^&]*)', u); s2 = sel.group(1) if sel else '*'
            return 'read %s (%s)' % (m.group(1), 'values' if 'value' in s2 or s2 == '*' else 'keys/times only')
        return '%s %s' % ({'POST': 'save (insert/upsert)', 'PATCH': 'save (update)', 'DELETE': 'delete'}.get(req.method, req.method), m.group(1))
    return 'other'
def watch(pc):
    pc.ctx.on('request', lambda r: (lambda k: k and REQ.__setitem__(k, REQ.get(k, 0) + 1))(kind(r)))
def log(m): LOG.append([round(time.time() - T0), m]); print(LOG[-1], flush=True)
async def main():
    async with async_playwright() as p:
        R.reset_locks(); R.seed([{'company': 'westmore', 'key': 'db:workorders', 'value': [{'id': i, 'unit': '585512', 'truck': '585512', 'unitType': 'Truck', 'status': 'Open', 'opened': '2026-12-08', 'notes': 'orig', 'lines': [], 'files': [], '_cid': 'c-' + i} for i in ('W1', 'W2')]}])
        br = await R.browser(p)
        A = await R.PC('A', 'izzy@pcs.test').start(br); B = await R.PC('B', 'wade@pcs.test').start(br); log('both signed in'); [watch(x) for x in (A, B)]
        for x in (A, B): await x.js("setRibbon('fleet');mdiOpen('workorders');return 1")
        for i in range(4):
            await A.js(f"const w=db.workorders.find(x=>x.id==='W1');if(w){{w.notes='traffic A {i}';save();cloudFlushNow();}}return 1")
            await B.js(f"const w=db.workorders.find(x=>x.id==='W2');if(w){{w.notes='traffic B {i}';save();cloudFlushNow();}}return 1")
            await A.pg.wait_for_timeout(30000); log(f'save round {i + 1}')
        await B.ctx.set_offline(True); await B.pg.wait_for_timeout(40000); await B.ctx.set_offline(False); log('wade reconnected')
        await A.pg.reload(wait_until='domcontentloaded'); log('izzy reloaded')
        while time.time() - T0 < 360: await A.pg.wait_for_timeout(5000)
        log('end'); await br.close()
        out = '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/up/evidence/traffic_requests_%s.json' % LABEL
        json.dump({'label': LABEL, 'app': R.APP, 'requests_after_sign_in': dict(sorted(REQ.items())), 'total': sum(REQ.values()), 'log': LOG}, open(out, 'w'), indent=1); print('TOTAL', sum(REQ.values()), json.dumps(REQ))
asyncio.run(main())
