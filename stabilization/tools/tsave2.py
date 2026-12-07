"""Saving reliability on the 1.0.937 storage (cloud stand-in)."""
import asyncio, json, tmulti as T
from tmulti import PC, ok, cfg, rec, R
from playwright.async_api import async_playwright
async def main():
    cfg(reset=1, delay=60, echo_delay=150, lose_next=0, fail_writes=0)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await PC('A', 'wade', 'uid-wade').start(br)
        e1 = await A.use(); await A.settle()
        # 1 close right after typing
        await A.type(' A1', delay=10); await A.ev("mdiTryClose('estimates',true)"); await A.pg.wait_for_timeout(1500)
        ok('Close right after typing: saved to the cloud', rec(e1)['e']['customer'].endswith(' A1'))
        await A.ev("mdiOpen('estimates')"); await A.pg.wait_for_timeout(1500)
        # 2 switch estimates before autosave
        await A.open(e1); await A.type(' B2', delay=10)
        e2 = await A.use(); await A.settle()
        ok('Switch to another estimate before autosave: the first is still saved', rec(e1)['e']['customer'].endswith(' B2') and rec(e2) is not None)
        # 3 server refuses: clear message, never Saved, retries
        cfg(fail_writes=1); await A.type(' D4'); await A.pg.wait_for_timeout(2500)
        st = (await A.info())['status']
        ok('Save refused by the server: clear message, never "Saved"', st.startswith('Could not save') and 'D4' not in rec(e2)['e']['customer'], st[:70])
        cfg(fail_writes=0); await A.pg.wait_for_timeout(6000); await A.settle()
        ok('…tries again and saves once possible', rec(e2)['e']['customer'].endswith(' D4') and (await A.info())['status'] == 'Saved', (await A.info())['status'])
        # 4 refresh right after typing
        await A.type(' R5', delay=10); await A.pg.reload(); await A.pg.wait_for_timeout(500)
        A = await PC('A', 'wade', 'uid-wade').start(br, A.ctx)
        await A.open(e2); await A.settle(3000)
        ok('Refresh right after typing: the change is there after reopening (and saved)', (await A.cur())['customer'].endswith(' R5') and rec(e2)['e']['customer'].endswith(' R5') and not await A.pops())
        ok('After refreshing, your own estimate opens editable at once (not "open elsewhere")', not (await A.info())['ro'])
        # 5 reset then reopen
        await A.pg.locator('.est-host .top [data-g=reset]').click(); await A.pg.wait_for_timeout(300)
        if await A.ev("!!document.querySelector('.est-host .modal.on')"): await A.pg.locator('.est-host .modal.on .pri').click()
        await A.settle(); c = (await A.cur())['customer']
        await A.open(e1); await A.open(e2)
        ok('Reset, then reopen: the reset version is what opens', (await A.cur())['customer'] == c and 'R5' not in c and rec(e2)['e']['customer'] == c, c[:30])
        # 6 delete buttons: own estimates only (Admins: all)
        await A.ev("(()=>{EST.ui.mode='preview';estMount(true);return 1})()"); await A.pg.wait_for_timeout(400)
        await A.pg.locator('.est-host [data-z=saved]').click(); await A.pg.locator('.est-host .svp [data-sv="1"]').click()
        dels = await A.ev("[...document.querySelectorAll('.est-host .svr [data-del]')].map(b=>b.dataset.del)")
        ok('Regular user: can delete their own estimates (not the shared older ones)', set(dels) == {e1, e2}, len(dels))
        await A.pg.keyboard.press('Escape')
        # 8 double click on Use This Invoice
        n1 = await A.ev("EST.ed.getState().estimates.length")
        await A.pg.locator('.est-host .top .use').dblclick(); await A.pg.wait_for_timeout(1200)
        ok('Double-click on Use This Invoice makes one estimate', await A.ev("EST.ed.getState().estimates.length") == n1 + 1)
        await A.settle()
        # 7 view only
        V = await PC('V', 'wade', 'uid-wade').start(br)
        await V.ev("(()=>{v110Mode=()=> 'view';mdiTryClose('estimates',true);return 1})()"); await V.pg.wait_for_timeout(300)
        await V.ev("mdiOpen('estimates')"); await V.pg.wait_for_selector('.est-host .top'); await V.pg.wait_for_timeout(600)
        vis = await V.ev("['.top .use','.top .addinv'].map(s=>{const e=document.querySelector('.est-host '+s);return !!e&&!!e.getClientRects().length})")
        ok('View only: no Use This Invoice / Add invoice type', vis == [False, False], vis)
        await V.open(e1); r0 = rec(e1)['m']['rev']
        ok('View only: can open a saved estimate', await V.ev("EST.ed.mode()") == 'edit')
        await V.pg.keyboard.type('zzz'); await V.pg.wait_for_timeout(2500)
        ok('View only: nothing can be changed', rec(e1)['m']['rev'] == r0 and not await V.ev("EST.ed.isDirty()"))
        async with V.pg.expect_download(timeout=60000) as d: await V.pg.locator('.est-host .top .pdfb').click()
        ok('View only: can download the PDF', (await d.value) is not None)
        await br.close()
    print('SUMMARY', sum(R.values()), '/', len(R))
asyncio.run(main())
