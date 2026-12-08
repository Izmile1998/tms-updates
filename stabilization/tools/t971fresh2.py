"""1.0.971 fresh-on-reopen, part 2: windows the sweep could not reach plus the keep rules.
python3 t971fresh2.py <label>  (TMS_URL picks the build)"""
import asyncio, json, sys, os
from base import start, clean
from playwright.async_api import async_playwright
L = sys.argv[1]; R = []
def rec(name, ok, detail=''): R.append({'test': name, 'ok': bool(ok), 'detail': detail}); print('PASS' if ok else 'FAIL', name, detail)
LOGIN = """(()=>{document.getElementById('loginCompany').value='westmore';document.getElementById('loginUser').value='izzy';document.getElementById('loginPassword').value='x';cloudOldLogin({preventDefault(){}});return signedIn})()"""
async def main():
  async with async_playwright() as p:
    b, pg, ev, errs = await start(p, 1500, 950); await clean(pg)
    w = lambda ms: pg.wait_for_timeout(ms)
    async def op(k): await ev(f"mdiOpen('{k}')"); await w(900)
    async def cl(k): await ev(f"mdiTryClose('{k}')"); await w(500)
    # seed: three extra test locations and three claims
    await ev("""(()=>{for(let i=1;i<=3;i++)locationsData.push({name:'Test Yard '+i,address:i+' Test Rd',city:'Testville',st:'CT',zip:'0600'+i,z:'',off:'1',pool:'',contact:'',phone:'',eight:'',notes:''});
      const base={type:'Accident / Claim',status:'Open',reference:'',driver:'',truck:'',notes:''};
      for(let i=1;i<=3;i++){const c=Object.assign({},base,{id:'CLT-'+i,date:'2026-0'+i+'-10'});db.cases.push(c);}
      return db.cases.filter(c=>v8CaseType(c,'claims')).length})()""")
    # Locations: select row 3
    await op('locationslist'); await ev("TMSV5.pickAux('locationslist',2)"); await w(300)
    idx = "(v5AuxChoice.locationslist===undefined?0:v5AuxChoice.locationslist)"
    s1 = await ev(idx); await cl('locationslist'); await op('locationslist'); s2 = await ev(idx); await cl('locationslist')
    rec('Locations selection resets on close', s1 == 2 and s2 == 0, f'selected {s1}, after reopen {s2}')
    # Claims: select the second claim
    await op('claims'); ids = await ev("JSON.stringify(db.cases.filter(c=>v8CaseType(c,'claims')).map(c=>c.id))"); ids = json.loads(ids)
    selq = "(()=>{const e=mdiWindows.get('claims').el;const r=e.querySelector('tr.selected-row');return r?r.cells[0].textContent:''})()"
    first = await ev(selq); await ev(f"TMSV8.pickCase('claims','{ids[1]}')"); await w(300); s1 = await ev(selq)
    await cl('claims'); await op('claims'); s2 = await ev(selq); await cl('claims')
    rec('Claims selection resets on close', s1 == ids[1] and s2 == first and s2 != s1, f'fresh {first}, selected {s1}, after reopen {s2}')
    # Logs: filter chips
    await op('mgmt_logs'); d0 = await ev("v59Filter+'/'+v59When+'/'+v59Scope")
    await ev("TMSV9.logsFilter('all');TMSV9.logsWhen('today')"); await w(300); d1 = await ev("v59Filter+'/'+v59When+'/'+v59Scope")
    await ev("mdiMinimize('mgmt_logs')"); await w(300); await ev("mdiFocus('mgmt_logs')"); await w(300); dm = await ev("v59Filter+'/'+v59When+'/'+v59Scope")
    await cl('mgmt_logs'); await op('mgmt_logs'); d2 = await ev("v59Filter+'/'+v59When+'/'+v59Scope"); await cl('mgmt_logs')
    rec('Logs filters reset on close', d1 != d0 and d2 == d0, f'fresh {d0}, set {d1}, after reopen {d2}')
    rec('Logs filters kept on minimize', dm == d1, f'after restore {dm}')
    # Fuel Reports: period chips and dates
    q = "JSON.stringify(v31S.fuelreports||null)"
    await op('fuelreports'); a0 = await ev(q); await ev("TMSV31.chip('fuelreports','lastmonth')"); await w(300); a1 = await ev(q)
    await cl('fuelreports'); await op('fuelreports'); a2 = await ev(q); await cl('fuelreports')
    rec('Fuel Reports period resets on close', a1 != a0 and a2 == a0, f'fresh {a0[:40]} set {a1[:40]} reopen {a2[:40]}')
    # Work orders: type + status
    wq = "(()=>{const e=mdiWindows.get('workorders').el;return [...e.querySelectorAll('select')].slice(0,2).map(s=>s.value).join('/')})()"
    await op('workorders'); d0 = await ev(wq)
    await ev("TMSV10.type('Trailer')"); await w(300); await ev("TMSV8.changeWOFilter('Completed')"); await w(300); d1 = await ev(wq)
    await ev("mdiMinimize('workorders')"); await w(300); await ev("mdiFocus('workorders')"); await w(300); dm = await ev(wq)
    await cl('workorders'); await op('workorders'); d2 = await ev(wq)
    rec('Work Orders type/status filters reset on close', d1 != d0 and d2 == d0, f'fresh {d0}, set {d1}, after reopen {d2}')
    rec('Work Orders filters kept on minimize', dm == d1, f'after restore {dm}')
    await cl('workorders')
    # Keep rules on Citations: sort, column width, window size
    await op('citations')
    geo = "(()=>{const e=mdiWindows.get('citations').el;const ths=[...e.querySelectorAll('th.v23-th')];return JSON.stringify({w:e.offsetWidth,h:e.offsetHeight,col:ths.map(t=>Math.round(t.getBoundingClientRect().width)).slice(0,4),sort:ths.map(t=>(t.querySelector('.v23-ind')||{}).textContent||'').join('|')+'#'+ths.map(t=>t.getAttribute('aria-sort')||t.className).join('|')})})()"
    g0 = json.loads(await ev(geo))
    await ev("(()=>{const e=mdiWindows.get('citations').el;e.querySelectorAll('th.v23-th')[2].click();})()"); await w(400)
    # drag the resize grip of column 1 by +60 px with the real mouse
    bx = json.loads(await ev("(()=>{const r=mdiWindows.get('citations').el.querySelectorAll('th.v23-th .v80-rz')[1].getBoundingClientRect();return JSON.stringify([r.left+r.width/2,r.top+r.height/2])})()"))
    await pg.mouse.move(*bx); await pg.mouse.down(); await pg.mouse.move(bx[0] + 30, bx[1], steps=4); await pg.mouse.move(bx[0] + 60, bx[1], steps=4); await pg.mouse.up(); await w(400)
    # resize the window from its bottom-right corner
    br = json.loads(await ev("(()=>{const r=mdiWindows.get('citations').el.querySelector('.mdi-resize.se').getBoundingClientRect();return JSON.stringify([r.left+r.width/2,r.top+r.height/2])})()"))
    await pg.mouse.move(*br); await pg.mouse.down(); await pg.mouse.move(br[0] - 60, br[1] - 50, steps=6); await pg.mouse.move(br[0] - 120, br[1] - 100, steps=6); await pg.mouse.up(); await w(400)
    g1 = json.loads(await ev(geo)); await cl('citations'); await op('citations'); g2 = json.loads(await ev(geo))
    rec('Citations sort order kept after close', g1['sort'] != g0['sort'] and g2['sort'] == g1['sort'], f"fresh {g0['sort'][:60]} | set {g1['sort'][:60]} | reopen {g2['sort'][:60]}")
    rec('Citations column widths kept after close', g1['col'] != g0['col'] and g2['col'] == g1['col'], f"fresh {g0['col']} set {g1['col']} reopen {g2['col']}")
    rec('Citations window size kept after close', (g1['w'], g1['h']) != (g0['w'], g0['h']) and (g2['w'], g2['h']) == (g1['w'], g1['h']), f"fresh {g0['w']}x{g0['h']} set {g1['w']}x{g1['h']} reopen {g2['w']}x{g2['h']}")
    # position: drag the title bar
    pos = "(()=>{const e=mdiWindows.get('citations').el;return JSON.stringify([e.style.left,e.style.top,e.style.width,e.style.height])})()"
    tb = json.loads(await ev("(()=>{const r=mdiWindows.get('citations').el.querySelector('.mdi-title').getBoundingClientRect();return JSON.stringify([r.left+200,r.top+r.height/2])})()"))
    await pg.mouse.move(*tb); await pg.mouse.down(); await pg.mouse.move(tb[0] + 40, tb[1] + 30, steps=5); await pg.mouse.move(tb[0] + 80, tb[1] + 60, steps=5); await pg.mouse.up(); await w(400)
    p1 = await ev(pos); await cl('citations'); await op('citations'); p2 = await ev(pos)
    rec('Citations window position kept after close', p2 == p1, f'set {p1} reopen {p2}')
    # maximized at close: not stored, reopens at the last normal size
    await ev("mdiMaximize('citations')"); await w(300); await cl('citations'); await op('citations'); p3 = await ev(pos); mx = await ev("mdiWindows.get('citations').maximized")
    rec('Maximized window is not stored as its size', p3 == p1 and not mx, f'reopen {p3} maximized {mx}')
    # smaller browser window: remembered rect kept inside the desk
    await cl('citations'); await pg.set_viewport_size({'width': 1000, 'height': 650}); await w(500); await op('citations')
    fit = await ev("(()=>{const e=mdiWindows.get('citations').el,d=mdiDesktop();const r=e.getBoundingClientRect(),q=d.getBoundingClientRect();return JSON.stringify({inside:r.left>=q.left-1&&r.top>=q.top-1&&r.right<=q.right+1&&r.bottom<=q.bottom+1,r:[r.left,r.top,r.width,r.height].map(Math.round),d:[q.width,q.height].map(Math.round)})})()")
    rec('Remembered size fits a smaller browser window', json.loads(fit)['inside'], fit)
    await pg.set_viewport_size({'width': 1500, 'height': 950}); await w(500)
    # Sign out with Citations open (search + selection), sign in, reopen -> fresh
    st = "(()=>{const e=mdiWindows.get('citations').el;const s=e.querySelector('input[type=search],input[placeholder*=earch]');return JSON.stringify({q:s?s.value:null,sel:e.querySelectorAll('tbody tr.selected-row,tbody tr.v80-sel,tbody tr.sel,tbody tr[aria-selected=true]').length,v80sel:V80.sel,v80f:V80.filter})})()"
    f0 = await ev(st)
    rows = await ev("mdiWindows.get('citations').el.querySelectorAll('tbody tr').length")
    await ev("(()=>{const e=mdiWindows.get('citations').el;const r=e.querySelectorAll('tbody tr');if(r[2])r[2].dispatchEvent(new MouseEvent('click',{bubbles:true}));})()"); await w(300)
    await ev("(()=>{const e=mdiWindows.get('citations').el;const s=e.querySelector('input[type=search],input[placeholder*=earch]');if(s){s.value='zz';s.dispatchEvent(new Event('input',{bubbles:true}));}})()"); await w(500)
    await ev("(()=>{const e=mdiWindows.get('citations').el;const s=[...e.querySelectorAll('select')].find(x=>[...x.options].some(o=>o.value!==x.value));if(s){s.value=[...s.options].find(o=>o.value!==s.value).value;s.dispatchEvent(new Event('change',{bubbles:true}));}})()"); await w(400)
    f1 = await ev(st)
    await ev("logoutFinish()"); await w(1200); await ev(LOGIN); await w(1500); await clean(pg)
    await op('citations'); f2 = await ev(st)
    rec('Sign out and in: Citations opens fresh', f1 != f0 and f2 == f0, f'fresh {f0} set {f1} after sign-in {f2} (rows {rows})')
    await cl('citations')
    open(f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit971/fresh2_{L}.json', 'w').write(json.dumps({'results': R, 'errors': errs[:20]}, indent=1))
    print('errors', len(errs), errs[:5])
    await b.close()
asyncio.run(main())
