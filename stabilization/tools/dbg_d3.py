"""Diagnose t963 D3 on Windows: why lists stay 'waiting' after the restart."""
import asyncio, json, sys
sys.argv = ['t963.py', 'dbgd3', 'NONE']
import t963 as X
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        X.seed(); A = await X.start(br, 'A', 'izzy', 'uid-a', True)
        print('before restart pending', await X.ev(A, "return [...cloud.pending.keys()].length"))
        await X.ev(A, "const o=JSON.parse(localStorage.getItem('tms_cloud_outbox_v1')||'{}');o['westmore/db:leaseInv']={company:'westmore',key:'db:leaseInv',value:null,isLock:true,del:true,u:cloud.me};localStorage.setItem('tms_cloud_outbox_v1',JSON.stringify(o));return 1")
        ctx = A.ctx; await A.pg.close(); A2 = await X.start(br, 'A', 'izzy', 'uid-a', True, ctx)
        for t in range(12):
            r = await X.ev(A2, "return {n:cloud.pending.size,fl:!!cloud._flushing,fails:cloud.fails,err:cloud.lastErr,errBy:cloud.errBy,st:(document.getElementById('cloudStat')||{}).textContent,off:cloud.offline}")
            r['keys'] = await X.ev(A2, "return [...cloud.pending.keys()].map(k=>k.split('/')[1])")
            print(t * 2.5, json.dumps(r)[:700])
            await A2.pg.wait_for_timeout(2500)
        print('errs', A2.errs[:5])
asyncio.run(main())
