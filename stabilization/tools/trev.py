import asyncio,json,base64
from base import *
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
O='C:/Users/USER/Desktop/PCS/work/shots936/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
# what a real reading could return for the scanned invoice: page 2 (Brakes) missed, ABS labor rate not read
RAW={"templateName":"Rush Truck Center","documentTitle":"Invoice","theme":{"font":"Arimo (Arial)","headerLayout":"title-left","sectionStyle":"boxed","accent":"#7a1f1f","titleUpper":True},
 "issuer":{"name":"Rush Truck Center - Orlando","street":"8300 S Orange Blossom Trl","csz":"Orlando, FL 32809","phone":"(407) 555-0190","email":"","web":"rushtruckcenters.com"},
 "serviceLocation":"","serviceWriter":"M. Ortiz","thanks":"",
 "printedTotals":{"grand":1248.84,"tax":24.34,"balance":1248.84},
 "estimate":{"number":"RO-55821","meta":[{"l":"Invoice Date","v":"11/14/2026"},{"l":"Service Writer","v":"M. Ortiz"}],"customer":"Westmore Transportation LLC\n(407) 987-4555","vehTitle":"2021 Freightliner Cascadia","vehDetail":"VIN 3AKJHHDR5MSMA1234",
  "comTitle":"","comments":"","sections":[{"title":"Air system","tax":6.25,"subtotal":532.5,"items":[{"t":"Part","d":"air dryer cartridge","p":100,"q":2},{"t":"Labor","d":"Replace air dryer cartridge, test system","h":2,"r":160}]},
   {"title":"Diagnostics","tax":None,"subtotal":None,"items":[{"t":"Labor","d":"Diagnose ABS light, scan tool, check wheel sensors and harness","h":1.5,"r":None},{"t":"Fee","d":"Shop supplies","a":35}]}],"shop":0,"epa":0,"paid":0}}
