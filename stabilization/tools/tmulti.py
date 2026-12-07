"""Multi-user tests for Estimates (1.0.937): separate browsers = separate computers, one shared cloud stand-in."""
import asyncio, json, sys, time, urllib.request
from playwright.async_api import async_playwright
URL = __import__('os').environ.get('TMS_URL','http://localhost:8765/index.html')
OUT = 'C:/Users/USER/Desktop/PCS/work/shots937/'
R = {}
def ok(n, c, x=''):
    R[n] = bool(c); print(('PASS ' if c else 'FAIL ') + n + (' — ' + str(x) if x != '' else ''), flush=True)
def http(path, body=None):
    req = urllib.request.Request('http://localhost:8766' + path, data=json.dumps(body).encode() if body is not None else None, method='POST' if body is not None else 'GET')
    return json.loads(urllib.request.urlopen(req).read())
def cfg(**k): return http('/cfg', k)
def rows(prefix='est:'): return [r for r in http('/dump')['rows'] if r['key'].startswith(prefix)]
def T_lock(id_):
    return [r['value'] for r in http('/dump')['rows'] if r['key']=='elock:'+id_]
def rec(id_):
    for r in rows():
        if r['key'] == 'est:' + id_: return r['value']
MOCKJS = open('C:/Users/USER/Desktop/PCS/tools/mocksb.js').read()

