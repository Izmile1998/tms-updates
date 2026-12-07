"""Which way of calling CDP Storage.overrideQuotaForOrigin takes effect in this Chrome?"""
import asyncio, tempfile
from playwright.async_api import async_playwright
CH = 'C:/Program Files/Google/Chrome/Application/chrome.exe'; O = 'http://localhost:8765'
EST = "async()=>{const e=await navigator.storage.estimate();let put='ok';try{const db=await new Promise((r,j)=>{const q=indexedDB.open('qp',1);q.onupgradeneeded=()=>q.result.createObjectStore('s');q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error);});await new Promise((r,j)=>{const t=db.transaction('s','readwrite');t.objectStore('s').put('x'.repeat(1000000),'k');t.oncomplete=r;t.onerror=()=>j(t.error);t.onabort=()=>j(t.error);});}catch(x){put=String(x&&x.name);}return {quota:e.quota,put};}"
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=CH, headless=True)
        for how in ('page', 'browser'):
            ctx = await br.new_context(); pg = await ctx.new_page(); await pg.goto(O + '/seed.html')
            s = await (ctx.new_cdp_session(pg) if how == 'page' else br.new_browser_cdp_session())
            try: await s.send('Storage.overrideQuotaForOrigin', {'origin': O, 'quotaSize': 300000}); r = 'sent'
            except Exception as e: r = str(e)[:120]
            print('context', how, r, await pg.evaluate(EST)); await ctx.close()
        await br.close()
        ctx = await p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=CH, headless=True)
        pg = await ctx.new_page(); await pg.goto(O + '/seed.html'); s = await ctx.new_cdp_session(pg)
        await s.send('Storage.overrideQuotaForOrigin', {'origin': O, 'quotaSize': 300000})
        print('persistent', await pg.evaluate(EST)); await ctx.close()
asyncio.run(main())
