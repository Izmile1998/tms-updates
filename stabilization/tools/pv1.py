import asyncio,json
from base import *
from pdf2 import LOGO
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
OUT='C:/Users/USER/Desktop/PCS/work/pdf936/'
async def dl(pg,kind,name):
    async with pg.expect_download(timeout=90000) as d:
        if kind=='text': await pg.locator(H+' .top .pdfb').click()
        else:
            await pg.locator(H+' .top .pdfc').click(); await pg.wait_for_timeout(150); await pg.locator(H+' .pdfm [data-g=pdfp]').click()
    dd=await d.value; await dd.save_as(OUT+name); return name
async def main():
    import os; os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        logo=await ev(LOGO); await pg.evaluate("l=>{window.__logo=l}",logo)
        await ev("(()=>{const S=EST.ed.getState();S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};S.settings.logo=window.__logo;estAdapter().save(S);estMount(true);return 1})()"); await pg.wait_for_timeout(700)
        await pg.locator(H+' .top .use').click(); await pg.wait_for_timeout(600)
        await ev(r"""(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current),C=EstimateCore,U=C.uid,k=C.sampleEstimate();
          e.customer=k.customer;e.vehTitle=k.vehTitle;e.vehDetail=k.vehDetail;e.comTitle=k.comTitle;e.comments=k.comments;e.sections=k.sections;const t=S.templates.find(x=>x.id===e.templateId);t.layout={rt:{x:-10,y:24,s:1.15,b:true}};
          estAdapter().save(S);Object.keys(localStorage).filter(k=>k.startsWith('estmaker-draft-')).forEach(k=>localStorage.removeItem(k));EST.ui.mode='edit';estMount(true);return 1})()"""); await pg.wait_for_timeout(1200)
        await dl(pg,'text','t.pdf'); await dl(pg,'picture','p.pdf')
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:6])
        await b.close()
asyncio.run(main())
