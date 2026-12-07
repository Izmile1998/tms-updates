"""Stage E: printing is the same in Classic and Modern Compact. For each main window, the window's own Print button is
pressed in each look; what would go to the printer is captured and rendered as print (A: generated print documents
rendered with print media; B: in-page printing = the app page rendered with print media). Pixels must be identical.
usage: TMS_URL=... python3 tEprint.py <label>"""
import asyncio, json, sys, os, hashlib
from playwright.async_api import async_playwright
from apop import boot, openm, closeall
LABEL = sys.argv[1]; D = f'C:/Users/USER/Desktop/PCS/up/evidence/shotsE/print_{LABEL}'; os.makedirs(D, exist_ok=True)
OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tEprint_{LABEL}.json'
WINS = [('fleet', 'workorders'), ('fleet', 'trucks'), ('fleet', 'leaseinv'), ('fleet', 'estimates'), ('fleet', 'aaarep'), ('fleet', 'maintreports'), ('hr', 'hr'), ('fleet', 'chains'), ('fleet', 'fuelpurchases'), ('safety', 'safety'), ('lists', 'customerslist'), ('accounting', 'accounting')]
HOOK = """(()=>{window.__pd=[];window.__pm=0;if(!window.__hooked){window.__hooked=1;const o=window.v53Show;window.v53Show=function(doc){window.__pd.push(doc);};
 window.print=function(){window.__pm++;window.dispatchEvent(new Event('beforeprint'));};const ow=document.write;const OI=HTMLIFrameElement.prototype;
 const cw=Object.getOwnPropertyDescriptor(OI,'contentDocument');Object.defineProperty(OI,'contentDocument',{get(){const d=cw.get.call(this);if(d&&!d.__h){d.__h=1;const w=d.write.bind(d);d.write=s=>{window.__pd.push(String(s));return w(s)};}return d;}});}return 1})()"""
PRESS = """(()=>{const w=mdiWindows.get('%s');if(!w)return 'no window';const b=[...w.el.querySelectorAll('button,[role=button],.dept-button,.v27-ibtn,.v30-cbi,a')].filter(e=>e.offsetParent&&/print/i.test((e.title||'')+' '+(e.getAttribute('aria-label')||'')+' '+(e.dataset.act||'')+' '+(e.textContent||'').trim().slice(0,20)))[0];
 if(!b){window.print();return 'Ctrl+P (window has no Print button)';}b.click();return (b.title||b.getAttribute('aria-label')||b.textContent||'').trim().slice(0,30)})()"""
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p, 1600, 950)
        res = {}
        for look in ('classic', 'mc'):
            await ev(f"(()=>{{TMSLOOK.set('{look}');return 1}})()"); await pg.wait_for_timeout(500)
            for tab, k in WINS:
                await closeall(pg, ev); await ev(HOOK)
                await openm(pg, ev, tab, k, 1450, 760, 40, 150); await pg.wait_for_timeout(900)
                if k == 'workorders': await ev("(()=>{v8WOFilter='All';module='workorders';render();return 1})()"); await pg.wait_for_timeout(500)
                if k == 'leaseinv': await ev("(()=>{try{LI.lessor='Penske';LI.set('lessor','Penske');}catch(e){}return 1})()"); await pg.wait_for_timeout(600)
                btn = await ev(PRESS % k); await pg.wait_for_timeout(1500)
                docs = json.loads(await ev("JSON.stringify(window.__pd)")); pm = await ev("window.__pm")
                r = {'button': btn, 'print_documents': len(docs), 'in_page_print_calls': pm, 'shots': []}
                for i, d in enumerate(docs[:2]):
                    q = await b.new_page(viewport={'width': 900, 'height': 1100}); await q.set_content(d, wait_until='load'); await q.emulate_media(media='print'); await q.wait_for_timeout(400)
                    f = f'{D}/{look}_{k}_doc{i}.png'; await q.screenshot(path=f, full_page=True); await q.close(); r['shots'].append(f)
                if pm:
                    await ev(r"(()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode()))if(/\d{1,2}:\d{2}:\d{2}\s?[AP]M/.test(n.nodeValue))n.nodeValue=n.nodeValue.replace(/\d{1,2}:\d{2}:\d{2}\s?[AP]M/g,'00:00:00 AM');return 1})()")  # the printed clock time
                    await pg.emulate_media(media='print'); await pg.wait_for_timeout(500)
                    f = f'{D}/{look}_{k}_page.png'; await pg.screenshot(path=f, full_page=True); r['shots'].append(f)
                    await pg.emulate_media(media='screen'); await ev("(()=>{window.dispatchEvent(new Event('afterprint'));return 1})()"); await pg.wait_for_timeout(300)
                r['classes_after_print'] = await ev("['v967-mc','v811-compact'].filter(c=>document.documentElement.classList.contains(c)).join(' ')")
                await pg.keyboard.press('Escape'); await ev("(()=>{document.querySelectorAll('#v53Ov,.v53-ov,[id^=v53]').forEach(e=>{try{e.remove()}catch(x){}});return 1})()")
                res.setdefault(k, {})[look] = r; print(look, k, btn, len(docs), pm, flush=True)
        out = []
        for k, v in res.items():
            c, m = v['classic'], v['mc']
            hc = [hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16] for f in c['shots']]; hm = [hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16] for f in m['shots']]
            printed = bool(c['shots'])
            out.append({'window': k, 'print_button': c['button'], 'kind': ('print document' if c['print_documents'] else 'in-page print' if c['in_page_print_calls'] else 'nothing printed'),
                        'classic_hashes': hc, 'modern_compact_hashes': hm, 'classes_after_print': {'classic': c.get('classes_after_print'), 'modern_compact': m.get('classes_after_print')},
                        'note': ('Prints a PDF made from the data with jsPDF (no page styles, so the look cannot change it); jsPDF is not loaded in this offline test copy' if k == 'aaarep' and not printed else ''),
                        'result': ('PASS' if printed and hc == hm and c['button'] == m['button'] and (m.get('classes_after_print') in (None, 'v967-mc v811-compact')) and not c.get('classes_after_print') else 'NOT TESTED' if not printed and not m['shots'] else 'FAIL')})
        out.append({'window': '_errors', 'errors': [e for e in errs if 'ERR_FAILED' not in e and '404' not in e][-6:]})
        json.dump(out, open(OUT, 'w'), indent=1)
        for o in out: print(json.dumps(o)[:220])
        await b.close()
asyncio.run(main())
