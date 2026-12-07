import asyncio,json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        r=await ev(r"""(()=>{const C=EstimateCore,hits={};
          for(const [hl,ss,z] of [['logo-left','boxed',0],['title-left','flat',1],['centered','boxed',1]]){
            const th=C.normalizeTheme({headerLayout:hl,sectionStyle:ss,zebra:!!z,showHrs:false,titleAlign:'left'});
            const S=C.defaultState();S.settings.logo='';S.templates=[{id:'t',name:'x',theme:th,title:'Invoice'}];const e=C.sampleEstimate();e.templateId='t';e.paid=10;
            const host=document.createElement('div');document.querySelector('.est-host .scaler').appendChild(host);C.renderPages(host,{state:S,estimate:e});
            const els=[host,...host.querySelectorAll('*')];
            for(const sh of document.styleSheets){if(sh.ownerNode&&sh.ownerNode.id==='v927est')continue;let rs;try{rs=sh.cssRules}catch(x){continue}
              const walk=list=>{for(const r of list){if(r.cssRules&&!r.selectorText){walk(r.cssRules);continue}if(!r.selectorText)continue;
                for(const el of els){let m=false;try{m=el.matches(r.selectorText)}catch(x){}if(m){const k=r.selectorText.slice(0,120);if(!/^(\*|html|body|:root|:where|div|span|b|i|p|h2|img)\b/.test(k)&&!/^body\.v14-dark \*$/.test(k)){hits[k]=(hits[k]||'')+(hits[k]?'':(el.className||el.tagName)+' :: '+r.style.cssText.slice(0,140));}break;}}}};walk(rs);}
            host.remove();}
          return hits})()""")
        print(json.dumps(r,indent=1)[:6000])
        await b.close()
asyncio.run(main())
