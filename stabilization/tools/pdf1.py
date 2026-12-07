import asyncio,sys,json
from base import *
W='.mdi-child[data-mdi-key=estimates]'
H=W+' .est-host'
OUT='C:/Users/USER/Desktop/PCS/work/pdfs/'
SETUP=r"""(async()=>{const S=EST.ed.getState(),C=EstimateCore,U=C.uid;
 // a logo drawn here (no file needed)
 const cv=document.createElement('canvas');cv.width=240;cv.height=240;const x=cv.getContext('2d');x.fillStyle='#1f4e8c';x.beginPath();x.arc(120,120,110,0,7);x.fill();x.fillStyle='#fff';x.font='bold 96px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText('WT',120,126);
 S.settings.logo=cv.toDataURL('image/png');
 const long='Removed the damaged rear impact guard assembly. '+Array.from({length:22},(_,i)=>'Step '+(i+1)+': heated, straightened and checked the frame rail section, re-welded the cracked support gusset, ground the weld smooth, primed and painted, and re-checked alignment against the opposite side.').join(' ');
 const big=EstimateCore.sampleEstimate();big.number='24364';big.templateId='reference';
 big.sections.push({id:U(),title:'Frame repair',tax:6.25,items:[{id:U(),t:'Labor',d:long,h:14,r:155}].concat(Array.from({length:18},(_,i)=>({id:U(),t:'Part',d:'frame rail gusset plate '+(i+1)+'/4 in',p:12.5+i,q:1+(i%3)})))});
 S.estimates.push(big);
 const one={id:U(),number:'24365',date:'2026-12-03',templateId:'reference',meta:[],customer:'Straight Line Freight\nDispatch: (321) 555-0144',vehTitle:'Unit 4412',vehDetail:'VIN: 1XKAD49X0CJ311234',comTitle:'',comments:'',sections:[{id:U(),title:'Brakes',tax:6.25,items:[{id:U(),t:'Part',d:'brake chamber 30/30',p:82,q:2},{id:U(),t:'Labor',d:'Replace both rear brake chambers and adjust slack adjusters',h:1.5,r:155}]}],shop:12.5,epa:0,paid:0};
 S.estimates.push(one);
 S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};
 S.current=one.id;await estAdapter().save(S);localStorage.setItem(estCurKey(),one.id);EST.ui.mode='edit';estMount(true);return [big.id,one.id]})()"""
async def pdf(pg,name):
    async with pg.expect_download(timeout=60000) as d:
        await pg.locator(H+' .top [data-g=pdf]').click()
    dl=await d.value; await dl.save_as(OUT+name); return name
async def cur_info(ev):
    return await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return {grand:EstimateCore.totals(e,S.settings).grand,bar:document.querySelector('.est-host .sbt').textContent,pages:document.querySelectorAll('.est-host .pages .ex-pg').length,bal:document.querySelector('.est-host .ex-bal').innerText.replace(/\\s+/g,' ')}})()")
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        ids=await ev(SETUP); await pg.wait_for_timeout(1200)
        res={}
        # P1 single page, logo, hidden fields, moved/scaled parts
        await ev(r"""(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);e.off=['phone','due','terms','vin'];
          const t=S.templates.find(x=>x.id===e.templateId);t.layout={rt:{x:-10,y:24,s:1.15,b:true},tb:{x:0,y:30,s:1.1}};estAdapter().save(S);return t.hidden})()""")
        await ev("(()=>{EST.ui.mode='edit';estMount(true);return 1})()"); await pg.wait_for_timeout(900)
        res['P1']=await cur_info(ev); await pdf(pg,'Test 1 - single page, logo, hidden fields, moved parts.pdf')
        await pg.locator(W).screenshot(path='C:/Users/USER/Desktop/PCS/tools/p1_editor.png')
        # P2 multi page with long labor description and page breaks
        await ev("(()=>{const S=EST.ed.getState();S.current=S.estimates.find(e=>e.number==='24364').id;localStorage.setItem(estCurKey(),S.current);EST.ui.mode='edit';estAdapter().save(S);estMount(true);return 1})()"); await pg.wait_for_timeout(1200)
        res['P2']=await cur_info(ev); await pdf(pg,'Test 2 - multi page, long labor, page breaks.pdf')
        # P3 same estimate: dark mode, wide panel, zoomed preview -> must be the same PDF
        await ev("document.body.classList.add('v14-dark')")
        await ev("localStorage.setItem('estmaker-panel-w','640')"); await ev("(()=>{EST.ui.zoom=1.75;estMount(true);return 1})()"); await pg.wait_for_timeout(1200)
        res['P3']=await cur_info(ev); res['P3']['zoom']=await ev("document.querySelector('.est-host .zpct').textContent"); res['P3']['panel']=await ev("Math.round(document.querySelector('.est-host .edc').getBoundingClientRect().width)")
        await pdf(pg,'Test 3 - same as test 2 in dark mode, wide panel, 175 percent zoom.pdf')
        await ev("document.body.classList.remove('v14-dark')")
        # P4 invoice with a payment
        await ev(r"""(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.number==='24365');e.kind='Invoice';e.paid=150;e.off=[];S.current=e.id;localStorage.setItem(estCurKey(),e.id);estAdapter().save(S);EST.ui.zoom=0;estMount(true);return 1})()"""); await pg.wait_for_timeout(1200)
        res['P4']=await cur_info(ev); await pdf(pg,'Test 4 - invoice with payment.pdf')
        print(json.dumps(res,indent=1))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:8])
        await b.close()
asyncio.run(main())
