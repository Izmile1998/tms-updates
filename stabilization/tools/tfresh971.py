"""1.0.971: does a CLOSED window open fresh? For every ribbon window:
 cycle A: select rows (click, ctrl-click), scroll the list -> close with X -> reopen -> selection / scroll left?
 cycle B: type a search, change every toolbar filter -> close with X -> reopen -> search / filters / list count left?
 cycle M: search + selection -> minimize -> restore -> everything still there?
usage: TMS_URL=... python3 tfresh971.py <label> [only-window-substring]"""
import asyncio, json, sys, os, re
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/tools')
from base import start
from aaaseed import SEED
from invmin import MK
from playwright.async_api import async_playwright
LABEL = sys.argv[1]; ONLY = sys.argv[2] if len(sys.argv) > 2 else ''
OUT = f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit971/fresh_{LABEL}.json'
STATE = r"""((key)=>{const w=mdiWindows.get(key);const e=w&&w.el;if(!e)return JSON.stringify(null);
 const vis=x=>x&&x.offsetParent!==null;
 const srch=[...e.querySelectorAll('input')].filter(i=>vis(i)&&!i.closest('tbody,form,.dept-editor,.v9-editor,[class*=modal]')&&(i.type==='search'||/search|find|filter/i.test((i.placeholder||'')+' '+(i.title||'')+' '+(i.id||'')+' '+(i.className||'')+' '+((i.previousElementSibling||{}).textContent||'')+' '+((i.closest('label')||{}).textContent||'')))&&/^(text|search|)$/.test(i.type||''));
 const sels=[...e.querySelectorAll('select')].filter(s=>vis(s)&&!s.closest('tbody,form,.dept-editor,.v9-editor'));
 srch.forEach((x,i)=>x.dataset.f9s='s'+i);sels.forEach((x,i)=>x.dataset.f9f='f'+i);
 const rows=[...e.querySelectorAll('tbody tr')].filter(r=>vis(r)&&r.cells&&r.cells.length>1&&!r.closest('thead,tfoot'));
 rows.forEach((r,i)=>r.dataset.f9r='r'+i);
 const hb=rows.length?getComputedStyle(rows[rows.length-1]).backgroundColor:'';const isHl=r=>{const c=getComputedStyle(r).backgroundColor;const m=c.match(/\d+/g);return m&&+m[2]>150&&+m[0]<120&&c!==hb;};
 const hl=rows.filter(r=>/\b(sel|selected|is-sel|row-sel|v\d+-sel|on|active|picked|chk)\b/i.test(r.className)||isHl(r)||r.getAttribute('aria-selected')==='true'||(r.querySelector('input[type=checkbox]:checked')!=null)).length;
 const txt=(e.querySelector('.mdi-content')||e).innerText||'';const m=txt.match(/(\d[\d,]*) selected/);
 let sc=null,best=0;e.querySelectorAll('*').forEach(x=>{if(x.scrollHeight>x.clientHeight+40&&x.clientHeight>80){const s=getComputedStyle(x);if(/(auto|scroll)/.test(s.overflowY)&&x.clientHeight*x.clientWidth>best){best=x.clientHeight*x.clientWidth;sc=x;}}});
 if(sc)sc.dataset.f9sc='1';
 const ths=[...e.querySelectorAll('thead th')].filter(vis).map(t=>Math.round(t.getBoundingClientRect().width));
 const r=e.getBoundingClientRect();
 const hlIdx=rows.map((r,i)=>(/\b(sel|selected|is-sel|row-sel|v\d+-sel|on|active|picked|chk|ref-sel|v92-rsel|v114-ms|li-hl|li-sel)\b/i.test(r.className)||isHl(r))?i:-1).filter(i=>i>=0);
 return JSON.stringify({hlIdx,search:srch.map(x=>x.value),filters:sels.map(x=>x.value),filterDef:sels.map(x=>{const o=[...x.options].find(o=>o.defaultSelected);return o?o.value:(x.options[0]||{}).value}),filterOpts:sels.map(x=>[...x.options].map(o=>o.value)),rows:rows.length,hl,selText:m?m[0]:'',scroll:sc?Math.round(sc.scrollTop):null,canScroll:!!sc&&sc.scrollHeight>sc.clientHeight+40,cols:ths,size:[Math.round(r.width),Math.round(r.height)],min:!!w.minimized});})"""
