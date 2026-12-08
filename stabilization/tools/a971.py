"""1.0.971 readability audit of the whole app (mock database, local test data).
Opens every ribbon window, every non-destructive toolbar pop-up inside it, and the app-level pop-ups, then measures
what is on screen with a971_measure.js. One look per run.
usage: TMS_URL=http://localhost:8765/v969.html python3 a971.py <label> <classic|mc> <light|dark> [shots 0|1]"""
import asyncio, json, os, re, sys, time
sys.path.insert(0, '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/tools')
from base import *
from aaaseed import SEED
from invmin import MK
LABEL, LOOK, THEME = sys.argv[1], sys.argv[2], sys.argv[3]; SHOTS = len(sys.argv) > 4 and sys.argv[4] == '1'
OUT = f'/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit971/{LABEL}'; os.makedirs(OUT + '/shots', exist_ok=True)
MODE = f'{LOOK}-{THEME}'; FIND = []; LOG = []
MEAS = open('/tmp/claude-0/s/154506341217/scratchpad/pcsrun/tools/a971_measure.js').read()
SKIP = re.compile(r'delete|remove|clear|erase|purge|reset|log ?out|sign ?out|close|exit|print|export|excel|download|save|import|upload|refresh|reload|restart|update|send|email|submit|approve|void|merge|archive|unlock|copy|discard|undo|redo|minimi|maximi|restore|standard size|ai\b|ask ai|scan|camera|new window|drag', re.I)
def _lin(v):
    v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
def _L(c): return 0.2126 * _lin(c[0]) + 0.7152 * _lin(c[1]) + 0.0722 * _lin(c[2])
def _cr(a, b):
    x, y = _L(a), _L(b); return (max(x, y) + 0.05) / (min(x, y) + 0.05)
def pix(im, box):
    """contrast of an icon as drawn: background = most common colour on the ring around the box; icon = the pixel
    colour most different from it among those that clearly differ (98th percentile, to ignore anti-aliasing)"""
    from collections import Counter
    x, y, w, h = box; W, H = im.size
    x0, y0, x1, y1 = max(0, x - 2), max(0, y - 2), min(W - 1, x + w + 2), min(H - 1, y + h + 2)
    if x1 <= x0 + 2 or y1 <= y0 + 2: return None
    px = im.load(); ring = [px[i, y0] for i in range(x0, x1)] + [px[i, y1] for i in range(x0, x1)] + [px[x0, j] for j in range(y0, y1)] + [px[x1, j] for j in range(y0, y1)]
    bg = Counter(ring).most_common(1)[0][0]
    cs = sorted(_cr(px[i, j], bg) for i in range(max(0, x), min(W, x + w)) for j in range(max(0, y), min(H, y + h)))
    cs = [c for c in cs if c > 1.15]
    if len(cs) < 4: return {'ratio': 1.0, 'bg': '#%02x%02x%02x' % bg}
    return {'ratio': round(cs[int(len(cs) * 0.98) - 1], 2), 'bg': '#%02x%02x%02x' % bg}