async def main():
    import os; os.makedirs(O,exist_ok=True)
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await ev("(()=>{const S=EST.ed.getState();S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};estAdapter().save(S);estMount(true);return 1})()"); await pg.wait_for_timeout(600)
        pdf=base64.b64encode(open('C:/Users/USER/Desktop/PCS/work/inv/Rush invoice RO-55821 scanned.pdf','rb').read()).decode()
        await pg.evaluate("([r,b])=>{window.__raw=r;window.__pdf=b}",[RAW,pdf])
        await ev("(()=>{v63Fetch=async()=>({ok:true,status:200,json:async()=>({data:window.__raw})});return 1})()")
        await ev("(()=>{const bin=atob(window.__pdf),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);EST.ed.importFile(new File([u],'Rush invoice RO-55821 scanned.pdf',{type:'application/pdf'}));return 1})()")
        await pg.wait_for_selector(H+' .modal.on',timeout=30000); await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(500)
        msg=await ev("document.querySelector('.est-host .mTxt').textContent")
        ok('After reading, the user is told what needs checking', 'should be checked' in msg and '$1,248.84' in msg, msg)
        await pg.locator(H+' .modal.on [data-i="0"]').click(); await pg.wait_for_timeout(2500)
        t=await ev("(()=>{const t=EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center');return {orig:t.original&&{name:t.original.name,size:t.original.size,has:!!(t.original.data||t.original.path)},mode:EST.ed.mode()}})()")
        ok('Original upload stored unchanged with the invoice type', t['orig'] and t['orig']['size']==len(base64.b64decode(pdf)) and t['orig']['has'], t)
        ok('Review opens', t['mode']=='review')
        sumtxt=await ev("document.querySelector('.est-host .rvsum').innerText")
        ok('Review shows printed total, calculated total and difference', '$1,248.84' in sumtxt and '$567.50' in sumtxt and '−$681.34' in sumtxt, sumtxt.replace('\n',' | ')[:300])
        ok('Missing rate is identified and highlighted', 'hours but no rate' in sumtxt and await ev("document.querySelector('[data-k=\"rx.sections.1.items.0.r\"]').classList.contains('flag')"))
        ok('Original document shown next to what was read (2 pages)', await ev("document.querySelectorAll('.est-host .ex-refpg img').length")==2)
        ok('Mark as verified is disabled while there are open checks', await ev("document.querySelector('.est-host [data-g=verify]').disabled"))
        await pg.mouse.move(5,5); await pg.locator(W).screenshot(path=O+'2 Import review - original beside what was read.png')
        # the difference is NOT spread over other lines
        ok('Difference not distributed over other lines', await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center').example.sections[0].items.map(i=>[i.p,i.q,i.h,i.r]))")=='[[100,2,null,null],[null,null,2,160]]')
        # correct it from the original: the rate, the tax, then the missing Brakes repair from page 2
        await pg.locator(H+' [data-k="rx.sections.1.items.0.r"]').click(); await pg.keyboard.type('160')
        f=pg.locator(H+' [data-k="rx.sections.1.tax"]'); await f.fill(''); await f.type('0')
        await pg.locator(H+' [data-a=rxsadd]').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' [data-k="rx.sections.2.title"]').fill('Brakes'); await pg.locator(H+' [data-k="rx.sections.2.tax"]').fill('6.25')
        await pg.locator(H+' [data-k="rx.sections.2.items.0.d"]').fill('brake chamber 30/30'); await pg.locator(H+' [data-k="rx.sections.2.items.0.p"]').fill('94.75'); await pg.locator(H+' [data-k="rx.sections.2.items.0.q"]').fill('2')
        await pg.locator(H+' .rvrep').nth(2).locator('[data-a=rxadd]').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' [data-k="rx.sections.2.items.1.t"]').select_option('Labor'); await pg.wait_for_timeout(400)
        await pg.locator(H+' [data-k="rx.sections.2.items.1.d"]').fill('Replace rear brake chambers and adjust slack adjusters'); await pg.locator(H+' [data-k="rx.sections.2.items.1.r"]').fill('160'); await pg.locator(H+' [data-k="rx.sections.2.items.1.h"]').fill('1.5')
        await pg.wait_for_timeout(400)
        print('   lines now:',await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center').example.sections.map(s=>[s.title,s.tax,s.items.map(i=>[i.t,i.p,i.q,i.h,i.r,i.a])]))"))
        sumtxt=await ev("document.querySelector('.est-host .rvsum').innerText")
        ok('After correcting from the original the difference is $0.00', 'Difference\n$0.00' in sumtxt or 'Difference $0.00' in sumtxt.replace('\n',' '), sumtxt.replace('\n',' | ')[:260])
        # tick what remains (the Diagnostics repair really has no tax on the original)
        for el in await pg.locator(H+' .rvx:not(.done) [data-ack]').all():
            await el.check(); await pg.wait_for_timeout(150)
        ok('Mark as verified becomes available once everything is checked', not await ev("document.querySelector('.est-host [data-g=verify]').disabled"))
        await pg.locator(H+' [data-g=verify]').click(); await pg.wait_for_timeout(500)
        ok('Marked as verified (by whom, when)', await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center').example.verified)"))
        await pg.mouse.move(5,5); await ev("(()=>{const d=document.querySelector('.est-host .ed');d.scrollTop=0;return 1})()"); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path=O+'3 Import review - corrected and verified.png')
        orig_after=await ev("(()=>{const t=EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center');return t.original.size})()")
        ok('Original file is unchanged after corrections', orig_after==len(base64.b64decode(pdf)))
        # back to preview: Original / Reconstructed switch
        await pg.locator(H+' .top [data-g=back]').click(); await pg.wait_for_timeout(600)
        ok('Preview has Original / Reconstructed switch and Verified badge', await ev("!!document.querySelector('.est-host .pvv')&&!!document.querySelector('.est-host .rvok')"))
        await pg.locator(H+' [data-pv=rec]').click(); await pg.wait_for_timeout(500)
        rec=await ev("document.querySelector('.est-host .ex-pages').innerText")
        ok('Reconstructed: issuer, customer, vehicle, writer kept apart', 'Rush Truck Center - Orlando' in rec and 'Westmore Transportation LLC' in rec and 'Service Writer: M. Ortiz' in rec and rec.count('Westmore Transportation LLC')==1)
        ok('Reconstructed total equals the printed total', '$1,248.84' in rec)
        await pg.mouse.move(5,5); await pg.locator(W).screenshot(path=O+'4 Reconstructed preview after review.png')
        await pg.locator(H+' [data-pv=orig]').click(); await pg.wait_for_timeout(600)
        await pg.locator(W).screenshot(path=O+'5 Original document view.png')
        # older invoice type: only a picture, no lines -> Reprocess original
        jpg=base64.b64encode(open('C:/Users/USER/Desktop/PCS/work/inv/Rush invoice RO-55821 page 1 photo.jpg','rb').read()).decode()
        await pg.evaluate("j=>{window.__jpg='data:image/jpeg;base64,'+j}",jpg)
        await ev("(()=>{const S=EST.ed.getState();S.templates.push({id:'oldtype',name:'Old imported type',theme:EstimateCore.normalizeTheme({}),title:'Invoice',ref:window.__jpg});estAdapter().save(S);EST.ui.type='oldtype';EST.ui.mode='preview';estMount(true);return 1})()"); await pg.wait_for_timeout(2000)
        print('   old type:',await ev("[EST.ui.type,document.querySelector('.est-host .pgn').innerText,document.querySelector('.est-host .ex-pages').innerHTML.slice(0,200),EST.ed.mode()]"))
        ok('Older type without lines: shows the original and offers Reprocess', await ev("!!document.querySelector('.est-host [data-z=reproc]')&&document.querySelectorAll('.est-host .ex-refpg img').length===1"))
        await pg.mouse.move(5,5); await pg.locator(W).screenshot(path=O+'6 Older invoice type - Reprocess original.png')
        await pg.locator(H+' [data-z=reproc]').click(); await pg.wait_for_timeout(2500)
        ok('Reprocess reads the stored original again and opens the review', await ev("EST.ed.mode()")=='review' and await ev("!!EST.ed.getState().templates.find(t=>t.id==='oldtype').example"))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:6])
        print('SUMMARY',sum(R.values()),'/',len(R))
        await b.close()
if __name__=="__main__": asyncio.run(main())
