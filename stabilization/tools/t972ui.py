"""1.0.972: date box for a new entry in Work orders and Invoice disputes; dispute per-entry date; screenshots (private).
usage: python3 t972ui.py <label> <url>"""
import asyncio, json, sys
import tmulti as T, t964 as X
from playwright.async_api import async_playwright
L, URL = sys.argv[1], sys.argv[2]; R = []; SH = '/tmp/claude-0/s/154506341217/scratchpad/releaseC_private/r972/'
def chk(n, ok, got=None): R.append({'check': n, 'ok': bool(ok), 'got': got}); print(('PASS ' if ok else 'FAIL ') + n, '' if ok else json.dumps(got)[:300])
def srvkey(k):
    for r in T.http('/dump')['rows']:
        if r['key'] == k: return r['value']
async def main():
    X.seed(n_wo=2); T.cfg(delay=20, echo_delay=60, rows=[{'company': 'westmore', 'key': 'db:leaseDisp', 'value': [{'id': 'D1', 'no': '101', 'member': 'TEST', 'status': 'Open', 'notes': [{'ts': '2026-11-02T15:00:00.000Z', 'text': 'older entry', 'user': 'Izzy'}]}], 'updated_by': 'seed', 'updated_at': X.TS}])
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=X.CHROME, headless=True, args=['--no-sandbox'])
        A = await X.start(br, await X.newctx(br), url=URL)
        # work order
        await A.ev("(()=>{setRibbon('fleet');mdiOpen('workorders');v9OpenWO('W1');return 1})()"); await A.pg.wait_for_timeout(2500)
        has = await A.ev("!!document.querySelector('#departmentForm .v29-notes .v972-nd')"); chk('work order: date box next to Add', has)
        await A.ev("(()=>{const f=document.querySelector('#departmentForm .v29-notes');f.querySelector('.v30-notein').value='wo dated entry';f.querySelector('.v972-nd').value='10/27/2026';f.querySelector('.v30-addnote').click();return 1})()"); await A.pg.wait_for_timeout(500)
        v = await A.ev("document.querySelector('#departmentForm textarea[name=notes]').value")
        chk('work order: entry stamped with the typed date', v.startswith('10/27/2026 ') and 'wo dated entry' in v, v)
        await A.pg.screenshot(path=SH + 't972_wo_datebox.png')
        await A.ev("(()=>{const f=document.querySelector('#departmentForm');const b=f.querySelector('button.v29-save');if(b&&!b.disabled)b.click();else window.TMS.saveWO({preventDefault(){}},true);return 1})()")
        await X.settle(A, 20000); await A.pg.wait_for_timeout(1500)
        sv = next((w.get('notes') for w in (srvkey('db:workorders') or []) if w['id'] == 'W1'), None)
        chk('work order: saved with the typed date', isinstance(sv, str) and sv.startswith('10/27/2026 '), sv)
        # invoice dispute
        await A.ev("(()=>{mdiOpen('leaseinv');return 1})()"); await A.pg.wait_for_timeout(2500)
        await A.ev("(()=>{LI.note('D1',document.body);return 1})()"); await A.pg.wait_for_timeout(600)
        has2 = await A.ev("!!document.querySelector('.li-notep .v972-nd')"); chk('dispute: date box next to Add', has2)
        print('DBG', await A.ev("(()=>{const n=document.querySelector('.li-notep');return n?n.innerHTML.slice(0,900):'none'})()"))
        await A.ev("(()=>{const n=[...document.querySelectorAll('.li-notep')].pop();window.__nps=document.querySelectorAll('.li-notep').length;n.querySelector('.v30-notein').value='dispute dated';n.querySelector('.v972-nd').value='10/05/2026';n.querySelector('.v30-addnote').click();return 1})()"); await A.pg.wait_for_timeout(600)
        print('DBG2', await A.ev("(()=>[...document.querySelectorAll('.li-notep .v30-n')].map(r=>r.querySelector('.v30-x').textContent+'|'+!!r.querySelector('.v972-dt')).join(';'))()"))
        r = await A.ev("(()=>{const row=[...document.querySelectorAll('.li-notep .v30-n')].find(r=>r.querySelector('.v30-x').textContent==='older entry');const b=row&&row.querySelector('.v972-dt');if(!b)return 'no button';b.click();const i=row.querySelector('.v94-ded input');if(!i)return 'no editor; connected='+row.isConnected+' ded='+document.querySelectorAll('.v94-ded').length+' ctx='+!!v972Ctx(row.closest('.v80-nb'))+' n='+!!(v972Ctx(row.closest('.v80-nb'))||{rec:{notes:[]}}).rec.notes.find(x=>x.ts===row.dataset.ts);i.value='09/01/2026';i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));return 1})()")
        chk('dispute: one entry re-dated alone', r == 1, r); await A.pg.wait_for_timeout(600)
        await A.pg.screenshot(path=SH + 't972_dispute_notes.png')
        g = await A.ev("[...document.querySelectorAll('.li-notep .v80-nh span')].map(s=>s.textContent)")
        chk('dispute: groups newest first', g == ['Update 10/05/2026', 'Update 09/01/2026'], g)
        await X.settle(A, 20000); await A.pg.wait_for_timeout(1000)
        d = (srvkey('db:leaseDisp') or [{}])[0]
        chk('dispute: server has both dates, Last update = newest', sorted(n['text'] for n in d.get('notes', [])) == ['dispute dated', 'older entry'] and d.get('upd') == '2026-10-05', {'upd': d.get('upd'), 'notes': d.get('notes')})
        print('PASS', sum(x['ok'] for x in R), 'of', len(R), 'errs', A.errs[:5])
        json.dump({'label': L, 'checks': R, 'errs': A.errs[:5]}, open(f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit972_ui_{L}.json', 'w'), indent=1)
        await br.close()
asyncio.run(main())
