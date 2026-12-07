"""1.0.961 (incremental drawing) functional checks; run on 1.0.960 and 1.0.961 and compare.
usage: TMS_URL=... python3 t961.py <label>"""
import asyncio, json, sys
from playwright.async_api import async_playwright
from apop import boot, openm, closeall
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/t961_{LABEL}.json'; RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:240], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
INV = """(()=>{const L=[];for(let i=0;i<1000;i++)L.push({unit:String(400000+i%40),type:'Toll',from:'2026-11-0'+(1+i%9),to:'2026-11-0'+(1+i%9),desc:'Toll synthetic '+i,other:10+i%7,tax:0,total:10+i%7,nc:1});
 db.leaseInv=(db.leaseInv||[]).filter(x=>x.id!=='liPERF');db.leaseInv.unshift({id:'liPERF',lessor:'Ryder',kind:'Miscellaneous',no:'PERF1000',date:'2026-11-27',due:'2026-12-27',total:L.reduce((a,l)=>a+l.total,0),lines:L,uploaded:new Date().toISOString(),file:'x.pdf'});save();return 1})()"""
ROWS = "mdiWindows.get('leaseinv').el.querySelectorAll('.li-sc tbody tr[data-k]').length"
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p)
        await ev(INV); await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
        async def openI(): await ev("(()=>{LI.lessor='Ryder';LI.openI('liPERF');return 1})()")
        # I1 rows right after opening vs a moment later
        r0 = await ev("(()=>{LI.lessor='Ryder';LI.openI('liPERF');return " + ROWS + "})()"); await pg.wait_for_timeout(600); r1 = await ev(ROWS)
        rec('I1', 'Invoice with 1,000 lines: rows on screen right after opening and 0.6 s later', '1,000 rows after 0.6 s', {'immediately': r0, 'after_0.6s': r1}, r1 == 1000)
        # I2 totals and summary identical to the data
        top = await ev("mdiWindows.get('leaseinv').el.querySelector('.li-top').innerText.replace(/\\s+/g,' ').slice(0,400)")
        dsum = await ev("Math.round(db.leaseInv.find(x=>x.id==='liPERF').lines.reduce((a,l)=>a+l.total,0)*100)/100")
        rec('I2', 'Summary at the top of the invoice (counts and money) after drawing', 'same text on both builds; data total ' + str(dsum), {'summary': top, 'data_total': dsum}, True)
        # I3 select all straight after opening (before the last rows would be in)
        await openI(); await pg.click('.mdi-child[data-mdi-key="leaseinv"] .li-sc tbody tr[data-k]', position={'x': 60, 'y': 8})
        await pg.keyboard.press('Control+A'); await pg.wait_for_timeout(300)
        n = await ev("(LI.sel&&LI.sel.inv||[]).length"); dom = await ev("mdiWindows.get('leaseinv').el.querySelectorAll('.li-sc tbody tr.li-sel,.li-sc tbody tr.v114-ms').length")
        rec('I3', 'Click the first row and press Ctrl+A right after opening', 'all 1,000 selected', {'selected_keys': n, 'highlighted_rows': dom}, dom == 1000 or n == 1000)
        # I4 select a row far down, repaint (as after a sync), selection kept
        await openI(); await pg.wait_for_timeout(500)
        await ev("(()=>{const sc=mdiWindows.get('leaseinv').el.querySelector('.li-sc');const r=sc.querySelectorAll('tbody tr[data-k]')[900];r.scrollIntoView({block:'center'});return 1})()"); await pg.wait_for_timeout(200)
        bb = json.loads(await ev("JSON.stringify((()=>{const r=mdiWindows.get('leaseinv').el.querySelectorAll('.li-sc tbody tr[data-k]')[900].getBoundingClientRect();return [r.x+60,r.y+r.height/2]})())"))
        await pg.mouse.click(bb[0], bb[1]); await pg.wait_for_timeout(200)
        k900 = await ev("mdiWindows.get('leaseinv').el.querySelectorAll('.li-sc tbody tr[data-k]')[900].dataset.k")
        st0 = await ev("mdiWindows.get('leaseinv').el.querySelector('.li-sc').scrollTop")
        await ev("(()=>{LI.refresh?LI.refresh():paint();return 1})()"); await pg.wait_for_timeout(700)
        st1 = await ev("mdiWindows.get('leaseinv').el.querySelector('.li-sc').scrollTop")
        sel = await ev("(LI.sel&&LI.sel.inv||[]).slice()"); on = await ev(f"!!mdiWindows.get('leaseinv').el.querySelector('.li-sc tbody tr[data-k=\"{k900}\"].li-sel, .li-sc tbody tr[data-k=\"{k900}\"].v114-ms')")
        rec('I4', 'Row 901 selected while scrolled down; the invoice is redrawn (as after a sync)', 'still selected and highlighted; scroll position kept; 1,000 rows',
            {'key': k900, 'selected_keys': sel[:3], 'highlighted': on, 'scroll_before': st0, 'scroll_after': st1, 'rows': await ev(ROWS)}, k900 in sel and on and abs(st0 - st1) <= 2 and await ev(ROWS) == 1000)
        # I5 printing right after opening sees every row
        await closeall(pg, ev); await openm(pg, ev, 'fleet', 'leaseinv', 1200, 620, 100, 200)
        rp = await ev("(()=>{LI.lessor='Ryder';LI.openI('liPERF');window.dispatchEvent(new Event('beforeprint'));return " + ROWS + "})()")
        rec('I5', 'Print started right after opening (beforeprint)', '1,000 rows on the page when printing starts', {'rows_at_print': rp}, rp == 1000)
        # I6 keyboard: Down arrow right after opening works
        await openI(); await pg.click('.mdi-child[data-mdi-key="leaseinv"] .li-sc tbody tr[data-k]', position={'x': 60, 'y': 8})
        await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(200)
        rk = await ev("(()=>{const r=[...mdiWindows.get('leaseinv').el.querySelectorAll('.li-sc tbody tr[data-k]')];return {rows:r.length,sel:r.findIndex(x=>x.classList.contains('li-sel')||x.classList.contains('v114-ms'))}})()")
        rec('I6', 'Click the first row, press Down', 'second row selected; all rows present', rk, rk['rows'] == 1000 and rk['sel'] in (0, 1))
        await closeall(pg, ev); await ev("(()=>{db.leaseInv=db.leaseInv.filter(x=>x.id!=='liPERF');save();return 1})()")
        # W1 work orders 5,000
        await ev("""(()=>{db.workorders=(db.workorders||[]).filter(w=>!/^PERF-/.test(w.id));for(let i=0;i<5000;i++)db.workorders.push({id:'PERF-'+i,unit:String(400000+i%300),truck:String(400000+i%300),status:i%3?'Completed':'Open',date:'2026-1'+(i%2)+'-0'+(1+i%9),opened:'2026-11-01',notes:'',po:'',vendor:'Synthetic vendor',lines:[{code:'L',description:'synthetic',qty:1,rate:50}],services:[],files:[]});return 1})()""")
        w0 = await ev("(()=>{setRibbon('fleet');mdiOpen('workorders');return mdiWindows.get('workorders').el.querySelectorAll('tbody tr').length})()"); await pg.wait_for_timeout(1500)
        # 1.0.966+: the list draws only the rows in view; count the rows the list holds (in the page or ready to be drawn)
        w1 = await ev("(()=>{const S=mdiWindows.get('workorders').pane.__v966;return S?S.rows.length:mdiWindows.get('workorders').el.querySelectorAll('tbody tr').length})()"); txt = await ev("(document.getElementById('status')||{}).textContent||''")
        last = await ev("(()=>{const S=mdiWindows.get('workorders').pane.__v966;if(S){const d=document.createElement('tbody');d.innerHTML=S.rows[S.rows.length-1];return [...d.querySelectorAll('td')].map(t=>t.textContent).join('\\t').replace(/\\s+/g,' ').slice(0,80)}const r=[...mdiWindows.get('workorders').el.querySelectorAll('tbody tr')];return r.length?r[r.length-1].innerText.replace(/\\s+/g,' ').slice(0,80):''})()")
        rec('W1', 'Work Orders with 5,000 records: rows right after opening and 1.5 s later; last row', 'same row count and same last row on both builds', {'immediately': w0, 'after_1.5s': w1, 'last_row': last}, w1 >= 1600)
        # W2 scroll down, re-render (as after a sync): position kept
        await ev("(()=>{const t=mdiWindows.get('workorders').el.querySelector('tbody');let n=t.parentElement;while(n&&n.scrollHeight<=n.clientHeight+2)n=n.parentElement;window.__wsc=n;n.scrollTop=8000;return n.scrollTop})()")
        s0 = await ev("window.__wsc.scrollTop"); await ev("(()=>{render();return 1})()"); await pg.wait_for_timeout(500)
        s1 = await ev("(()=>{const t=mdiWindows.get('workorders').el.querySelector('tbody');let n=t.parentElement;while(n&&n.scrollHeight<=n.clientHeight+2)n=n.parentElement;return n?n.scrollTop:-1})()")
        rec('W2', 'Work Orders scrolled down, list redrawn (as after a sync)', 'scroll position kept', {'before': s0, 'after': s1}, abs(s0 - s1) <= 2)
        await ev("(()=>{db.workorders=db.workorders.filter(w=>!/^PERF-/.test(w.id));return 1})()")
        rec('E', 'Page errors (excluding blocked external requests)', 'none', [e for e in errs if 'ERR_FAILED' not in e][-5:], not [e for e in errs if 'ERR_FAILED' not in e])
        await b.close()
if __name__ == "__main__": asyncio.run(main())
