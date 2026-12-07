"""Release C / G1 (anon table privileges): the login page and sign-in still work when the anon role has NO table
privileges. Real app (1.0.964 real copy pointed at the isolated test branch), real Chromium, a fresh computer for each
case (no cached names), real keystrokes in the login form and a real click on Sign In. Every request to the database
is recorded with its status. Run before C1 (baseline) and after C1; the results must be the same.
usage: python tlogin_anon.py <label>        (the real copy is served at http://localhost:8791/index.html)"""
import asyncio, json, os, sys, time
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/real')
import realh as R
from playwright.async_api import async_playwright
LABEL = sys.argv[1]
APP = 'http://localhost:8791/index.html'
OUT = f'C:/Users/USER/Desktop/PCS/releaseC/evidence/tlogin_anon_{LABEL}.json'
SHOTS = 'C:/Users/USER/Desktop/PCS/releaseC/evidence/shots/'
os.makedirs(SHOTS, exist_ok=True)
PW = json.load(open('C:/Users/USER/Desktop/PCS/real/env.json'))['pw']
RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL', 'database': 'real isolated Supabase branch'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:700], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)

async def case(br, cid, name, company, user, pw, expect_ok):
    ctx = await br.new_context(viewport={'width': 1400, 'height': 900})
    pg = await ctx.new_page(); errs, alerts, net = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.on('dialog', lambda d: (alerts.append(d.message[:200]), asyncio.ensure_future(d.dismiss())))
    def onresp(r):
        u = r.url
        if '.supabase.co' in u:
            path = u.split('.supabase.co', 1)[1].split('?')[0]
            net.append({'path': path, 'method': r.request.method, 'status': r.status, 'signed_in': 'authorization' in {k.lower() for k in r.request.headers} and 'Bearer ey' in r.request.headers.get('authorization', '') and len(r.request.headers.get('authorization', '')) > 300})
    pg.on('response', onresp)
    t0 = time.time()
    await pg.goto(APP, wait_until='domcontentloaded')
    await pg.wait_for_selector('#loginForm', state='visible', timeout=30000)
    page = {'form_visible': await pg.is_visible('#loginForm'), 'version_text': (await pg.text_content('#loginVersion') or '').strip()[:60],
            'companies': await pg.evaluate("()=>[...document.querySelectorAll('#loginCompany option')].map(o=>o.value)")}
    await pg.wait_for_timeout(1500)
    page['requests_before_sign_in'] = list(net)
    await pg.select_option('#loginCompany', company)
    await pg.click('#loginUser'); await pg.keyboard.type(user, delay=30)
    await pg.click('#loginPassword'); await pg.keyboard.type(pw, delay=30)
    await pg.click('#loginForm button[type=submit]')
    signed = False; notice = ''
    NOTICE = "()=>{const b=document.getElementById('v13Notice');return b&&!b.hidden?(document.getElementById('v13NoticeMessage')||{}).textContent||'':''}"
    for _ in range(80):
        try: signed = await pg.evaluate("()=>window.__ev('(()=>{try{return !!(cloud.on&&cloud.company&&signedIn)}catch(e){return false}})()')")
        except Exception: signed = False
        notice = await pg.evaluate(NOTICE)
        if signed or alerts or notice: break
        await pg.wait_for_timeout(500)
    msg = notice or (alerts[0] if alerts else '')
    data = None
    if signed:
        for _ in range(40):
            data = await pg.evaluate("()=>window.__ev('(()=>({company:cloud.company,user:String(activeUser||\"\"),workorders:(db.workorders||[]).length,live:cloud.live===true,pending:cloud.pending.size}))()')")
            if data['live']: break
            await pg.wait_for_timeout(500)
    await pg.screenshot(path=SHOTS + f'{cid}_{LABEL}.png')
    probe = lambda n: n['method'] == 'HEAD' and n['path'] == '/'   # the app's reachability check: the API root answers 404
    wrong_pw = lambda n: n['method'] == 'POST' and n['path'] == '/auth/v1/token' and n['status'] == 400
    bad = [n for n in net if n['status'] >= 400 and not probe(n) and not (not expect_ok and wrong_pw(n))]
    anon_calls = sorted({n['method'] + ' ' + n['path'] + ' -> ' + str(n['status']) for n in net if not n['signed_in'] and not probe(n)})
    act = {'page': page, 'signed_in': signed, 'after_sign_in': data, 'message': msg, 'browser_alerts': alerts, 'page_errors': errs[:3],
           'requests_without_sign_in': anon_calls, 'reachability_checks': sum(1 for n in net if probe(n)),
           'db_requests': len(net), 'db_requests_failed': bad, 'secs': round(time.time() - t0, 1)}
    if expect_ok:
        ok = bool(page['form_visible'] and signed and data and data['live'] and data['workorders'] > 0 and not msg and not errs and not bad)
    else:
        ok = bool(page['form_visible'] and not signed and 'Sign in failed' in msg and not errs and not bad)
    rec(cid, name, 'signed in, data loaded, live updates on, no failed database request, no pop-up' if expect_ok else 'refused with the usual "Sign in failed" message, no page error',
        act, ok)
    await ctx.close()

async def main():
    async with async_playwright() as p:
        br = await R.browser(p)
        await case(br, 'A1', 'Fresh computer: sign in with the user NAME (server look-up before sign-in, login_email)', 'westmore', 'Wade Test', PW, True)
        await case(br, 'A2', 'Fresh computer: sign in with the email', 'westmore', 'damon@pcs.test', PW, True)
        await case(br, 'A3', 'Fresh computer: master signs in with the email', 'westmore', 'izzy@pcs.test', PW, True)
        await case(br, 'A4', 'Fresh computer: wrong password', 'westmore', 'wade@pcs.test', PW + 'x', False)
        await br.close()
    print('SUMMARY', sum(r['result'] == 'PASS' for r in RES), '/', len(RES))
asyncio.run(main())
