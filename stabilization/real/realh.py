"""Harness for tests against the REAL isolated Supabase test database: the real app (test copy pointed at the test
branch), the real supabase-js 2.45.4 library, real sign-in through the app's own sign-in screen, real live updates,
real row-level security and server triggers. Separate browser contexts = separate computers."""
import asyncio, json, os, subprocess, time
APP = os.environ.get('REAL_APP','http://localhost:8791/index.html')
PROXY = None  # no proxy on this machine
ENV = dict(os.environ, NODE_USE_ENV_PROXY='1')
def db(*args):
    r = subprocess.run(['node', '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real/db.js', *args], capture_output=True, text=True, env=ENV, cwd='/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real')
    out = [l for l in r.stdout.splitlines() if l.startswith('{') or l.startswith('null')]
    return json.loads(out[-1]) if out else {'error': r.stderr[-300:]}
def seed(rows):
    p = os.path.join(__import__('tempfile').gettempdir(), 'seed_%d.json' % os.getpid()); json.dump(rows, open(p, 'w')); return db('seed', p)
def get(key, company='westmore'):
    r = db('get', company, key); return r.get('value') if isinstance(r, dict) else None

class PC:
    def __init__(self, name, email):
        self.name, self.email = name, email
    async def start(self, br, ctx=None, company='westmore'):
        self.ctx = ctx or await br.new_context(viewport={'width': 1500, 'height': 900})
        self.pg = pg = await self.ctx.new_page(); self.errs = []; self.alerts = []
        pg.on('pageerror', lambda e: self.errs.append(str(e)[:300]))
        pg.on('dialog', lambda d: (self.alerts.append(d.message[:200]), asyncio.ensure_future(d.dismiss())))
        await pg.goto(APP, wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
        await pg.evaluate("""([co,em,pw])=>{document.getElementById('loginCompany').value=co;document.getElementById('loginUser').value=em;document.getElementById('loginPassword').value=pw;window.__ev("login({preventDefault(){}})");}""",
                          [company, self.email, json.load(open('/tmp/claude-0/s/154506341217/scratchpad/pcsrun/real/env.json'))['pw']])
        for _ in range(60):
            if await self.ev("(()=>{try{return cloud.on&&!!cloud.company}catch(e){return false}})()"): break
            await pg.wait_for_timeout(500)
        await pg.add_style_tag(content='#wnOv,#v94ConnOverlay{display:none!important}')
        await pg.evaluate("()=>{if(!window.v963Now)window.v963Now=()=>Date.now();if(!window.V963Q)window.V963Q={all:()=>[]};}")
        await self.ev("(()=>{if(!cloud.skewS)cloud.skewS=[];return 1})()")  # neutral stand-ins so older builds can run the same steps
        for _ in range(30):   # live updates subscribed and running
            if await self.ev("(()=>cloud.live===true)()"): break
            await pg.wait_for_timeout(500)
        await pg.wait_for_timeout(3000)  # the live feed starts delivering a few seconds after it reports SUBSCRIBED
        return self
    async def ev(self, c): return await self.pg.evaluate("c=>window.__ev(c)", c)
    async def js(self, body): return await self.ev("(()=>{" + body + "})()")
    async def settle(self, ms=20000):
        t = time.time()
        while time.time() - t < ms / 1000:
            if await self.ev("cloud.pending.size===0&&!cloud._flushing"): return True
            await self.pg.wait_for_timeout(300)
        return False
    async def status(self): return await self.js("return (document.getElementById('cloudStat')||{}).textContent||''")
    async def items(self): return await self.js("return V955R.all().map(c=>({n:c.n,key:c.key,id:c.id,kind:c.kind,open:c.open,ref:!!c.ref,need:c.need,state:c.state||'',done:c.done||'',fields:c.fields,mine:c.mine,theirs:c.theirs}))")
async def browser(p):
    return await p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', headless=True, args=['--no-sandbox'], proxy={'server': os.environ.get('HTTPS_PROXY', 'http://127.0.0.1:34613'), 'bypass': 'localhost,127.0.0.1'})

def reset_locks(company='westmore'):
    """Clear work-order locks left on the test branch by earlier tests (each test account releases its own)."""
    co = {'p_company': company}
    for e in ('izzy@pcs.test', 'wade@pcs.test', 'damon@pcs.test', 'stranger@pcs.test'):
        db('rpc-as', e, 'wo_lock_release_mine', json.dumps(co))
        lost = (db('rpc-as', e, 'wo_lock_lost', json.dumps(co)) or {}).get('data') or []
        if lost: db('rpc-as', e, 'wo_lock_ack', json.dumps(dict(co, p_n=[x['n'] for x in lost])))