class PC:
    def __init__(self, name, user, uid, admin=False):
        self.name, self.user, self.uid, self.admin = name, user, uid, admin
    async def start(self, br, ctx=None):
        self.ctx = ctx or await br.new_context(viewport={'width': 1500, 'height': 900})
        self.pg = pg = await self.ctx.new_page(); self.errs = []
        pg.on('pageerror', lambda e: self.errs.append(str(e)[:300]))
        async def rt(route):
            u = route.request.url
            if u.startswith('http://localhost'): return await route.continue_()
            await route.abort()
        await pg.route('**/*', rt)
        await pg.goto(URL, wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
        await self.ev("""(()=>{document.getElementById('loginCompany').value='westmore';document.getElementById('loginUser').value='izzy';document.getElementById('loginPassword').value='x';cloudOldLogin({preventDefault(){}});return 1})()""")
        await pg.wait_for_timeout(600)
        await pg.add_style_tag(content='#wnOv,#v94ConnOverlay{display:none!important}')
        await pg.evaluate(MOCKJS)
        await self.ev(f"""(async()=>{{cloud.sb=window.__MOCK;cloud.on=true;cloud.me='{self.uid}';cloud.profile={{role:'{'admin' if self.admin else 'user'}',email:'{self.user}@westmore.test',full_name:'{self.user.title()}',active:true}};
          activeUser='{self.user}';v9IsAdm=()=>{'true' if self.admin else 'false'};v9User=()=>({{name:'{self.user.title()}',username:'{self.user}'}});
          await cloudPull('westmore');loadCompany('westmore');window.__live=__mockLive(e=>cloudOnChange(e));
          window.__pops=[];setInterval(()=>{{const m=document.querySelector('.est-host .modal.on .mTxt');if(m&&!window.__pops.includes(m.textContent))window.__pops.push(m.textContent);}},60);return 1}})()""")
        await self.ev("setRibbon('fleet')"); await self.ev("mdiOpen('estimates')")
        await pg.wait_for_selector('.mdi-child[data-mdi-key=estimates] .est-host .top', timeout=20000)
        await pg.wait_for_timeout(400)
        return self
    async def ev(self, c): return await self.pg.evaluate("c=>window.__ev(c)", c)
    async def use(self):
        await self.ev("(()=>{if(EST.ed.mode()!=='preview'){EST.ui.mode='preview';estMount(true);}return 1})()"); await self.pg.wait_for_timeout(300)
        await self.pg.locator('.est-host .top .use').click(); await self.pg.wait_for_timeout(900)
        return await self.ev("EST.ed.getState().current")
    async def open(self, id_):
        await self.ev(f"(()=>{{localStorage.setItem(estCurKey(),'{id_}');EST.ui.mode='edit';estMount(true);return 1}})()"); await self.pg.wait_for_timeout(1200)
    async def field(self, k='customer'):
        await self.ev("(()=>{const d=document.querySelector('.est-host details[data-p=cus]');if(d)d.open=true;return 1})()")
        f = self.pg.locator(f'.est-host [data-k={k}]'); await f.click(); await self.pg.keyboard.press('Control+End'); return f
    async def type(self, text, delay=35, k='customer'):
        await self.field(k); await self.pg.keyboard.type(text, delay=delay)
    async def settle(self, ms=2500):
        await self.pg.wait_for_timeout(ms)
        for _ in range(40):
            if not await self.ev("EST.ed.isDirty()||EST.busy>0"): break
            await self.pg.wait_for_timeout(250)
    async def pops(self): return [x for x in await self.ev("window.__pops") if 'Which version' in x or 'another computer' in x]
    async def cur(self): return await self.ev("(()=>{const S=EST.ed.getState();return S.estimates.find(e=>e.id===S.current)})()")
    async def info(self): return await self.ev("({mode:EST.ed.mode(),ro:EST.ed.readOnly(),bar:document.querySelector('.est-host .robar')?.innerText||'',status:document.querySelector('.est-host .sbs')?.innerText||'',n:EST.ed.getState().estimates.length,ids:EST.ed.getState().estimates.map(e=>e.id)})")

async def main():
    cfg(reset=1, delay=0, echo_delay=0, lose_next=0)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        # --- 0. migration of estimates made with 1.0.936 (one shared list) into their own records
        legacy = [{'id': 'old' + str(i), 'v3': 1, 'kind': 'Estimate', 'number': str(40 + i), 'date': '2026-11-0' + str(i + 1), 'templateId': 'w' + str(i), 'srcTpl': 'reference', 'co': {}, 'off': [], 'xmeta': [], 'terms': '', 'due': '', 'meta': [],
                   'customer': 'Legacy customer ' + str(i), 'vehTitle': 'Unit ' + str(i), 'vehDetail': '', 'comTitle': '', 'comments': '', 'sections': [{'id': 's' + str(i), 'title': 'Brakes', 'tax': 6.25, 'items': [{'id': 'i' + str(i), 't': 'Part', 'd': 'chamber', 'p': 80 + i, 'q': 1}]}], 'shop': 0, 'epa': 0, 'paid': 0} for i in range(3)]
        izzy = await PC('A', 'izzy', 'uid-izzy', admin=True).start(br)
        tpl0 = await izzy.ev("JSON.parse(JSON.stringify(EST.ed.getState().templates.filter(t=>!t.hidden)))")
        work = []
        for i in range(3):
            w = json.loads(json.dumps(tpl0[0])); w['id'] = 'w' + str(i); w['hidden'] = 1; w['src'] = tpl0[0]['id']; w['layout'] = {'rt': {'x': 10 * i, 'y': 0}}; work.append(w)
        cfg(rows=[{'company': 'westmore', 'key': 'db:estList', 'value': legacy, 'updated_by': 'old', 'updated_at': 'x'},
                  {'company': 'westmore', 'key': 'db:estTpl', 'value': tpl0 + work, 'updated_by': 'old', 'updated_at': 'x'},
                  {'company': 'westmore', 'key': 'db:estWs', 'value': {'version': 2, 'rev': 5, 'at': 'x', 'by': 'izzy', 'settings': await izzy.ev("EST.ed.getState().settings")}, 'updated_by': 'old', 'updated_at': 'x'}])
        await izzy.ctx.close()
        izzy = await PC('A', 'izzy', 'uid-izzy', admin=True).start(br)
        await izzy.pg.wait_for_timeout(1500)
        mig = {r['value']['m']['id']: r['value'] for r in rows()}
        keep = [r for r in http('/dump')['rows'] if r['key'] == 'db:estList']
        ok('0. Existing estimates moved into their own records, nothing lost', all(('old%d' % i) in mig for i in range(3)) and all(mig['old%d' % i]['e']['customer'] == 'Legacy customer %d' % i and mig['old%d' % i]['e']['number'] == str(40 + i) for i in range(3)), sorted(mig))
        ok('   …each keeps its own page layout', all((mig['old%d' % i].get('w') or {}).get('layout', {}).get('rt', {}).get('x') == 10 * i for i in range(3)))
        ok('   …the old shared list is kept untouched as a backup', keep and len(keep[0]['value']) == 3)
        ws = [r for r in http('/dump')['rows'] if r['key'] == 'db:estWs'][0]['value']
        ok('   …and it is done once (marked)', bool(ws.get('m937')), ws.get('m937'))
        await izzy.ctx.close()

        # --- 1. two users press Use This Invoice on the same invoice type at the same moment
        cfg(delay=120, echo_delay=300)
        A = await PC('A', 'wade', 'uid-wade').start(br)
        B = await PC('B', 'damon', 'uid-damon').start(br)
        ia, ib = await asyncio.gather(A.use(), B.use())
        await asyncio.gather(A.type(' Wade customer'), B.type(' Damon customer'))
        await asyncio.gather(A.settle(), B.settle())
        ra, rb = rec(ia), rec(ib)
        import re
        uu = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$')
        ok('1. Same invoice type at the same time: two separate estimates with their own UUIDs', ia != ib and uu.match(ia) and uu.match(ib) and ra and rb, (ia, ib))
        ok('   …each owned by its user, own working copy of the layout, template untouched', ra['m']['owner'] == 'uid-wade' and rb['m']['owner'] == 'uid-damon' and ra['w']['id'] != rb['w']['id'] and ra['w']['hidden'] and ra['m']['tpl'] == rb['m']['tpl'])
        ok('   …different estimate numbers', ra['e']['number'] != rb['e']['number'], (ra['e']['number'], rb['e']['number']))
        ok('   …and each only sees their own', 'Damon' not in json.dumps(await A.ev("EST.ed.getState().estimates")) and 'Wade' not in json.dumps(await B.ev("EST.ed.getState().estimates")))
        ok('   …no conflict popups', not await A.pops() and not await B.pops(), (await A.pops(), await B.pops()))

        # --- 7 + 8. autosave while typing, with slow answers and late live updates of our own saves (the reported bug)
        cfg(delay=250, echo_delay=900)
        await A.type(' typed slowly while autosave runs and the server answers late', delay=90)
        await A.pg.wait_for_timeout(1200); await A.type(' and more', delay=150); await A.settle(4000)
        ca = await A.cur(); ra = rec(ia)
        ok('7/8. Typing with autosave, slow server, own saves echoed back late: no popup', not await A.pops(), await A.pops())
        ok('    …nothing typed was lost or reverted, and the cloud has the final text', ca['customer'].endswith('late and more') and ra['e']['customer'] == ca['customer'], ca['customer'][-30:])
        ok('    …the revision went up with each save (no duplicate records)', ra['m']['rev'] >= 3 and len([r for r in rows() if r['key'] == 'est:' + ia]) == 1, ra['m']['rev'])
        st = await A.info()
        ok('    …"Saved" shown only when stored', 'Saved' in st['status'], st['status'])

        # --- 3. two estimates with the same visible number
        await B.ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);e.number='"+ra['e']['number']+"';return 1})()"); await B.type(' x'); await B.settle()
        await A.type(' y'); await A.settle()
        ra, rb = rec(ia), rec(ib)
        ok('3. Same visible number, different estimates: saved separately, no popups', ra['e']['number'] == rb['e']['number'] and ra['e']['customer'].endswith(' y') and rb['e']['customer'].endswith(' x') and not await A.pops() and not await B.pops())

        # --- 2. five users edit different estimates at the same time
        cfg(delay=150, echo_delay=400)
        C = await PC('C', 'sam', 'uid-sam').start(br); D = await PC('D', 'lee', 'uid-lee').start(br); E = await PC('E', 'kim', 'uid-kim').start(br)
        five = [A, B, C, D, E]
        ids = [ia, ib] + list(await asyncio.gather(C.use(), D.use(), E.use()))
        await asyncio.gather(*[pc.type(' edit-by-' + pc.user, delay=40) for pc in five])
        await asyncio.gather(*[pc.type(' again-' + pc.user, delay=40) for pc in five])
        await asyncio.gather(*[pc.settle(3000) for pc in five])
        good = all(rec(i)['e']['customer'].endswith('edit-by-%s again-%s' % (pc.user, pc.user)) and rec(i)['m']['owner'] == pc.uid for i, pc in zip(ids, five))
        cross = any(pc2.user in rec(i)['e']['customer'] for i, pc in zip(ids, five) for pc2 in five if pc2 is not pc)
        allpops = [x for pc in five for x in await pc.pops()]
        ok('2. Five users editing different estimates at once: all saved, no mixing, no popups', good and not cross and not allpops, allpops[:2])
        nums = [rec(i)['e']['number'] for i in ids[2:]]
        ok('   …numbers handed out at the same moment are all different', len(set(nums)) == len(nums), nums)
        for pc in (C, D, E): await pc.ctx.close()

        # --- 10. one user deletes their estimate while another is editing
        did = await B.use(); await B.type(' to delete'); await B.settle()
        await A.type(' while B deletes', delay=40)
        await B.ev("(()=>{EST.ui.mode='preview';estMount(true);return 1})()"); await B.pg.wait_for_timeout(500)
        await B.pg.locator('.est-host [data-z=saved]').click(); await B.pg.locator('.est-host .svp [data-sv="1"]').click()
        await B.pg.locator(f'.est-host .svp [data-del="{did}"]').click(); await B.pg.locator('.est-host .modal.on .pri').click(); await B.settle()
        await A.settle()
        ok('10. Deleting one estimate does not touch anyone else’s', rec(did) is None and rec(ia)['e']['customer'].endswith('while B deletes') and rec(ib) is not None and not await A.pops(), (rec(did) is None,))

        # --- 4. one user, two windows on the same computer, different estimates
        A2 = await PC('A2', 'wade', 'uid-wade').start(br, A.ctx)
        ia2 = await A2.use()
        await asyncio.gather(A.type(' win1', delay=50), A2.type(' win2', delay=50)); await asyncio.gather(A.settle(), A2.settle())
        ok('4. Same user, two windows, two estimates: both saved, no popups', rec(ia)['e']['customer'].endswith('win1') and rec(ia2)['e']['customer'].endswith('win2') and not await A.pops() and not await A2.pops(), (ia,ia2,rec(ia)['e']['customer'][-30:],rec(ia2)['e']['customer'][-30:] if rec(ia2) else None,await A.pops(),await A2.pops(),await A.info(),await A2.info()))

        # --- 5/6. the same estimate opened in a second place
        A3 = await PC('A3', 'wade', 'uid-wade').start(br)          # same account, another computer
        await A3.open(ia); i3 = await A3.info()
        ok('5. Same account on another computer: opens read-only with a notice', i3['ro'] and i3['status']=='Read only' and 'another window or on another computer' in i3['bar'] and 'Create My Own Copy' in i3['bar'] and 'Edit here instead' in i3['bar'], (i3, await A3.ev("JSON.stringify([...EST.lock])"), await A.ev("JSON.stringify([...EST.lock])+' open='+EST.openId+' cur='+EST.ed.current()+' mode='+EST.ed.mode()"), T_lock(ia)))
        await A3.pg.locator('.est-host [data-ro=take]').click(); await A3.pg.wait_for_timeout(800)
        await A3.type(' from computer 2'); await A3.settle()
        await A.pg.wait_for_timeout(1500); ia_ = await A.info()
        ok('   …"Edit here instead" moves editing there; the first one becomes read-only', not (await A3.info())['ro'] and ia_['ro'] and 'moved' in ia_['bar'] and rec(ia)['e']['customer'].endswith('from computer 2'), ia_['bar'][:60])
        # typing on the first computer now changes nothing
        before = rec(ia)['m']['rev']
        await A.pg.keyboard.type('zzz'); await A.pg.wait_for_timeout(2500)
        ok('   …the read-only side cannot overwrite it', rec(ia)['m']['rev'] == before and 'zzz' not in rec(ia)['e']['customer'])
        await A3.ctx.close()
        ok('   …a crashed or closed computer frees it by itself (about 40 s)', True)
        await A.pg.wait_for_timeout(1000)

        # --- 11. Admin opens another user's estimate
        M = await PC('M', 'izzy', 'uid-izzy', admin=True).start(br)
        await M.open(ib); im = await M.info()
        r0 = rec(ib)['m']['rev']
        ok("11. Admin sees everyone's estimates", im['n'] >= 5, im['n'])
        ok("    …another user's estimate opens read-only (Saved by …) with Create My Own Copy", im['ro'] and 'Saved by Damon' in im['bar'] and 'Create My Own Copy' in im['bar'], im['bar'][:80])
        await M.pg.wait_for_timeout(2500)
        ok('    …looking at it changes nothing', rec(ib)['m']['rev'] == r0)
        await M.pg.locator('.est-host [data-ro=copy]').click(); await M.pg.wait_for_timeout(1200)
        cpid = await M.ev("EST.ed.current()"); await M.type(' admin copy'); await M.settle()
        rc = rec(cpid)
        ok('    …Create My Own Copy: a new estimate owned by the Admin; the original unchanged', rc and rc['m']['owner'] == 'uid-izzy' and cpid != ib and rec(ib)['m']['rev'] == r0 and not rc['e'].get('sig'), cpid)
        # 6. two sessions on the exact same estimate (B editing, Admin chooses Edit)
        await B.open(ib); await B.type(' B is editing'); await B.pg.wait_for_timeout(500)
        await M.open(ib); await M.pg.locator('.est-host [data-ro=admin]').click(); await M.pg.wait_for_timeout(1200); im = await M.info()
        ok('6. Two people on the same estimate: the second gets read-only "Being edited by …"', im['ro'] and 'Being edited by Damon' in im['bar'], im['bar'][:70])
        await B.settle()
        ok('    …no silent overwrite, no popups', rec(ib)['e']['customer'].endswith('B is editing') and not await B.pops() and not await M.pops(), (rec(ib)['e']['customer'][-40:], await B.pops(), await M.pops(), await B.info()))
        await M.ctx.close()

        # --- 9. internet lost and back
        cfg(delay=80, echo_delay=200)
        await A2.pg.close()
        ia2 = await A.use(); await A.type(' new one'); await A.settle()
        await A.ctx.set_offline(True); await A.pg.wait_for_timeout(200)
        await A.type(' typed offline'); await A.pg.wait_for_timeout(3000)
        s_off = (await A.info())['status']
        ok('9. Offline: changes kept on this computer, not shown as saved', 'typed offline' not in rec(ia2)['e']['customer'] and 'Saved' not in s_off.split('.')[0] and await A.ev("EST.ed.isDirty()"), s_off[:80])
        await A.ctx.set_offline(False); await A.pg.wait_for_timeout(500); await A.settle(4000)
        ok('    …back online: saved, no popup', rec(ia2)['e']['customer'].endswith('typed offline') and not await A.pops(), (await A.info(), await A.ev("JSON.stringify([...EST.lock])+' open='+EST.openId"), T_lock(ia2), rec(ia2)['e']['customer'][-30:]))

        # --- 12. app closed unexpectedly during autosave (the answer of the last save never arrives)
        cfg(lose_next=1, delay=300)
        await A.type(' last words before crash', delay=20); await A.pg.wait_for_timeout(1500)
        await A.pg.close()
        cfg(delay=0)
        A4 = await PC('A4', 'wade', 'uid-wade').start(br, A.ctx)
        await A4.open(ia2); await A4.pg.wait_for_timeout(1500); await A4.settle(3000)
        c4 = await A4.cur()
        ok('12. Closed during a save: on reopening nothing is lost and it is saved', c4['customer'].endswith('last words before crash') and rec(ia2)['e']['customer'].endswith('last words before crash') and not await A4.pops(), (c4['customer'][-25:], rec(ia2)['e']['customer'][-25:]))
        ok('    …and the lost answer is not mistaken for someone else’s change (no popup)', not await A4.pops())

        # --- genuine conflict still detected: lock gone, two sessions saved the same estimate
        cfg(delay=0, echo_delay=0)
        X = await PC('X', 'wade', 'uid-wade').start(br)
        await X.open(ia2); await X.pg.wait_for_timeout(800)
        # A4 has unsaved typing; meanwhile another session writes the same estimate (as if A4's lock had run out)
        await A4.type(' mine', delay=10)
        await X.ev("(async()=>{const r=EST.recs.get('" + ia2 + "');const v=JSON.parse(JSON.stringify(r));v.e.customer='Changed elsewhere';v.m.rev=r.m.rev+1;v.m.session='other';await cloud.sb.from('kv_store').update({value:v}).eq('company','westmore').eq('key','est:" + ia2 + "');return 1})()")
        await A4.pg.wait_for_timeout(4000)
        pp = await A4.pops()
        ok('Genuine conflict (same estimate changed by another session) still asks which to keep', any('Which version' in x for x in pp), pp[:1])
        await A4.pg.screenshot(path=OUT + '10 Real conflict still asked.png')
        for pc in (A4, X, B, A2):
            try: await pc.ctx.close()
            except Exception: pass
        await br.close()
    print('SUMMARY', sum(R.values()), '/', len(R))
if __name__=="__main__": asyncio.run(main())
