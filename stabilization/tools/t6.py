import asyncio,sys
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        q=lambda c:ev(c)
        # pure kit sample through the editor
        await q(r"""(async()=>{const S=EST.ed.getState();const e=EstimateCore.sampleEstimate();e.templateId='reference';S.estimates.push(e);S.current=e.id;await estAdapter().save(S);localStorage.setItem(estCurKey(),e.id);EST.ui.mode='edit';estMount(true);return 1})()""")
        await pg.wait_for_timeout(900)
        print('sample grand',await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return EstimateCore.totals(e,S.settings).grand})()"),'| bar',await q("document.querySelector('.est-host .sbt').textContent"),'| page',await q("[...document.querySelectorAll('.est-host .ex-ln.g span')].pop().textContent"),'|',await q("document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' ')"))
        print('templates',await q("EST.ed.getState().templates.map(t=>t.id+(t.hidden?'(hidden)':'')).join(',')"))
        # typing does not rebuild
        await q("window.__el=document.querySelector('.est-host .it .dsc');1")
        await pg.locator(H+' .it .dsc').first.click(); await pg.keyboard.type(' x'); await pg.wait_for_timeout(400)
        print('same element after typing',await q("window.__el===document.querySelector('.est-host .it .dsc')"),await q("window.__el.value"))
        # invoice kind
        await q("document.querySelector('.est-host details[data-p=inv]').open=true")
        await pg.locator(H+' [data-a=kind][data-v=Invoice]').click(); await pg.wait_for_timeout(500)
        print('invoice page:',await q("document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' ')"),'|',await q("document.querySelector('.est-host .ex-thx').textContent.slice(0,40)"),'|',await q("document.querySelector('.est-host .ex-rt h2').textContent"))
        await pg.locator(H+' [data-a=kind][data-v=Estimate]').click(); await pg.wait_for_timeout(500)
        print('estimate page:',await q("document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' ')"),'|',await q("document.querySelector('.est-host .ex-thx').textContent.slice(0,40)"))
        # remove customer field -> page omits it
        await q("document.querySelector('.est-host details[data-p=cus]').open=true")
        await pg.locator(H+' .fl[data-f=customer] [data-a=off]').click(); await pg.wait_for_timeout(600)
        print('customer on page',await q("document.querySelector('.est-host .ex-pty').innerText.includes('Mobile')"),'add link',await q("!!document.querySelector('.est-host details[data-p=cus] [data-a=on][data-fk=customer]')"))
        await q("document.querySelector('.est-host details[data-p=cus] [data-a=on][data-fk=customer]').click()"); await pg.wait_for_timeout(600)
        print('customer back',await q("document.querySelector('.est-host .ex-pty').innerText.includes('Mobile')"))
        await pg.wait_for_timeout(1500)
        print('saved to db',await q("(()=>{const e=db.estList.find(x=>x.number==='24364');return [!!e,e&&e.kind,e&&e.sections[0].items[0].d]})()"),await q("document.querySelector('.est-host .status').textContent"))
        # reset
        await pg.locator(H+' .top [data-g=reset]').click(); await pg.wait_for_timeout(200)
        await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(600)
        print('after reset',await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return [e.sections[0].items[0].d,EstimateCore.totals(e,S.settings).grand]})()"))
        # reopen window: panel width + mode kept
        await q("localStorage.setItem('estmaker-panel-w','520')")
        await q("mdiTryClose('estimates',true)"); await pg.wait_for_timeout(300); await q("mdiOpen('estimates')"); await pg.wait_for_timeout(1200)
        print('reopen mode',await q("EST.ed.mode()"),'width',await q("Math.round(document.querySelector('.est-host .edc').getBoundingClientRect().width)"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
