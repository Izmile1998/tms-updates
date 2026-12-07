"""Stage E: Modern Compact side effects. usage: TMS_URL=... python3 tEmisc.py <label>"""
import asyncio, json, sys, hashlib
from playwright.async_api import async_playwright
from apop import boot, openm, closeall
LABEL = sys.argv[1]; OUT = f'C:/Users/USER/Desktop/PCS/up/evidence/tEmisc_{LABEL}.json'; RES = []
def rec(i, name, expected, actual, ok):
    RES.append({'id': i, 'test': name, 'expected': expected, 'actual': actual, 'result': 'PASS' if ok else 'FAIL'})
    print(i, 'PASS' if ok else 'FAIL', name, '|', json.dumps(actual)[:300], flush=True); json.dump(RES, open(OUT, 'w'), indent=1)
STATE = """JSON.stringify({html:[...document.documentElement.classList].sort(),body:[...document.body.classList].sort(),
 egg:(()=>{try{return V122.getMode()}catch(e){return 'n/a'}})(),canvases:document.querySelectorAll('canvas').length,
 anim:document.getAnimations().length,look:TMSLOOK.get(),
 theme:(()=>{try{return JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.startsWith('tmsThemeV811'))||'null'))}catch(e){return null}})()})"""
CS = """JSON.stringify((()=>{const out=[];const e=mdiWindows.get('trucks').el;[e,...e.querySelectorAll('*')].forEach(n=>{const c=getComputedStyle(n);out.push([n.tagName,c.width,c.height,c.top,c.left,c.padding,c.borderRadius,c.boxShadow,c.backgroundColor,c.borderColor,c.font].join('|'))});return out})())"""
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p, 1600, 950)
        st = lambda: ev(STATE)
        async def shot(k):
            await pg.wait_for_timeout(700); return hashlib.sha256(await pg.locator(f'.mdi-child[data-mdi-key="{k}"]').screenshot()).hexdigest()[:16]
        if await ev("!!window.TMSLOOK"):   # builds before 1.0.967 have no Look setting: only M7 runs there
            await openm(pg, ev, 'fleet', 'trucks', 1450, 600, 40, 150); await pg.wait_for_timeout(900)
            await ev("(()=>{TMSLOOK.set('classic');return 1})()"); await pg.wait_for_timeout(600)  # saves the (default) settings so they can be compared
            s0 = json.loads(await st()); h0 = await shot('trucks'); h0b = await shot('trucks'); cs0 = await ev(CS)
            await ev("(()=>{TMSLOOK.set('mc');return 1})()"); await pg.wait_for_timeout(800); s1 = json.loads(await st())
            addh = sorted(set(s1['html']) - set(s0['html'])); remh = sorted(set(s0['html']) - set(s1['html']))
            rec('M1', 'Turning Modern Compact on changes only the look classes on the page', 'adds v967-mc and v811-compact; nothing removed; body classes unchanged',
                {'added': addh, 'removed': remh, 'body_before': s0['body'], 'body_after': s1['body']}, addh == ['v811-compact', 'v967-mc'] and not remh and s0['body'] == s1['body'])
            t0, t1 = s0['theme'] or {}, s1['theme'] or {}
            diff = sorted(k for k in set(t0) | set(t1) if t0.get(k) != t1.get(k))
            rec('M2', 'Saved theme settings: only "look" changes', 'look', {'changed_settings': diff, 'compact_setting': t1.get('compact')}, diff == ['look'] and t1.get('compact') is False)
            rec('M3', 'No effects or seasonal modes switched on (Atmosphere effect, canvases, running animations)', 'same as before',
                {'egg_before': s0['egg'], 'egg_after': s1['egg'], 'canvases': [s0['canvases'], s1['canvases']], 'animations': [s0['anim'], s1['anim']]},
                s0['egg'] == s1['egg'] and s0['canvases'] == s1['canvases'] and s1['anim'] <= s0['anim'])
            hm = await shot('trucks')
            await ev("(()=>{TMSLOOK.set('classic');return 1})()"); await pg.wait_for_timeout(2500); s2 = json.loads(await st()); h2raw = await shot('trucks'); cs2 = await ev(CS)
            await ev("(()=>{const e=mdiWindows.get('trucks').el;e.style.display='none';e.offsetHeight;e.style.display='';return 1})()")  # repaint (see note)
            h2 = await shot('trucks')
            rec('M4', 'Back to Classic in the same session', 'page classes, the computed style of every element of the Trucks window, and its pixels exactly as before',
                {'classes_same': s2['html'] == s0['html'], 'computed_styles_same': cs2 == cs0, 'elements': len(json.loads(cs0)),
                 'pixels_classic_classic_mc_classic': [h0, h0b, hm, h2], 'pixels_before_repaint': h2raw,
                 'note': 'Right after switching back, Chromium can keep its cached drawing of the two right-hand rounded corners (a few anti-aliased pixels, a few colour levels); the existing Compact density switch does the same. The next repaint (any redraw of the window) gives identical pixels.'},
                s2['html'] == s0['html'] and cs2 == cs0 and h2 == h0 and hm != h0)
            await ev("(()=>{TMSLOOK.set('mc');return 1})()"); await pg.wait_for_timeout(500)
            await ev("(()=>{document.getElementById('v60Gear').click();return 1})()"); await pg.wait_for_timeout(600)
            await pg.locator('.v811-seg[data-g="design"] button[data-v="minimal"]').first.click(); await pg.wait_for_timeout(900)
            s3 = json.loads(await st()); seg = await ev("document.querySelectorAll('.v811-seg[data-g=\"look\"]').length")
            rec('M5', 'Minimal design with Look = Modern Compact saved', 'Minimal is not affected (no Modern Compact classes; Look control only shown for Classic)',
                {'html': s3['html'], 'look': s3['look'], 'look_control_shown': seg}, 'v967-mc' not in s3['html'] and 'v811-compact' not in s3['html'] and s3['look'] == 'classic' and seg == 0)
            await pg.locator('.v811-seg[data-g="design"] button[data-v="classic"]').first.click(); await pg.wait_for_timeout(900)
            s4 = json.loads(await st())
            rec('M6', 'Back to the Classic design', 'Modern Compact comes back (the choice is kept)', {'look': s4['look'], 'mc': 'v967-mc' in s4['html']}, s4['look'] == 'mc' and 'v967-mc' in s4['html'])
            await pg.keyboard.press('Escape'); await closeall(pg, ev)
        await ev("(()=>{if(window.TMSLOOK)TMSLOOK.set('classic');return 1})()"); await pg.wait_for_timeout(800)
        await openm(pg, ev, 'fleet', 'trucks', 1300, 900, 60, 300); await pg.wait_for_timeout(900)   # reaches past the bottom of the desktop
        R = "JSON.stringify((()=>{const w=mdiWindows.get('trucks').el,d=mdiDesktop();return {w:w.offsetWidth,h:w.offsetHeight,top:parseFloat(w.style.top),bottom:parseFloat(w.style.top)+w.offsetHeight,desktop_h:d.clientHeight}})())"
        r0 = json.loads(await ev(R)); seq = []
        for i in range(10):
            await ev("(()=>{window.dispatchEvent(new Event('resize'));return 1})()"); await pg.wait_for_timeout(250); seq.append(json.loads(await ev(R)))
        r1 = seq[-1]; sizes = sorted({(x['w'], x['h']) for x in seq[1:]})
        rec('M7', 'A window reaching past the bottom of the desktop; 10 browser resize events', 'pulled inside the desktop once, then the same size every time',
            {'before': r0, 'after_1': seq[0], 'after_10': r1}, len(sizes) == 1 and r1['bottom'] <= r1['desktop_h'] + 2 and r1['w'] == seq[0]['w'])
        await closeall(pg, ev)
        e = [x for x in errs if 'ERR_FAILED' not in x and '404' not in x]
        rec('E', 'Page errors', 'none', e[-5:], not e)
        await b.close()
asyncio.run(main())
