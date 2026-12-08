"""Uploads per list over N seconds on one computer whose citations and estimate templates were created on it (fields
in the app's own order, the server keeps them in its order). Background saves every 8 s like truck positions.
usage: python3 t972idle10.py <label> <url> <seconds>"""
import asyncio, json, sys, collections
import tmulti as T, t964 as X, random, base64
from playwright.async_api import async_playwright
L, URL, SECS = sys.argv[1], sys.argv[2], int(sys.argv[3])
KS = ["id,cit,oos,src,code,date,desc,dver,files,notes,state,truck,vtype,driver,srcKey,status,outcome,courtDate,courtText,courtTime,courtType",
      "id,vk,cit,cmv,fvk,haz,lic,mph,oos,code,date,desc,dver,court,files,notes,state,truck,vtype,courts,driver,points,status,attName,lastUpd,outcome,attEmail,attNotes,attPhone,convDate,courtAddr,courtDate,courtText,courtTime,courtType,courtPhone,courtContact"]
def cit(i):
    ks = KS[i % 2].split(','); random.shuffle(ks); c = {}
    for k in ks:
        c[k] = {'id': 'CT-%04d' % i, 'files': [{'name': 'f%d.pdf' % i, 'size': 1000 + i, 'type': 'application/pdf', 'path': 'westmore/cit/f%d.pdf' % i}] if i < 2 else [],
                'notes': [{'ts': '2026-12-0%dT1%d:00:00.000Z' % (1 + i % 7, i % 10), 'text': 'note %d' % i, 'user': 'izzy'}] if i % 3 == 0 else [],
                'courts': [{'date': '2026-12-20', 'time': '09:00', 'type': 'Hearing'}], 'date': '2026-0%d-1%d' % (1 + i % 9, i % 10), 'truck': '585512',
                'status': 'Open', 'points': 2, 'oos': False, 'cmv': True, 'haz': False}.get(k, 'x%d' % i)
    return c
THEME = {'font': 'Roboto', 'text': '#222222', 'accent': '#111111', 'bar': '#e3e3e3', 'cols': {'desc': 'Description', 'qty': 'QTY', 'hrs': 'HRS', 'price': 'Price', 'total': 'Subtotal'},
         'sumShow': {'parts': True, 'labor': True, 'shop': True, 'epa': True, 'fees': True, 'paid': True}, 'baseSize': 13, 'titleSize': 24, 'headerLayout': 'logo-left'}
def tpl(i, ref):
    t = {'id': 'tpl%d' % i, 'name': 'Template %d' % i, 'title': 'Invoice', 'theme': dict(THEME), 'layout': {'co': {}, 'lg': {}} if i else {}, 'orig': {'title': 'Invoice', 'theme': dict(THEME), 'layout': {}}}
    if ref: t['ref'] = 'data:image/jpeg;base64,' + base64.b64encode(random.randbytes(70000)).decode()
    if i == 2: t['original'] = {'name': 'o.pdf', 'size': 407632, 'type': 'application/pdf', 'path': 'westmore/estimate-originals/o.pdf'}
    return t
async def main():
    T.cfg(jsonb=1); X.seed(n_wo=3)
    T.cfg(delay=0, echo_delay=0, rows=[{'company': 'westmore', 'key': 'db:citations', 'value': [cit(i) for i in range(44)], 'updated_by': 'seed', 'updated_at': X.TS},
                                       {'company': 'westmore', 'key': 'db:estTpl', 'value': [tpl(0, False), tpl(1, True), tpl(2, True)], 'updated_by': 'seed', 'updated_at': X.TS}])
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=X.CHROME, headless=True, args=['--no-sandbox'])
        pc = await X.start(br, await X.newctx(br), url=URL)
        for w in ('citations', 'estimates'): await pc.ev(f"mdiOpen('{w}')"); await pc.pg.wait_for_timeout(2500)
        await X.settle(pc, 20000)
        # records made on this computer: same content, fields in the app's order (here: reversed)
        await pc.ev("(()=>{const rv=o=>Array.isArray(o)?o.map(rv):(o&&typeof o==='object')?Object.fromEntries(Object.keys(o).reverse().map(k=>[k,rv(o[k])])):o;const a=rv(db.citations),b=rv(db.estTpl);db.citations.length=0;a.forEach(x=>db.citations.push(x));db.estTpl=b;save();return 1})()")
        await pc.ev("(window.__tk=setInterval(()=>{try{db.truckLast={'585512':{t:Date.now()}};save();}catch(e){}},8000),1)")
        await pc.pg.wait_for_timeout(5000)
        n0 = len(T.http('/ev?since=0')['ev']); per = []
        for m in range(SECS // 60):
            await pc.pg.wait_for_timeout(60000)
            ev = T.http(f'/ev?since={n0}')['ev']; per.append(dict(collections.Counter(e['new']['key'] for e in ev if e.get('new') and e['new']['key'] in ('db:citations', 'db:estTpl'))))
        ev = T.http(f'/ev?since={n0}')['ev']; c = dict(collections.Counter(e['new']['key'] for e in ev if e.get('new')))
        same = await pc.ev("(()=>{const r=T=>JSON.stringify(T);return 1})()")
        out = {'label': L, 'build': await pc.ev('APP_BUILD'), 'seconds': SECS, 'uploads': c, 'cumulative_by_minute': per, 'citations_local': await pc.ev('db.citations.length'), 'errs': pc.errs[:5]}
        print(json.dumps(out)); json.dump(out, open(f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit972_idle10_{L}.json', 'w'), indent=1)
        await br.close()
if __name__ == '__main__': asyncio.run(main())
