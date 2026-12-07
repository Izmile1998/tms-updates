"""Stage D: Work Orders list with 5,000 records - what a person does with it, the same steps on 1.0.965 (every row in the page)
and 1.0.966 (only the rows in view). usage: TMS_URL=... python3 tDfunc.py <label>"""
import asyncio, json, sys
from playwright.async_api import async_playwright
from apop import boot, openm, closeall
from tDtables import WO
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tDfunc_{LABEL}.json'; RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:300], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
H = r"""(()=>{window.__wo={
 pane:()=>mdiWindows.get('workorders').pane,
 sc:()=>{const tb=__wo.pane().querySelector('tbody');for(let p=tb.parentElement;p&&p!==document.body;p=p.parentElement){const o=getComputedStyle(p).overflowY;if(o==='auto'||o==='scroll')return p;}return null},
 ids:()=>v9WOEntries().map(w=>w.id),
 rows:()=>[...__wo.pane().querySelectorAll('tbody tr[data-wo]')],
 vis:()=>{const sc=__wo.sc(),r=sc.getBoundingClientRect(),th=sc.querySelector('thead');const top=r.top+(th?th.getBoundingClientRect().height:0);
   return __wo.rows().filter(x=>{const b=x.getBoundingClientRect();return b.height>0&&b.top>=top-1&&b.bottom<=r.bottom+1}).map(x=>x.dataset.wo)},
 selRows:()=>__wo.rows().filter(x=>x.classList.contains('sel')).map(x=>x.dataset.wo),
 th:()=>[...__wo.pane().querySelectorAll('thead th')].map(x=>Math.round(x.getBoundingClientRect().width)),
 avail:()=>{const S=__wo.pane().__v966;return S?S.rows.length:__wo.rows().length}
};return 1})()"""
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p); cdp = await pg.context.new_cdp_session(pg); await cdp.send('Performance.enable'); await cdp.send('HeapProfiler.enable')
        J = lambda c: ev("JSON.stringify(" + c + ")")
        async def j(c): return json.loads(await J(c))
        await ev(WO); await ev("(()=>{v8WOFilter='All';selected.workorders='';return 1})()"); await openm(pg, ev, 'fleet', 'workorders'); await pg.wait_for_timeout(1500)
        await ev(H)
        ids = await j("__wo.ids()")
        rec('V1', 'All work orders are in the list', f'{len(ids)} rows available (in the page or ready to be drawn)', {'records': len(ids), 'available': await ev("__wo.avail()"), 'rows_in_page': await ev("__wo.rows().length")}, await ev("__wo.avail()") == len(ids))
        top = await j("__wo.vis()")
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight;return 1})()"); await pg.wait_for_timeout(400)
        end = await j("__wo.vis()")
        rec('V2', 'Top and bottom of the list', 'first rows at the top in list order; the last work order at the bottom', {'top': top[:3], 'expected_top': ids[:3], 'bottom': end[-3:], 'expected_bottom': ids[-3:]}, top[:3] == ids[:3] and end[-1:] == ids[-1:])
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.5;return 1})()"); await pg.wait_for_timeout(400)
        mid = await j("__wo.vis()"); i0 = ids.index(mid[0]) if mid and mid[0] in ids else -1
        rec('V3', 'Middle of the list (scrolled half way)', 'the rows on screen are consecutive work orders in list order, about half way', {'first_on_screen_index': i0, 'on_screen': len(mid), 'consecutive': mid == ids[i0:i0 + len(mid)]}, i0 > 1000 and mid == ids[i0:i0 + len(mid)] and len(mid) > 10)
        # select a row in the middle by clicking it
        k = mid[5]
        bb = await j(f"(()=>{{const r=__wo.pane().querySelector('tr[data-wo=\"{k}\"]').getBoundingClientRect();return [r.x+40,r.y+r.height/2]}})()")
        await pg.mouse.click(bb[0], bb[1]); await pg.wait_for_timeout(300)
        s1 = await j("{sel:selected.workorders,hl:__wo.selRows()}")
        await ev("(()=>{__wo.sc().scrollTop=0;return 1})()"); await pg.wait_for_timeout(300)
        await ev(f"(()=>{{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.5;return 1}})()"); await pg.wait_for_timeout(400)
        s2 = await j("{sel:selected.workorders,hl:__wo.selRows()}")
        rec('V4', 'Click a row half way down, scroll to the top and back', 'that work order is selected and highlighted (only that one), also after scrolling away and back', {'clicked': k, 'after_click': s1, 'after_scrolling_back': s2}, s1['sel'] == k and s1['hl'] == [k] and s2['sel'] == k and s2['hl'] == [k])
        # keyboard
        kk = {}
        await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(250); kk['down'] = await ev("selected.workorders")
        await pg.keyboard.press('PageDown'); await pg.wait_for_timeout(300); kk['pagedown'] = await ev("selected.workorders")
        await pg.keyboard.press('End'); await pg.wait_for_timeout(400); kk['end'] = await ev("selected.workorders"); kk['end_visible'] = kk['end'] in await j("__wo.vis()")
        await pg.keyboard.press('Home'); await pg.wait_for_timeout(400); kk['home'] = await ev("selected.workorders"); kk['home_visible'] = kk['home'] in await j("__wo.vis()")
        for _ in range(45): await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(30)
        await pg.wait_for_timeout(300); kk['down45'] = await ev("selected.workorders"); kk['down45_visible'] = kk['down45'] in await j("__wo.vis()")
        ik = ids.index(k)
        exp = {'down': ids[ik + 1], 'pagedown': ids[ik + 11], 'end': ids[-1], 'home': ids[0], 'down45': ids[45]}
        rec('V5', 'Keyboard: Down, PageDown, End, Home, then Down 45 times', 'next row, 10 further, the last work order, the first one, the 46th; each one visible', {'got': kk, 'expected': exp},
            all(kk[x] == exp[x] for x in exp) and kk['end_visible'] and kk['home_visible'] and kk['down45_visible'])
        # Enter opens
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(900)
        op = await j("[...mdiWindows.keys()].filter(x=>/^wo-detail:/.test(x))")
        rec('V6', 'Enter on the selected work order', 'its detail window opens', {'selected': kk['down45'], 'open_windows': op}, ('wo-detail:' + kk['down45']) in op)
        for x in op: await ev(f"(()=>{{mdiTryClose('{x}',true);return 1}})()")
        await ev("(()=>{mdiFocus('workorders');return 1})()"); await pg.wait_for_timeout(300)
        # double-click opens
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.8;return 1})()"); await pg.wait_for_timeout(400)
        dk = (await j("__wo.vis()"))[3]
        bb = await j(f"(()=>{{const r=__wo.pane().querySelector('tr[data-wo=\"{dk}\"]').getBoundingClientRect();return [r.x+40,r.y+r.height/2]}})()")
        await pg.mouse.dblclick(bb[0], bb[1]); await pg.wait_for_timeout(900)
        op = await j("[...mdiWindows.keys()].filter(x=>/^wo-detail:/.test(x))")
        rec('V7', 'Double-click a row 80% down', 'its detail window opens', {'row': dk, 'open_windows': op}, ('wo-detail:' + dk) in op)
        for x in op: await ev(f"(()=>{{mdiTryClose('{x}',true);return 1}})()")
        await ev("(()=>{mdiFocus('workorders');return 1})()"); await pg.wait_for_timeout(300)
        # filter and search
        await ev("(()=>{TMSV8.changeWOFilter('Open');return 1})()"); await pg.wait_for_timeout(900); await ev(H)
        f1 = {'records': len(await j("__wo.ids()")), 'available': await ev("__wo.avail()"), 'all_open': await ev("v9WOEntries().every(w=>w.status!=='Completed')")}
        await ev("(()=>{TMS.search('PERF-0042');return 1})()"); await pg.wait_for_timeout(900); await ev(H)
        f2 = {'records': len(await j("__wo.ids()")), 'on_screen': await j("__wo.vis()")}
        await ev("(()=>{TMS.search('');TMSV8.changeWOFilter('All');return 1})()"); await pg.wait_for_timeout(900); await ev(H)
        f3 = {'records': len(await j("__wo.ids()")), 'available': await ev("__wo.avail()")}
        rec('V8', 'Filter Open, search PERF-0042, then clear both', 'Open only; the one match on screen; all back', {'open': f1, 'search': f2, 'cleared': f3},
            f1['all_open'] and f1['available'] == f1['records'] and 'PERF-0042' in f2['on_screen'] and f3['available'] == len(ids))
        # printing
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.3;return 1})()"); await pg.wait_for_timeout(300)
        pr = await ev("(()=>{window.dispatchEvent(new Event('beforeprint'));return __wo.rows().length})()")
        po = await ev("(()=>{window.dispatchEvent(new Event('afterprint'));return __wo.rows().length})()")
        rec('V9', 'Printing the list (beforeprint / afterprint)', f'all {len(ids)} rows in the page while printing', {'rows_while_printing': pr, 'rows_after_printing': po}, pr == len(ids))
        # redraw while scrolled (as after a sync) - selection and position kept
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.6;return 1})()"); await pg.wait_for_timeout(400)
        v0 = await j("__wo.vis()"); sk = v0[4]
        bb = await j(f"(()=>{{const r=__wo.pane().querySelector('tr[data-wo=\"{sk}\"]').getBoundingClientRect();return [r.x+40,r.y+r.height/2]}})()")
        await pg.mouse.click(bb[0], bb[1]); await pg.wait_for_timeout(300)
        st0 = await ev("__wo.sc().scrollTop"); await ev("(()=>{module='workorders';render();return 1})()"); await pg.wait_for_timeout(500)
        r1 = {'scroll_before': st0, 'scroll_after': await ev("__wo.sc().scrollTop"), 'same_rows_on_screen': (await j("__wo.vis()")) == v0, 'selected': await ev("selected.workorders"), 'highlighted': await j("__wo.selRows()")}
        rec('V10', 'Row selected 60% down, then the list is redrawn (as after a sync)', 'same position, same rows on screen, same row selected and highlighted', r1,
            abs(r1['scroll_before'] - r1['scroll_after']) <= 2 and r1['same_rows_on_screen'] and r1['selected'] == sk and r1['highlighted'] == [sk])
        # a work order added while scrolled (live update)
        await ev("(()=>{db.workorders.push({id:'PERF-9999',unit:'400001',truck:'400001',status:'Open',opened:'2026-12-01',date:'2026-12-01',vendor:'Synthetic vendor 1',problem:'added live',lines:[]});module='workorders';render();return 1})()"); await pg.wait_for_timeout(500)
        ad = {'records': len(await j("__wo.ids()")), 'available': await ev("__wo.avail()"), 'in_list': await ev("v9WOEntries().some(w=>w.id==='PERF-9999')")}
        rec('V11', 'A work order arrives while the list is scrolled', 'it is in the list; nothing else lost', ad, ad['in_list'] and ad['available'] == ad['records'] == len(ids) + 1)
        await ev("(()=>{db.workorders=db.workorders.filter(w=>w.id!=='PERF-9999');module='workorders';render();return 1})()"); await pg.wait_for_timeout(400)
        # column widths do not jump
        await ev("(()=>{__wo.sc().scrollTop=0;return 1})()"); await pg.wait_for_timeout(300); w0 = await j("__wo.th()")
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.47;return 1})()"); await pg.wait_for_timeout(300); w1 = await j("__wo.th()")
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight;return 1})()"); await pg.wait_for_timeout(300); w2 = await j("__wo.th()")
        rec('V12', 'Column widths at the top, middle and end of the list', 'the same (within 1 px)', {'top': w0, 'middle': w1, 'end': w2}, all(abs(a - c) <= 1 and abs(a - d) <= 1 for a, c, d in zip(w0, w1, w2)))
        # taller window: the view is filled
        await ev("(()=>{const x=mdiWindows.get('workorders');mdiSetRect(x,{left:20,top:20,width:1400,height:1000});return 1})()"); await pg.wait_for_timeout(600)
        await ev("(()=>{const s=__wo.sc();s.scrollTop=s.scrollHeight*0.33;return 1})()"); await pg.wait_for_timeout(400)
        fill = await j("(()=>{const sc=__wo.sc(),r=sc.getBoundingClientRect();const v=__wo.rows().map(x=>x.getBoundingClientRect()).filter(b=>b.bottom>r.top&&b.top<r.bottom);return {client:Math.round(sc.clientHeight),covered:v.length?Math.round(Math.min(r.bottom,v[v.length-1].bottom)-Math.max(r.top,v[0].top)):0}})()")
        rec('V13', 'Window made taller, list scrolled a third down', 'rows fill the whole list area (no blank part)', fill, fill['covered'] >= fill['client'] - 30)
        # open / close 30 times
        async def mem():
            for _ in range(2): await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(200)
            x = {i['name']: i['value'] for i in (await cdp.send('Performance.getMetrics'))['metrics']}; return {'nodes': int(x['Nodes']), 'listeners': int(x['JSEventListeners']), 'heap_mb': round(x['JSHeapUsedSize'] / 1e6, 2)}
        await closeall(pg, ev); await ev("(()=>{db.workorders=db.workorders.filter(w=>!/^PERF-/.test(w.id));for(let i=0;i<1000;i++)db.workorders.push({id:'PERF-'+String(i).padStart(4,'0'),unit:'400001',truck:'400001',status:'Open',opened:'2026-11-01',vendor:'v',problem:'p',lines:[]});return 1})()")
        await openm(pg, ev, 'fleet', 'workorders'); await closeall(pg, ev); m0 = await mem(); ser = []
        for i in range(30):
            await ev("(()=>{setRibbon('fleet');mdiOpen('workorders');return 1})()"); await pg.wait_for_timeout(250)
            await ev("(()=>{const p=mdiWindows.get('workorders').pane;const t=p.querySelector('tbody');let s=t.parentElement;while(s&&getComputedStyle(s).overflowY!=='auto')s=s.parentElement;if(s)s.scrollTop=3000;return 1})()"); await pg.wait_for_timeout(120)
            await closeall(pg, ev)
            if i % 10 == 9: ser.append(await mem())
        m1 = ser[-1]; await pg.wait_for_timeout(1500); st = await ev("window.V966?V966.st.size:0")
        rec('V14', 'Work Orders (1,000 records) opened, scrolled and closed 30 times (measured after 10, 20, 30)', 'no growth from 10 to 30 in listeners and DOM nodes; no virtual list held after closing', {'after_first': m0, 'every_10': ser, 'virtual_lists_held': st},
            ser[-1]['listeners'] - ser[0]['listeners'] <= 5 and ser[-1]['nodes'] - ser[0]['nodes'] <= 100 and st == 0)
        e = [x for x in errs if 'ERR_FAILED' not in x and '404' not in x]
        rec('E', 'Page errors (excluding blocked external requests and the missing test PDF)', 'none', e[-5:], not e)
        await b.close()
if __name__=="__main__": asyncio.run(main())