def slug(s): return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')[:60]
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await start(p, 1600, 950); await clean(pg)
        pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
        pg.on('filechooser', lambda f: None)
        await ev(SEED()); await ev(MK); await pg.wait_for_timeout(400)
        await ev("(()=>{window.print=()=>{};window.open=()=>null;return 1})()")
        await ev(f"(()=>{{try{{TMSLOOK.set('{LOOK}')}}catch(e){{}}try{{v14ApplyTheme('{THEME}',{{animate:false}})}}catch(e){{}}return 1}})()"); await pg.wait_for_timeout(700)
        await pg.add_script_tag(content=MEAS)
        async def measure(root_js, where, shot_clip=True):
            r = await ev(f"(()=>{{const r=({root_js});if(!r)return '[]';return JSON.stringify(window.__a971(r,{json.dumps(where)}))}})()")
            f = json.loads(r)
            for x in f: x['mode'] = MODE
            ic = [x for x in f if x['kind'] in ('icon', 'close') and x.get('box')]
            if ic:   # icons: judge by the pixels actually drawn (svg <use> symbols, images, gradients)
                from PIL import Image; import io
                im = Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
                for x in ic: x['pixel'] = pix(im, x['box'])
                f = [x for x in f if not (x['kind'] in ('icon', 'close') and x.get('pixel') and x['pixel']['ratio'] >= x['need'])]
            FIND.extend(f)
            if (f or os.environ.get('ALLSHOTS')) and SHOTS:
                fn = f'{OUT}/shots/{MODE}__{slug(where)}.png'
                try:
                    bb = json.loads(await ev(f"(()=>{{const r=({root_js});if(!r)return 'null';const b=r.getBoundingClientRect();return JSON.stringify([b.left,b.top,b.width,b.height])}})()"))
                    if bb and shot_clip and bb[2] > 20 and bb[3] > 20:
                        x0, y0 = max(0, bb[0]), max(0, bb[1]); await pg.screenshot(path=fn, clip={'x': x0, 'y': y0, 'width': min(bb[2], 1600 - x0), 'height': min(bb[3], 950 - y0)})
                    else: await pg.screenshot(path=fn)
                    for x in f: x['shot'] = os.path.basename(fn)
                except Exception: pass
            return f
        async def overlays():
            return set(json.loads(await ev("""(()=>{const o=[];document.querySelectorAll('body *').forEach((e,i)=>{const s=getComputedStyle(e);if((s.position==='fixed'||s.position==='absolute')&&e.offsetWidth*e.offsetHeight>3000&&s.display!=='none'&&s.visibility!=='hidden'&&Number(s.zIndex||0)>=5){e.dataset.a971=e.dataset.a971||('o'+Math.random().toString(36).slice(2,8));o.push(e.dataset.a971)}});return JSON.stringify(o)})()""")))
        async def esc():
            for _ in range(2):
                await pg.keyboard.press('Escape'); await pg.wait_for_timeout(120)
            await ev("""(()=>{document.querySelectorAll('#v11ConfirmShade:not([hidden]) #v11ConfirmNo,#v13NoticeOk').forEach(b=>{if(b.offsetParent)b.click()});document.querySelectorAll('.dd-x,.v963-x').forEach(b=>{if(b.offsetParent)b.click()});return 1})()""")
        # ---- main window chrome
        await measure("document.body", 'Main window (ribbon, title bar, status bar)', False)
        tabs = json.loads(await ev("JSON.stringify([...document.querySelectorAll('.express-tab')].filter(t=>t.offsetParent).map(t=>t.dataset.tab||t.getAttribute('data-tab')||t.textContent.trim().toLowerCase()))"))
        for tab in tabs:
            await ev(f"(()=>{{setRibbon('{tab}');return 1}})()"); await pg.wait_for_timeout(300)
            await measure("document.querySelector('.express-ribbon')", f'Ribbon {tab}', True)
            items = json.loads(await ev("JSON.stringify([...document.querySelectorAll('.ribbon-item')].filter(b=>b.offsetParent).map(b=>[b.dataset.group,b.dataset.index,b.textContent.trim()]))"))
            for grp, ix, label in items:
                try:
                    await ev(f"(()=>{{setRibbon('{tab}');return 1}})()"); await pg.wait_for_timeout(150)
                    before = set(json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")))
                    ov0 = await overlays()
                    await pg.click(f'.ribbon-item[data-group="{grp}"][data-index="{ix}"]', timeout=3000); await pg.wait_for_timeout(1300)
                    keys = [k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k not in before]
                    if not keys:
                        new = (await overlays()) - ov0
                        for o in new: await measure(f"document.querySelector('[data-a971=\"{o}\"]')", f'{tab} › {label} (pop-up)')
                        LOG.append([tab, label, 'no new window', len(new)]); await esc(); continue
                    key = keys[-1]; W = f"(mdiWindows.get({json.dumps(key)})||{{}}).el"
                    title = await ev(f"(()=>{{const e={W};return e?((e.querySelector('.mdi-title-text')||{{}}).textContent||'').trim():''}})()") or label
                    await measure(W, f'{title}')
                    # toolbar / header buttons that open a pop-up (non-destructive only)
                    btns = json.loads(await ev(f"""(()=>{{const e={W};if(!e)return '[]';return JSON.stringify([...e.querySelectorAll('button,[role=button]')].filter(b=>b.offsetParent&&!b.disabled&&!b.closest('table,.mdi-title-actions,tbody')).map((b,i)=>{{b.dataset.a971b='b'+i;return ['b'+i,(b.title||b.getAttribute('aria-label')||b.textContent||'').trim().slice(0,50)]}}))}})()"""))
                    for bid, bt in btns[:25]:
                        if not bt or SKIP.search(bt): continue
                        try:
                            ov0 = await overlays()
                            await ev(f"(()=>{{const b=document.querySelector('[data-a971b=\"{bid}\"]');if(b&&b.offsetParent)b.click();return 1}})()"); await pg.wait_for_timeout(550)
                            new = (await overlays()) - ov0
                            for o in list(new)[:3]: await measure(f"document.querySelector('[data-a971=\"{o}\"]')", f'{title} › {bt} (pop-up)')
                            k2 = [k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k not in before and k != key]
                            for k in k2:
                                t2 = await ev(f"(()=>{{const e=(mdiWindows.get({json.dumps(k)})||{{}}).el;return e?((e.querySelector('.mdi-title-text')||{{}}).textContent||'').trim():''}})()")
                                await measure(f"(mdiWindows.get({json.dumps(k)})||{{}}).el", f'{t2 or k} (from {title} › {bt})')
                                await ev(f"(()=>{{try{{mdiTryClose({json.dumps(k)},true)}}catch(e){{}}return 1}})()")
                            await esc()
                        except Exception as ex: LOG.append([title, bt, 'err', str(ex)[:100]])
                    await ev(f"(()=>{{try{{mdiTryClose({json.dumps(key)},true)}}catch(e){{}}return 1}})()"); await pg.wait_for_timeout(200); await esc()
                    LOG.append([tab, label, title, len(btns)])
                except Exception as ex:
                    LOG.append([tab, label, 'err', str(ex)[:160]]); await esc()
        # ---- app-level pop-ups
        POP = [('Sync details', "cloudReport()", "document.querySelector('#v955Sync .dd-box')"),
               ('Notice', "v13Notice('This is a notice message to check how it reads.','Notice')", "document.getElementById('v13Notice')"),
               ('Confirm dialog', "v11Ask('Delete this?','This is the question text of a confirm dialog.',()=>{})", "document.getElementById('v11ConfirmShade')"),
               ('Release notes', "v72Notes()", None),
               ('Work order (detail window)', "(()=>{setRibbon('fleet');if(!mdiWindows.has('workorders'))mdiOpen('workorders');const w=(db.workorders||[])[0];if(w)TMSV9.openWO(w.id);})()", None),
               ('Truck form (Lists › Trucks › Add)', "(()=>{setRibbon('lists');if(!mdiWindows.has('listtrucks'))mdiOpen('listtrucks');TMSV5.equipment('listtrucks','new')})()", None)]
        for name, js, root in POP:
            try:
                ov0 = await overlays(); k0 = set(json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")))
                await ev(f"(()=>{{try{{{js}}}catch(e){{return String(e)}}return 1}})()"); await pg.wait_for_timeout(1300)
                if root: await measure(root, name)
                for o in (await overlays()) - ov0: await measure(f"document.querySelector('[data-a971=\"{o}\"]')", name)
                for k in [k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k not in k0]:
                    await measure(f"(mdiWindows.get({json.dumps(k)})||{{}}).el", name + ' — ' + k)
                await esc()
                for k in [k for k in json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")) if k not in k0]: await ev(f"(()=>{{try{{mdiTryClose({json.dumps(k)},true)}}catch(e){{}}return 1}})()")
            except Exception as ex: LOG.append([name, 'err', str(ex)[:160]])
        # top-right buttons (settings, notifications, downloads) and the status bar
        tops = json.loads(await ev("JSON.stringify([...document.querySelectorAll('button,[role=button]')].filter(b=>{const r=b.getBoundingClientRect();return b.offsetParent&&(r.top<60&&r.left>1200||r.top>900)&&!b.closest('.mdi-child')}).map((b,i)=>{b.dataset.a971t='t'+i;return ['t'+i,(b.title||b.getAttribute('aria-label')||b.textContent||'').trim().slice(0,40)]}))"))
        for bid, bt in tops:
            if SKIP.search(bt or 'x') and not re.search(r'download', bt or '', re.I): continue
            try:
                ov0 = await overlays()
                await ev(f"(()=>{{const b=document.querySelector('[data-a971t=\"{bid}\"]');if(b)b.click();return 1}})()"); await pg.wait_for_timeout(900)
                for o in (await overlays()) - ov0: await measure(f"document.querySelector('[data-a971=\"{o}\"]')", f'Top / status bar › {bt or bid} (pop-up)')
                await esc()
            except Exception as ex: LOG.append(['top', bt, 'err', str(ex)[:100]])
        await b.close()
    json.dump({'mode': MODE, 'findings': FIND, 'log': LOG}, open(f'{OUT}/{MODE}.json', 'w'), indent=0)
    from collections import Counter
    print(MODE, len(FIND), dict(Counter(f['kind'] for f in FIND)), 'windows', len(LOG))
asyncio.run(main())
