"""Stage D: invoice selection with the mouse and the Refresh button (I4). Same steps on 1.0.965 and 1.0.966.
usage: TMS_URL=... python3 tDinv.py <label>"""
import asyncio, json, sys
from playwright.async_api import async_playwright
from apop import boot, openm
from t961 import INV
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tDinv_{LABEL}.json'; RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:300], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
W = "mdiWindows.get('leaseinv').el"
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p)
        await ev(INV); await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
        async def openI(): await ev("(()=>{LI.lessor='Ryder';LI.openI('liPERF');return 1})()"); await pg.wait_for_timeout(700)
        async def click(i, mods=None):
            await ev(f"(()=>{{const r={W}.querySelectorAll('.li-sc tbody tr[data-k]')[{i}];r.scrollIntoView({{block:'center'}});return 1}})()"); await pg.wait_for_timeout(150)
            bb = json.loads(await ev(f"JSON.stringify((()=>{{const r={W}.querySelectorAll('.li-sc tbody tr[data-k]')[{i}].getBoundingClientRect();return [r.x+60,r.y+r.height/2]}})())"))
            if mods:
                for m in mods: await pg.keyboard.down(m)
            await pg.mouse.click(bb[0], bb[1])
            if mods:
                for m in mods: await pg.keyboard.up(m)
            await pg.wait_for_timeout(250)
        key = lambda i: ev(f"{W}.querySelectorAll('.li-sc tbody tr[data-k]')[{i}].dataset.k")
        hl = f"[...{W}.querySelectorAll('.li-sc tbody tr[data-k]')].filter(r=>r.classList.contains('li-sel')||r.classList.contains('v114-ms')).map(r=>r.dataset.k)"
        state = lambda: ev(f"JSON.stringify({{sel:LI.sel.inv.slice(0,5),n:LI.sel.inv.length,hl:{hl}.slice(0,5),nhl:{hl}.length}})")
        await openI()
        await click(10); k10 = await key(10); a = json.loads(await state())
        await click(10); b2 = json.loads(await state())
        rec('J1', 'Click a row, then click the same row again', 'selected, then unselected (unchanged behaviour)', {'after_first_click': a, 'after_second_click': b2}, a['sel'] == [k10] and b2['n'] == 0)
        await click(0); await pg.keyboard.press('Control+A'); await pg.wait_for_timeout(300); all_ = json.loads(await state())
        await click(500); k500 = await key(500); c = json.loads(await state())
        rec('J2', 'Ctrl+A (all 1,000 lines), then a plain click on line 501', 'only line 501 selected and highlighted', {'after_ctrl_a': all_['n'], 'after_click': c}, all_['n'] == 1000 and c['sel'] == [k500] and c['hl'] == [k500])
        await click(900); k900 = await key(900); st0 = await ev(f"{W}.querySelector('.li-sc').scrollTop")
        await ev("(()=>{LI.refresh();return 1})()"); await pg.wait_for_timeout(900)
        e = json.loads(await state()); st1 = await ev(f"{W}.querySelector('.li-sc').scrollTop")
        rec('J4', 'Line 901 selected while scrolled down, then the Refresh button', 'line 901 still selected and highlighted; same position', {**e, 'scroll_before': st0, 'scroll_after': st1}, e['sel'] == [k900] and e['hl'] == [k900] and abs(st0 - st1) <= 2)
        RM = "(()=>{const inv=db.leaseInv.find(x=>x.id==='liPERF');inv.lines.splice(951,1);inv.total=inv.lines.reduce((a,l)=>a+l.total,0);LI.refresh();return 1})()"
        await click(950); k950 = await key(950); await ev(RM); await pg.wait_for_timeout(900)
        f = json.loads(await state()); n = await ev(f"{W}.querySelectorAll('.li-sc tbody tr[data-k]').length")
        rec('J5', 'Line 951 selected; another line (952) is removed from the invoice; Refresh', 'line 951 still selected; 999 lines', {**f, 'rows': n, 'selected_before': k950}, f['sel'] == [k950] and n == 999)
        await click(951); k951 = await key(951); await ev(RM); await pg.wait_for_timeout(900)
        g = json.loads(await state()); n = await ev(f"{W}.querySelectorAll('.li-sc tbody tr[data-k]').length")
        rec('J6', 'Line 952 selected; that line is removed from the invoice; Refresh', 'nothing selected (the line now in that place is a different line); 998 lines', {**g, 'rows': n, 'selected_before': k951}, g['n'] == 0 and g['nhl'] == 0 and n == 998)
        errs2 = [x for x in errs if 'ERR_FAILED' not in x and '404' not in x]
        rec('E', 'Page errors (excluding blocked external requests and the missing test PDF)', 'none, apart from the unload message on 1.0.965', errs2[-5:], not [x for x in errs2 if 'unload is not allowed' not in x])
        await b.close()
asyncio.run(main())
