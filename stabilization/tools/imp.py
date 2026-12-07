import asyncio,sys,json
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
RAW={"templateName":"Rush Truck Center","documentTitle":"Invoice","theme":{"font":"Arimo (Arial)","headerLayout":"title-left","sectionStyle":"flat","accent":"#7a1f1f","titleUpper":True},
 "issuer":{"name":"Rush Truck Center - Orlando","street":"8300 S Orange Blossom Trl","csz":"Orlando, FL 32809","phone":"(407) 555-0190","email":"","web":"rushtruckcenters.com"},
 "thanks":"All parts and labor warranted for 90 days. Payment due on receipt.",
 "printedTotals":{"grand":1027.5,"tax":12.5,"balance":1027.5},
 "estimate":{"number":"RO-55821","meta":[{"l":"Invoice Date","v":"11/14/2026"},{"l":"Payment Due","v":"11/14/2026"}],"customer":"Westmore Transportation LLC\n(407) 987-4555","vehTitle":"2021 Freightliner Cascadia","vehDetail":"VIN: 3AKJHHDR5MSMA1234",
  "comTitle":"","comments":"",
  "sections":[{"title":"Air system","tax":6.25,"items":[{"t":"Part","d":"air dryer cartridge","p":100,"q":2},{"t":"Labor","d":"Replace air dryer cartridge, test system","h":2,"r":160}]},
              {"title":"Diagnostics","items":[{"t":"Labor","d":"Diagnose ABS light","h":1.5,"r":None},{"t":"Fee","d":"Shop supplies","a":35}]}],
  "shop":0,"epa":0,"paid":0}}
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await pg.evaluate("r=>{window.__raw=r}",RAW)
        await ev("(()=>{v63Fetch=async()=>({ok:true,status:200,json:async()=>({data:window.__raw})});return typeof v63Fetch})()")
        await ev("""(async()=>{const c=document.createElement('canvas');c.width=850;c.height=1100;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,850,1100);x.fillStyle='#7a1f1f';x.font='bold 40px Arial';x.fillText('INVOICE RO-55821',420,80);
          const bl=await new Promise(r=>c.toBlob(r,'image/png'));window.__f=new File([bl],'rush.png',{type:'image/png'});EST.ed.importFile(window.__f);return 1})()""")
        await pg.wait_for_selector(H+' .modal.on',timeout=15000); await pg.wait_for_timeout(200)
        print('name prompt:',await ev("document.querySelector('.est-host .mIn').value"))
        await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(400)
        print('choice:',await ev("document.querySelector('.est-host .mTxt').textContent"))
        await pg.locator(H+' .modal.on [data-i=\"0\"]').click(); await pg.wait_for_timeout(900)   # just add it
        st=await ev(r"""(()=>{const S=EST.ed.getState(),t=S.templates.find(x=>x.name==='Rush Truck Center'),ex=t.example;return {estimates:S.estimates.length,exNumber:ex.number,exDate:ex.date,co:ex.co,customer:ex.customer,taxes:ex.sections.map(s=>s.tax),rates:ex.sections.map(s=>s.items.map(i=>i.r??null)),printed:ex.printed,thanks:ex.thanks,info:document.querySelector('.est-host .pgn').innerText.replace(/\n/g,' | ')}})()""")
        print(json.dumps(st,indent=1))
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/imp_preview.png')
        # use the invoice's lines
        await ev("(()=>{EST.ed.importFile(window.__f);return 1})()")
        await pg.wait_for_selector(H+' .modal.on',timeout=15000); await pg.wait_for_timeout(200)
        await ev("document.querySelector('.est-host .mIn').value='Rush Truck Center 2'"); await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' .modal.on [data-i=\"2\"]').click(); await pg.wait_for_timeout(1200)
        n=await ev(r"""(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return {mode:EST.ed.mode(),number:e.number,next:EstimateCore.nextNumber({estimates:S.estimates.filter(x=>x!==e)}),date:e.date,kind:e.kind,off:e.off,terms:e.terms,due:e.due,xmeta:e.xmeta,co:e.co.name,customer:e.customer,sections:e.sections.length,fromImport:e.fromImport,sub:document.querySelector('.est-host .ename').innerText.replace(/\n/g,' | '),pageMeta:[...document.querySelectorAll('.est-host .ex-rt p')].map(p=>p.textContent),thx:document.querySelector('.est-host .ex-thx').textContent.slice(0,50),pages:document.querySelectorAll('.est-host .ex-pg').length,firstPageText:document.querySelector('.est-host .ex-pg').innerText.slice(0,300)}})()""")
        print(json.dumps(n,indent=1))
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/imp_edit.png')
        # edit the new estimate; the invoice type's example must not change
        before=await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center 2').example)")
        tb=await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center 2').theme)")
        await ev(r"""(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);e.sections[0].items[0].p=999;const tplOfCur=S.templates.find(t=>t.id===e.templateId);tplOfCur.theme.accent='#00ff00';tplOfCur.layout={rt:{x:5,y:5}};return tplOfCur.hidden})()""")
        await pg.wait_for_timeout(300)
        after=await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center 2').example)")
        ta=await ev("JSON.stringify(EST.ed.getState().templates.find(x=>x.name==='Rush Truck Center 2').theme)")
        print('example unchanged',before==after,'theme unchanged',tb==ta)
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
if __name__=="__main__": asyncio.run(main())
