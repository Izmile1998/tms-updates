"""Stage E: the Modern Compact choice is saved per user. REAL isolated test branch, real sign-ins through the app's
sign-in screen; separate browser contexts = separate computers (no shared browser storage).
usage: REAL_APP=http://localhost:8791/v967.html python3 tE_user.py <label>"""
import asyncio, json, sys, time
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tE_user_{LABEL}.json'; RES = []
PW = json.load(open('C:/Users/USER/Desktop/PCS/real/env.json'))['pw']
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:300], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
LOOK = "JSON.stringify({look:(window.TMSLOOK?TMSLOOK.get():'n/a'),mc:document.documentElement.classList.contains('v967-mc'),compact:document.documentElement.classList.contains('v811-compact'),user:(()=>{try{return v91UK()}catch(e){return ''}})()})"
KEYS = {}
async def look(pc):
    r = json.loads(await pc.ev(LOOK)); k = r.get('user') or ''
    r['user'] = KEYS.setdefault(k, ('wade', 'damon', 'other')[min(len(KEYS), 2)]) if k else '?'
    return r
async def gear(pc):
    await pc.ev("(()=>{const g=document.getElementById('v60Gear');if(g)g.click();return 1})()"); await pc.pg.wait_for_timeout(700)
async def click_sel(pc, sel):
    await pc.pg.locator(sel).first.click(); await pc.pg.wait_for_timeout(600)
async def wait_saved(pc):
    await pc.pg.wait_for_timeout(4500); return await pc.settle(20000)
async def signin_same_page(pc, email):
    await pc.ev("(()=>{logout();return 1})()"); await pc.pg.wait_for_timeout(2500)
    await pc.pg.evaluate("""([co,em,pw])=>{document.getElementById('loginCompany').value=co;document.getElementById('loginUser').value=em;document.getElementById('loginPassword').value=pw;window.__ev("login({preventDefault(){}})");}""", ['westmore', email, PW])
    for _ in range(80):
        if await pc.ev("(()=>{try{return cloud.on&&!!cloud.company&&cloud.live===true}catch(e){return false}})()"): break
        await pc.pg.wait_for_timeout(500)
    await pc.pg.wait_for_timeout(3000)
async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        A = await R.PC('A-wade', 'wade@pcs.test').start(br)
        a0 = await look(A)
        rec('U1', 'Wade signs in (never chose a look)', 'Classic (default)', a0, a0['look'] == 'classic' and not a0['mc'])
        await gear(A); await click_sel(A, '.v811-seg[data-g="look"] button[data-v="mc"]')
        a1 = await look(A); saved = await wait_saved(A)
        rec('U2', 'Wade picks Theme > Look > Modern Compact with the mouse', 'Modern Compact on at once; saved to the company data', {**a1, 'saved': saved}, a1['look'] == 'mc' and a1['mc'] and a1['compact'] and saved)
        B = await R.PC('B-damon', 'damon@pcs.test').start(br)
        b0 = await look(B)
        rec('U3', 'Damon signs in on another computer', 'Classic (Wade\'s choice does not affect him)', b0, b0['look'] == 'classic' and not b0['mc'])
        C = await R.PC('C-wade2', 'wade@pcs.test').start(br)
        c0 = await look(C)
        rec('U4', 'Wade signs in on a third computer (empty browser storage)', 'Modern Compact (follows him)', c0, c0['look'] == 'mc' and c0['mc'])
        await signin_same_page(A, 'damon@pcs.test'); a2 = await look(A)
        rec('U5', 'On Wade\'s computer: sign out, Damon signs in', 'Classic', a2, a2['look'] == 'classic' and not a2['mc'] and not a2['compact'])
        await signin_same_page(A, 'wade@pcs.test'); a3 = await look(A)
        rec('U6', 'Damon signs out, Wade signs back in on the same computer', 'Modern Compact', a3, a3['look'] == 'mc' and a3['mc'])
        await gear(C); await C.pg.get_by_text('Reset to defaults').first.click(); await C.pg.wait_for_timeout(800)
        c1 = await look(C); saved = await wait_saved(C)
        D = await R.PC('D-wade3', 'wade@pcs.test').start(br); d0 = await look(D)
        rec('U7', 'Wade presses Theme > Reset to defaults; then signs in on a fourth computer', 'Classic on both', {'after_reset': c1, 'saved': saved, 'fourth_computer': d0}, c1['look'] == 'classic' and not c1['mc'] and not c1['compact'] and d0['look'] == 'classic' and not d0['mc'])
        errs = [e for pc in (A, B, C, D) for e in pc.errs]
        rec('E', 'Page errors on the four computers', 'none', errs[-5:], not errs)
        await br.close()
asyncio.run(main())
