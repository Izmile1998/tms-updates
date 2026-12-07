import asyncio,sys,json
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
OUT='C:/Users/USER/Desktop/PCS/work/pdf936/cases/'
from imp import RAW
LOGO=r"""(()=>{const cv=document.createElement('canvas');cv.width=240;cv.height=240;const x=cv.getContext('2d');x.fillStyle='#1f4e8c';x.beginPath();x.arc(120,120,110,0,7);x.fill();x.fillStyle='#fff';x.font='bold 96px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText('WT',120,126);return cv.toDataURL('image/png')})()"""
async def pdf(pg,name):
    async with pg.expect_download(timeout=60000) as d:
        await pg.locator(H+' .top .pdfb').click()
    dl=await d.value; await dl.save_as(OUT+name); await pg.wait_for_timeout(300); return name
async def info(ev):
    return await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return {grand:EstimateCore.totals(e,S.settings).grand,bar:document.querySelector('.est-host .sbt').textContent,pages:document.querySelectorAll('.est-host .ex-pg').length,last:document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' ')}})()")
async def useThis(pg,ev,tplName):
    await ev("(()=>{if(EST.ed.mode()==='edit')document.querySelector('.est-host .top [data-g=back]').click();return 1})()"); await pg.wait_for_timeout(400)
    await ev(f"(()=>{{const t=EST.ed.getState().templates.find(t=>!t.hidden&&t.name==={json.dumps(tplName)});EST.ui.type=t.id;EST.ui.mode='preview';estMount(true);return 1}})()"); await pg.wait_for_timeout(300)
    await pg.locator(H+' .top .use').click(); await pg.wait_for_timeout(700)
async def put(pg,ev,js):
    await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current),C=EstimateCore,U=C.uid;"+js+";estAdapter().save(S);Object.keys(localStorage).filter(k=>k.startsWith('estmaker-draft-')).forEach(k=>localStorage.removeItem(k));EST.ui.mode='edit';estMount(true);return 1})()"); await pg.wait_for_timeout(1100)
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); res={}
        logo=await ev(LOGO)
        await pg.evaluate("l=>{window.__logo=l}",logo)
        await ev("(()=>{const S=EST.ed.getState();S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};S.settings.logo=window.__logo;estAdapter().save(S);estMount(true);return 1})()"); await pg.wait_for_timeout(800)
        # Test 1: single page, logo, hidden optional fields, moved/scaled/bold page parts
        await useThis(pg,ev,'Reference layout')
        await put(pg,ev,r"""e.customer='Straight Line Freight\nDispatch: (321) 555-0144';e.vehTitle='Unit 4412';e.vehDetail='VIN: 1XKAD49X0CJ311234';e.shop=12.5;
          e.sections=[{id:U(),title:'Brakes',tax:6.25,items:[{id:U(),t:'Part',d:'brake chamber 30/30',p:82,q:2},{id:U(),t:'Labor',d:'Replace both rear brake chambers and adjust slack adjusters',h:1.5,r:155}]}];
          e.off=['phone','vin','due'];const t=S.templates.find(x=>x.id===e.templateId);t.layout={rt:{x:-10,y:24,s:1.15,b:true},tb:{x:0,y:30,s:1.1}}""")
        res['1']=await info(ev); await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/pdf_t1_editor.png')
        await pdf(pg,'Test 1 - single page, logo, hidden fields, moved parts.pdf')
        # Test 2: multi page, very long labor description split over pages, 18 more parts
        await useThis(pg,ev,'Reference layout')
        await put(pg,ev,r"""const long='Removed the damaged rear impact guard assembly. '+Array.from({length:22},(_,i)=>'Step '+(i+1)+': heated, straightened and checked the frame rail section, re-welded the cracked support gusset, ground the weld smooth, primed and painted, and re-checked alignment against the opposite side.').join(' ');
          const k=C.sampleEstimate();e.customer=k.customer;e.vehTitle=k.vehTitle;e.vehDetail=k.vehDetail;e.comTitle=k.comTitle;e.comments=k.comments;e.sections=k.sections;
          e.sections.push({id:U(),title:'Frame repair',tax:6.25,items:[{id:U(),t:'Labor',d:long,h:14,r:155}].concat(Array.from({length:18},(_,i)=>({id:U(),t:'Part',d:'frame rail gusset plate '+(i+1)+'/4 in',p:12.5+i,q:1+(i%3)})))})""")
        res['2']=await info(ev); await pdf(pg,'Test 2 - multi page, long labor, page breaks.pdf')
        # Test 3: the same estimate in dark mode, wide editor, 175% zoom
        await ev("document.body.classList.add('v14-dark')"); await ev("localStorage.setItem('estmaker-panel-w','640')"); await ev("(()=>{EST.ui.zoom=1.75;estMount(true);return 1})()"); await pg.wait_for_timeout(1200)
        res['3']=await info(ev); res['3'].update(zoom=await ev("document.querySelector('.est-host .zpct').textContent"),panel=await ev("Math.round(document.querySelector('.est-host .edc').getBoundingClientRect().width)"),dark=True)
        await pdf(pg,'Test 3 - same as test 2 in dark mode, wide editor, 175 percent zoom.pdf')
        await ev("document.body.classList.remove('v14-dark')"); await ev("localStorage.setItem('estmaker-panel-w','380')"); await ev("(()=>{EST.ui.zoom=0;estMount(true);return 1})()"); await pg.wait_for_timeout(600)
        # Test 4: invoice with a payment (remaining balance)
        await useThis(pg,ev,'Reference layout')
        await put(pg,ev,r"""e.kind='Invoice';e.customer='Westmore Transportation LLC';e.vehTitle='Unit 2207';e.paid=150;e.terms='Net 15';e.off=[];e.due='2026-12-18';
          e.sections=[{id:U(),title:'PM service',tax:6.25,items:[{id:U(),t:'Part',d:'oil filter',p:18.75,q:2},{id:U(),t:'Part',d:'15W-40 engine oil, gal',p:14.2,q:11},{id:U(),t:'Labor',d:'PM A service',h:2,r:155},{id:U(),t:'Fee',d:'Oil disposal',a:15}]}];e.epa=8.5""")
        res['4']=await info(ev); await pdf(pg,'Test 4 - invoice with payment and remaining balance.pdf')
        # Test 5: imported invoice type (title on the left, flat table, own colours) used with its lines
        await pg.evaluate("r=>{window.__raw=r}",RAW)
        await ev("(()=>{v63Fetch=async()=>({ok:true,status:200,json:async()=>({data:window.__raw})});return 1})()")
        await ev("(()=>{if(EST.ed.mode()==='edit')document.querySelector('.est-host .top [data-g=back]').click();return 1})()"); await pg.wait_for_timeout(400)
        await ev("""(async()=>{const c=document.createElement('canvas');c.width=850;c.height=1100;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,850,1100);const bl=await new Promise(r=>c.toBlob(r,'image/png'));EST.ed.importFile(new File([bl],'rush.png',{type:'image/png'}));return 1})()""")
        await pg.wait_for_selector(H+' .modal.on',timeout=15000); await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(400)
        await pg.locator(H+' .modal.on [data-i=\"2\"]').click(); await pg.wait_for_timeout(1200)
        res['5']=await info(ev); await pdf(pg,'Test 5 - imported invoice type with its lines.pdf')
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/pdf_t5_editor.png')
        print(json.dumps(res,indent=1))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
if __name__=="__main__": asyncio.run(main())
