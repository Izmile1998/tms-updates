"""Stage E: screenshots of the main windows in a given look. usage: TMS_URL=... python3 tEshots.py <label> <look: classic|mc> [dark]"""
import asyncio, json, sys, os
from playwright.async_api import async_playwright
from apop import boot, openm, closeall
LABEL, LOOK = sys.argv[1], sys.argv[2]; DARK = len(sys.argv) > 3 and sys.argv[3] == 'dark'
D = f'C:/Users/USER/Desktop/PCS/up/evidence/shotsE/{LABEL}'; os.makedirs(D, exist_ok=True)
WINS = [('fleet', 'workorders'), ('fleet', 'trucks'), ('fleet', 'leaseinv'), ('fleet', 'estimates'), ('fleet', 'aaarep'), ('fleet', 'maintreports'), ('hr', 'hr'), ('fleet', 'chains'), ('fleet', 'fuelpurchases'), ('safety', 'safety'), ('lists', 'customerslist'), ('accounting', 'accounting')]
async def main():
    async with async_playwright() as p:
        b, pg, ev, errs = await boot(p, 1600, 950)
        await ev(f"(()=>{{try{{if(window.TMSLOOK)TMSLOOK.set('{LOOK}');}}catch(e){{}}return document.documentElement.className}})()")
        if DARK: await ev("(()=>{try{v14ApplyTheme('dark',{animate:false})}catch(e){}return 1})()")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=f'{D}/00_home.png')
        out = {}
        for tab, k in WINS:
            await closeall(pg, ev)
            await openm(pg, ev, tab, k, 1450, 760, 40, 150); await pg.wait_for_timeout(900)
            if k == 'workorders':
                await ev("(()=>{v8WOFilter='All';module='workorders';render();return 1})()"); await pg.wait_for_timeout(500)
            if k == 'leaseinv':
                await ev("(()=>{try{LI.lessor='Penske';LI.set('lessor','Penske');}catch(e){}return 1})()"); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'{D}/{k}.png')
            await pg.locator(f'.mdi-child[data-mdi-key="{k}"]').screenshot(path=f'{D}/win_{k}.png')
            # possible layout breakage: elements whose content no longer fits (clipped) inside the window
            out[k] = json.loads(await ev(f"""JSON.stringify((()=>{{const w=mdiWindows.get('{k}');if(!w)return {{open:false}};const r=w.el.getBoundingClientRect();
              const clipped=[...w.el.querySelectorAll('button,.dept-button,label,th,.v811-seg,.dept-searchbar,.dept-toolbar,select,input[type=text],input:not([type])')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX!=='auto'&&getComputedStyle(e).overflowX!=='scroll').map(e=>(e.className||e.tagName)+':'+(e.textContent||e.value||'').trim().slice(0,30));
              const outside=[...w.el.querySelectorAll('button,.dept-button,input,select')].filter(e=>{{if(!e.offsetParent)return false;const b=e.getBoundingClientRect();return b.width>0&&(b.right>r.right+1||b.left<r.left-1)}}).length;
              return {{open:true,w:Math.round(r.width),h:Math.round(r.height),clipped:clipped.slice(0,12),n_clipped:clipped.length,controls_outside_window:outside,html_class:document.documentElement.className}}}})())"""))
        await closeall(pg, ev)
        await ev("(()=>{const g=document.getElementById('v60Gear');if(g)g.click();return 1})()"); await pg.wait_for_timeout(700)
        await pg.screenshot(path=f'{D}/zz_settings_panel.png')
        out['_errors'] = [e for e in errs if 'ERR_FAILED' not in e and '404' not in e][-8:]
        json.dump(out, open(f'{D}/layout.json', 'w'), indent=1); print(json.dumps({k: (v.get('n_clipped'), v.get('controls_outside_window')) for k, v in out.items() if not k.startswith('_')}), out['_errors'])
        await b.close()
asyncio.run(main())
