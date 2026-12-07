import asyncio,sys,json
from base import *
from imp import RAW
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
O='C:/Users/USER/Desktop/PCS/work/shots936/'
R={}
def ok(name,cond,extra=''):
    R[name]=bool(cond); print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(extra) if extra!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); q=ev
        await q("(()=>{const S=EST.ed.getState();S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};estAdapter().save(S);estMount(true);return 1})()"); await pg.wait_for_timeout(700)
        # --- preview: original example, nothing created
        ok('Preview shows the Reference layout original example ($8,183.94)', '8,183.94' in await q("document.querySelector('.est-host .ex-bal').innerText"))
        ok('Preview creates no estimate and no number', await q("EST.ed.getState().estimates.length")==0 and not await q("!!localStorage.getItem('estmaker-draft-westmore-izzy')"))
        await pg.mouse.move(5,5); await pg.locator(W).screenshot(path=O+'1 Preview - original example.png')
        # import an invoice type (simulated AI reply), just add it
        await pg.evaluate("r=>{window.__raw=r}",RAW); await q("(()=>{v63Fetch=async()=>({ok:true,status:200,json:async()=>({data:window.__raw})});return 1})()")
        await q("""(async()=>{const c=document.createElement('canvas');c.width=850;c.height=1100;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,850,1100);const bl=await new Promise(r=>c.toBlob(r,'image/png'));EST.ed.importFile(new File([bl],'rush.png',{type:'image/png'}));return 1})()""")
        await pg.wait_for_selector(H+' .modal.on',timeout=15000); await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' .modal.on [data-i="3"]').click(); await pg.wait_for_timeout(900)
        t=await q("document.querySelector('.est-host .ex-pg').innerText")
        ok('Imported type shows its original: issuer, number, lines', 'Rush Truck Center - Orlando' in t and 'RO-55821' in t and 'air dryer cartridge' in t)
        ok('Imported customer is not the issuer', 'Rush' not in await q("EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center').example.customer"))
        ok('Missing tax/rate stay empty (not invented)', await q("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center').example.sections.map(s=>[s.tax,s.items.map(i=>i.r??'-')]))")=='[[6.25,["-",160]],[0,[0,"-"]]]')
        ok('Printed total is checked against the lines', 'Printed total $1,027.50' in await q("document.querySelector('.est-host .pgn').innerText"))
        await pg.mouse.move(5,5); await pg.locator(W).screenshot(path=O+'2 Preview - imported invoice type original.png')
        # --- start an estimate on the Reference layout
        await q("(()=>{EST.ui.type='reference';EST.ui.mode='preview';estMount(true);return 1})()"); await pg.wait_for_timeout(300)
        await pg.locator(H+' .top .use').click(); await pg.wait_for_timeout(700)
        e0=await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return {n:e.number,off:e.off,due:e.due,terms:e.terms,x:e.xmeta,meta:[...document.querySelectorAll('.est-host .ex-rt p')].map(p=>p.textContent),thx:document.querySelector('.est-host .ex-thx').textContent}})()")
        ok('New estimate has no payment due / invoiced / work-complete text', e0['off']==['due'] and e0['due']=='' and not any('Due' in m or 'Invoiced' in m for m in e0['meta']) and 'complete' not in e0['thx'], e0['meta'])
        # put lines on it (other saved estimates and a price list give it price history)
        await q(r"""(()=>{const S=EST.ed.getState(),C=EstimateCore,U=C.uid,e=S.estimates.find(x=>x.id===S.current),k=C.sampleEstimate();
          e.customer=k.customer;e.vehTitle=k.vehTitle;e.vehDetail=k.vehDetail;e.comTitle=k.comTitle;e.comments=k.comments;e.sections=k.sections;e.sections[0].items.push({id:U(),t:'Part',d:'brake chamber 30/30',p:89.5,q:2});
          const mk=(num,date,kind,items)=>({id:U(),v3:1,kind,number:num,date,templateId:'reference',co:{},off:[],xmeta:[],terms:'',due:'',meta:[],customer:'Test customer',vehTitle:'',vehDetail:'',comTitle:'',comments:'',sections:[{id:U(),title:'Brakes',tax:6.25,items}],shop:0,epa:0,paid:0});
          S.estimates.push(mk('24301','2026-09-14','Estimate',[{id:U(),t:'Part',d:'brake chamber 30/30',p:82,q:2}]),mk('24330','2026-11-02','Invoice',[{id:U(),t:'Part',d:'Brake  Chamber 30/30',p:94.75,q:1}]),mk('24333','2026-11-20','Estimate',[{id:U(),t:'Part',d:'brake chamber 30/24',p:70,q:1}]));
          S.priceList.push({d:'brake chamber 30/30',p:79.99,date:'2026-08-01',vendor:'FleetPride'});
          estAdapter().save(S);Object.keys(localStorage).filter(k=>k.startsWith('estmaker-draft-')).forEach(k=>localStorage.removeItem(k));EST.ui.mode='edit';estMount(true);return 1})()"""); await pg.wait_for_timeout(1100)
        await q("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','cus','veh','inv','com'].forEach(k=>o(k).open=false);document.querySelector('.est-host .ed').scrollTop=0;return 1})()")
        ok('Existing items start folded', await q("document.querySelectorAll('.est-host .it.icol').length")>=20)
        await pg.mouse.move(5,5); await pg.wait_for_timeout(200); await pg.locator(W).screenshot(path=O+'3 Edit - folded items.png')
        # expand one, fold state kept after moving an item
        await pg.locator(H+' .rep').first.locator('.itc').nth(4).click(); await pg.wait_for_timeout(300)
        lab_id=await q("document.querySelector('.est-host .rep .it:nth-child(5)').dataset.id")
        await pg.locator(H+' .rep').first.locator('.it').nth(0).locator('.itc .imenu').click(); await pg.wait_for_timeout(150); await pg.locator(H+' .amenu [data-a=idn]').click(); await pg.wait_for_timeout(400)
        ok('Open/folded state kept after moving items', await q(f"!document.querySelector('.est-host .it[data-id=\"{lab_id}\"]').classList.contains('icol')"))
        await pg.mouse.move(5,5); await pg.locator(W).screenshot(path=O+'4 Edit - one item open.png')
        # collapse all / expand all
        await pg.locator(H+' .rep').first.locator('[data-a=iall][data-v="1"]').click(); await pg.wait_for_timeout(300)
        ok('Expand all opens every item in the repair', await q("document.querySelectorAll('.est-host .rep:first-child .it.icol').length")==0)
        await pg.locator(H+' .rep').first.locator('[data-a=iall][data-v="0"]').click(); await pg.wait_for_timeout(300)
        ok('Collapse all folds every item in the repair', await q("document.querySelectorAll('.est-host .rep:first-child .it:not(.icol)').length")==0)
        # add item: opens + focus in description
        await pg.locator(H+' .rep').first.locator('.addit').click(); await pg.wait_for_timeout(150); await pg.locator(H+' .rep').first.locator('[data-a=add][data-t=Part]').click(); await pg.wait_for_timeout(400)
        ok('New item opens with the cursor in its description', await q("document.activeElement.classList.contains('dsc') && !document.activeElement.closest('.it').classList.contains('icol')"))
        await pg.keyboard.type('air brake hose 1/2 in'); await pg.keyboard.press('Tab'); await pg.keyboard.type('46')
        ok('Typing in a money box is not interrupted', await q("document.activeElement.value")=='46')
        await pg.keyboard.press('Tab'); await pg.wait_for_timeout(100)
        ok('Money box shows 2 decimals after leaving it', await q("[...document.querySelectorAll('.est-host .rep:first-child .it')].pop().querySelector('[data-money]').value")=='46.00')
        # price history
        await q("(()=>{const b=[...document.querySelectorAll('.est-host .phl')].find(x=>!x.hidden);return b?b.id:''})()")
        await q("(()=>{const it=[...document.querySelectorAll('.est-host .it')].find(x=>x.querySelector('.cd')&&/brake chamber 30\\/30/.test(x.querySelector('.cd').textContent));it.querySelector('.itc').click();return 1})()"); await pg.wait_for_timeout(300)
        await q("(()=>{const b=[...document.querySelectorAll('.est-host .phl')].find(x=>!x.hidden);const ed=document.querySelector('.est-host .ed');ed.scrollTop+=b.getBoundingClientRect().top-ed.getBoundingClientRect().top-120;return 1})()"); await pg.wait_for_timeout(200)
        await pg.locator(H+' .phl:not([hidden])').first.click(); await pg.wait_for_timeout(300)
        pop=await q("document.querySelector('.est-host .phpop').innerText")
        ok('Price history: 3 records (estimate, invoice, price list); not the open estimate, not the 30/24 part', 'Records\n3' in pop.replace('\t','\n') or 'Records 3' in pop.replace('\n',' '), pop.replace('\n',' | ')[:400])
        ok('Price history says Last recorded price and shows sources', 'Last recorded price' in pop and 'Price list' in pop and 'Invoice' in pop and 'FleetPride' in pop and '30/24' not in pop)
        await pg.mouse.move(700,100); await pg.locator(W).screenshot(path=O+'5 Price history with sources.png')
        await pg.locator(H+' .phpop [data-p=x]').click()
        # deleting an estimate removes its prices from the history
        await q("(()=>{const S=EST.ed.getState();S.estimates=S.estimates.filter(e=>e.number!=='24330');return 1})()")
        await q("(async()=>{const S=EST.ed.getState();await estAdapter().save(S);Object.keys(localStorage).filter(k=>k.startsWith('estmaker-draft-')).forEach(k=>localStorage.removeItem(k));estMount(true);return 1})()"); await pg.wait_for_timeout(900)
        await q("(()=>{const it=[...document.querySelectorAll('.est-host .it')].find(x=>x.querySelector('.cd')&&/brake chamber 30\\/30/.test(x.querySelector('.cd').textContent));if(it.classList.contains('icol'))it.querySelector('.itc').click();const b=it.querySelector('.phl');b.click();return 1})()"); await pg.wait_for_timeout(300)
        pop2=await q("document.querySelector('.est-host .phpop').innerText")
        ok('Deleted estimate no longer counted in price history', 'Records 2' in pop2.replace('\n',' ') and '24330' not in pop2)
        await q("document.querySelector('.est-host .phpop [data-p=x]').click()")
        # tooltips on every icon-only button
        miss=await q("[...document.querySelectorAll('.est-host button,.est-host [role=button],.est-host .hlp')].filter(b=>b.getClientRects().length&&!b.textContent.trim()&&!b.title&&!b.getAttribute('aria-label')).map(b=>b.outerHTML.slice(0,80))")
        ok('Every icon-only button has a tooltip (edit mode)', not miss, miss)
        # status only in the bottom bar while editing
        ok('Saving status only in the bottom bar', await q("getComputedStyle(document.querySelector('.est-host .top .status')).display")=='none' and await q("document.querySelector('.est-host .sbs').textContent")!='')
        # autosave + reset
        await pg.wait_for_timeout(1500)
        ok('Autosave writes to the app data', await q("(()=>{const S=EST.ed.getState(),e=(ESTB.lget('est:'+S.current)||{}).e;return !!e&&e.sections[0].items.some(i=>i.d==='air brake hose 1/2 in')})()"), await q("document.querySelector('.est-host .sbs').textContent"))
        # template protection: move a page part + change a colour on this estimate only
        await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current),t=S.templates.find(x=>x.id===e.templateId);t.layout={rt:{x:-40,y:20,s:1.2}};t.theme.accent='#aa0000';EST.ed.render();return t.hidden})()")
        await pg.locator(H+' .top [data-g=reset]').click(); await pg.wait_for_timeout(200); await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(600)
        rs=await q("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current),t=S.templates.find(x=>x.id===e.templateId);return {items:e.sections.length,layout:JSON.stringify(t.layout),accent:t.theme.accent}})()")
        ok('Reset puts the estimate back (lines, positions, colours)', rs['items']==0 and rs['layout']=='{}' and rs['accent']!='#aa0000', rs)
        await pg.locator(H+' .top [data-g=back]').click(); await pg.wait_for_timeout(500)
        ref=await q("(()=>{const t=EST.ed.getState().templates.find(x=>x.id==='reference');return {total:document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' '),layout:JSON.stringify(t.layout||{}),accent:t.theme.accent,pages:document.querySelectorAll('.est-host .ex-pg').length}})()")
        ok('Reference layout and its $8,183.94 example are unchanged', '8,183.94' in ref['total'] and ref['layout']=='{}' and ref['accent']!='#aa0000', ref)
        miss=await q("[...document.querySelectorAll('.est-host button,.est-host .hlp')].filter(b=>b.getClientRects().length&&!b.textContent.trim()&&!b.title&&!b.getAttribute('aria-label')).map(b=>b.outerHTML.slice(0,80))")
        ok('Every icon-only button has a tooltip (preview)', not miss, miss)
        # dark mode, edit
        await q("(()=>{const S=EST.ed.getState();S.current=S.estimates.find(e=>e.number==='24301').id;return 1})()")
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(200); await pg.locator(H+' .svr[data-open]').filter(has_text='24301').click(); await pg.wait_for_timeout(600); await pg.locator(H+' .top .use').click(); await pg.wait_for_timeout(600)
        await q("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(300); await pg.mouse.move(5,5)
        await q("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','com'].forEach(k=>o(k).open=false);o('inv').open=true;return 1})()"); await pg.wait_for_timeout(400)
        await pg.locator(W).screenshot(path=O+'6 Dark mode.png')
        await q("document.body.classList.remove('v14-dark')")
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
    # smaller window
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1100,700)
        await openEst(pg,ev)
        await seed(pg,ev)
        await ev("(()=>{const o=k=>document.querySelector('.est-host details[data-p='+k+']');['co','cus','veh','inv','com'].forEach(k=>o(k).open=false);return 1})()"); await pg.wait_for_timeout(200)
        sz=await ev("(()=>{const r=document.querySelector('.mdi-child[data-mdi-key=estimates]').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),Math.round(document.querySelector('.est-host .edc').getBoundingClientRect().width)]})()")
        over=await ev("[...document.querySelectorAll('.est-host .top > *')].filter(x=>x.getClientRects().length).some(x=>x.getBoundingClientRect().right>document.querySelector('.est-host .top').getBoundingClientRect().right+1)")
        ok('Small window: toolbar fits, panel at minimum or more', not over and sz[2]>=300, sz)
        await pg.mouse.move(5,5); await pg.locator('.mdi-child[data-mdi-key=estimates]').screenshot(path=O+'7 Small window.png')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
    print('\nSUMMARY', sum(R.values()),'/',len(R),'passed')
asyncio.run(main())