async def main():
    RES = []
    async with async_playwright() as p:
        b, pg, ev, errs = await start(p, 1600, 950)
        await ev(SEED()); await ev(MK); await pg.wait_for_timeout(400)
        await ev("(()=>{window.print=()=>{};window.open=()=>null;return 1})()")
        st = lambda k: ev(f"({STATE})({json.dumps(k)})")
        async def opn(tab, grp, ix):
            await ev(f"(()=>{{setRibbon('{tab}');return 1}})()"); await pg.wait_for_timeout(150)
            before = set(json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")))
            await ev(f"""(()=>{{const b=document.querySelector('.ribbon-item[data-group="{grp}"][data-index="{ix}"]');if(b)b.click();return 1}})()"""); await pg.wait_for_timeout(1300)
            ks = [k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k not in before]
            return ks[-1] if ks else None
        async def close(key):   # the X of the window, like a person
            await ev(f"""(()=>{{const e=(mdiWindows.get({json.dumps(key)})||{{}}).el;const x=e&&e.querySelector('.mdi-title-actions [data-action=close]');if(x)x.click();return 1}})()"""); await pg.wait_for_timeout(500)
            if await ev(f"mdiWindows.has({json.dumps(key)})"):
                await ev("(()=>{document.querySelectorAll('#v11ConfirmShade:not([hidden]) #v11ConfirmYes').forEach(b=>b.click());return 1})()"); await pg.wait_for_timeout(300)
            if await ev(f"mdiWindows.has({json.dumps(key)})"): await ev(f"(()=>{{mdiTryClose({json.dumps(key)},true);return 1}})()")
            await pg.wait_for_timeout(300)
        async def fill(key, i, v):
            await st(key)
            await ev(f"""(()=>{{const x=document.querySelector('[data-f9s="s{i}"]');if(!x)return 0;x.focus();x.value={json.dumps(v)};['input','keyup','change','search'].forEach(t=>x.dispatchEvent(new Event(t,{{bubbles:true}})));return 1}})()"""); await pg.wait_for_timeout(400)
        async def pick(key, i, v):
            await st(key)
            await ev(f"""(()=>{{const x=document.querySelector('[data-f9f="f{i}"]');if(!x)return 0;x.value={json.dumps(v)};['input','change'].forEach(t=>x.dispatchEvent(new Event(t,{{bubbles:true}})));return 1}})()"""); await pg.wait_for_timeout(400)
        async def esc():
            for _ in range(2): await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        tabs = json.loads(await ev("JSON.stringify([...document.querySelectorAll('.express-tab')].filter(t=>t.offsetParent).map(t=>t.dataset.tab||t.getAttribute('data-tab')))"))
        for tab in tabs:
            await ev(f"(()=>{{setRibbon('{tab}');return 1}})()"); await pg.wait_for_timeout(300)
            items = json.loads(await ev("JSON.stringify([...document.querySelectorAll('.ribbon-item')].filter(b=>b.offsetParent).map(b=>[b.dataset.group,b.dataset.index,b.textContent.trim()]))"))
            for grp, ix, label in items:
                if ONLY and ONLY.lower() not in label.lower(): continue
                rec = {'tab': tab, 'label': label}
                try:
                    key = await opn(tab, grp, ix)
                    if not key: await esc(); continue
                    rec['key'] = key; s0 = json.loads(await st(key)); rec['fresh'] = s0
                    if not (s0['search'] or s0['filters'] or s0['rows']): rec['skip'] = 'no search, filter or list'; await close(key); RES.append(rec); continue
                    # ---- cycle A: selection + scroll
                    if s0['rows']:
                        CK = "((sel,ctrl)=>{const td=document.querySelector(sel+' td:nth-child(2)')||document.querySelector(sel);if(!td)return 0;['mousedown','mouseup','click'].forEach(t=>td.dispatchEvent(new MouseEvent(t,{bubbles:true,cancelable:true,ctrlKey:ctrl,button:0,view:window})));return 1})"
                        await ev(f"({CK})('[data-f9r=\"r0\"]',false)"); await pg.wait_for_timeout(300)
                        if s0['rows'] > 1:
                            await ev(f"({CK})('[data-f9r=\"r1\"]',true)"); await pg.wait_for_timeout(300)
                        await esc()
                    await ev(f"""(()=>{{const e=(mdiWindows.get({json.dumps(key)})||{{}}).el;const s=e&&e.querySelector('[data-f9sc]');if(s)s.scrollTop=120;return 1}})()"""); await pg.wait_for_timeout(250)
                    a1 = json.loads(await st(key)); rec['A_set'] = a1
                    rec['opened_by_click'] = [k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k != key]
                    # any window opened by the clicks (e.g. a record editor) stays open: note it, close it after
                    await close(key); k2 = await opn(tab, grp, ix); a2 = json.loads(await st(k2 or key)); rec['A_reopen'] = a2
                    # ---- cycle B: search + filters
                    for i, v in enumerate(a2['filters']):
                        opts = a2['filterOpts'][i]; alt = next((o for o in opts if o != v), None)
                        if alt is not None: await pick(k2, i, alt)
                    for i in range(len(a2['search'])): await fill(k2, i, '0')
                    b1 = json.loads(await st(k2)); rec['B_set'] = b1
                    await close(k2); k3 = await opn(tab, grp, ix); b2 = json.loads(await st(k3)); rec['B_reopen'] = b2
                    # ---- cycle M: minimize keeps everything
                    for i in range(len(b2['search'])): await fill(k3, i, '0')
                    m1 = json.loads(await st(k3))
                    await ev(f"(()=>{{mdiMinimize({json.dumps(k3)});return 1}})()"); await pg.wait_for_timeout(300)
                    await ev(f"(()=>{{const w=mdiWindows.get({json.dumps(k3)});if(typeof mdiRestore==='function')mdiRestore({json.dumps(k3)});else if(typeof mdiFocus==='function')mdiFocus({json.dumps(k3)});return 1}})()"); await pg.wait_for_timeout(400)
                    m2 = json.loads(await st(k3)); rec['M_set'] = m1; rec['M_restored'] = m2
                    await close(k3)
                    # leftovers
                    L = []
                    if any(a2['search']) or any(b2['search']): L.append('search text kept')
                    if b2['filters'] != b2['filterDef'] and b2['filters'] != s0['filters']: L.append('filter kept ' + str(b2['filters']))
                    if (a1['hl'] or a1['selText']) and (a2['hlIdx'] != s0['hlIdx'] or (a2['selText'] and a2['selText'] != s0['selText'])): L.append(f"selection kept ({a2['hlIdx']} vs fresh {s0['hlIdx']}, '{a2['selText']}')")
                    if a1['scroll'] and a2['scroll']: L.append(f"scroll kept ({a2['scroll']})")
                    if b2['rows'] < max(s0['rows'], a2['rows']): L.append(f"list not full ({b2['rows']} of {max(s0['rows'], a2['rows'])})")
                    rec['leftover'] = L
                    rec['minimize_ok'] = m2['search'] == m1['search'] and m2['filters'] == m1['filters'] and m2['hl'] == m1['hl']
                    rec['cols_kept'] = a2['cols'] == s0['cols']
                    rec['selectable'] = bool(a1['hl'] or a1['selText'])
                except Exception as ex:
                    rec['err'] = str(ex)[:200]; await esc()
                    for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")): await ev(f"(()=>{{try{{mdiTryClose({json.dumps(k)},true)}}catch(e){{}}return 1}})()")
                RES.append(rec)
                print(tab, '|', label, '|', rec.get('key'), '|', rec.get('skip') or rec.get('err') or (rec.get('leftover'), 'min ok' if rec.get('minimize_ok') else 'MIN CHANGED', 'sel' if rec.get('selectable') else '-'), flush=True)
                for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")): await ev(f"(()=>{{try{{mdiTryClose({json.dumps(k)},true)}}catch(e){{}}return 1}})()")
        await b.close()
    json.dump(RES, open(OUT, 'w'), indent=1)
asyncio.run(main())
