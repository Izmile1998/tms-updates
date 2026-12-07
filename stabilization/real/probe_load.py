"""Time page loads of the 963/964 real copies and list slow or failed requests."""
import asyncio, time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for u in ('http://localhost:8791/v963.html', 'http://localhost:8791/index.html', 'http://localhost:8791/v963.html'):
            ctx = await br.new_context(); pg = await ctx.new_page(); reqs = {}
            pg.on('request', lambda r: reqs.__setitem__(r.url, time.time()))
            fin = []; pg.on('requestfinished', lambda r: fin.append((r.url[:90], round(time.time() - reqs.get(r.url, time.time()), 2))))
            failed = []; pg.on('requestfailed', lambda r: failed.append((r.url[:90], r.failure)))
            t = time.time()
            try: await pg.goto(u, wait_until='domcontentloaded', timeout=60000); res = round(time.time() - t, 2)
            except Exception as e: res = 'ERR ' + str(e)[:80]
            pend = [k[:90] for k in reqs if k[:90] not in [f[0] for f in fin] and k[:90] not in [f[0] for f in failed]]
            print(u, res, 'slow:', sorted(fin, key=lambda x: -x[1])[:3], 'failed:', failed[:3], 'pending:', pend[:4], flush=True)
            await ctx.close()
        await br.close()
asyncio.run(main())
