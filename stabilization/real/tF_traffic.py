"""Stage F: one scripted 6-minute working session on the REAL test branch, to count the database queries a build causes
(read pg_stat_statements before and after, outside this script). Two computers (izzy, wade): sign in, open the Work
Orders window, 4 saves each, one 40 s network drop + reconnect on wade's computer, one page reload on izzy's, idle rest.
usage: REAL_APP=http://localhost:8791/v963.html python3 tF_traffic.py <label>"""
import asyncio, json, sys, time
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; T0 = time.time(); LOG = []
def log(m): LOG.append([round(time.time() - T0), m]); print(LOG[-1], flush=True)
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        A = await R.PC('A', 'izzy@pcs.test').start(br); B = await R.PC('B', 'wade@pcs.test').start(br); log('both signed in')
        for x in (A, B): await x.js("setRibbon('fleet');mdiOpen('workorders');return 1")
        for i in range(4):
            await A.js(f"const w=db.workorders.find(x=>x.id==='W1');if(w){{w.notes='traffic A {i}';save();cloudFlushNow();}}return 1")
            await B.js(f"const w=db.workorders.find(x=>x.id==='W2');if(w){{w.notes='traffic B {i}';save();cloudFlushNow();}}return 1")
            await A.pg.wait_for_timeout(30000); log(f'save round {i + 1}')
        await B.ctx.set_offline(True); await B.pg.wait_for_timeout(40000); await B.ctx.set_offline(False); log('wade reconnected')
        await A.pg.reload(wait_until='domcontentloaded'); log('izzy reloaded')
        while time.time() - T0 < 360: await A.pg.wait_for_timeout(5000)
        log('end'); await br.close()
asyncio.run(main())
