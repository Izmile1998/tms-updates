import asyncio,sys
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        await seed(pg,ev)
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(300)
        r=await pg.evaluate("""()=>{const out=[];const els={inp:document.querySelector('.est-host .it .dsc'),rtl:document.querySelector('.est-host .rh .rtl'),num:document.querySelector('.est-host .nf input'),ic:document.querySelector('.est-host .ic')};
         for(const ss of document.styleSheets){let rs;try{rs=ss.cssRules}catch(e){continue}for(const r of rs){if(!r.selectorText)continue;for(const [k,el] of Object.entries(els)){let m=false;try{m=el.matches(r.selectorText)}catch(e){}if(m&&/border|background|color|box-shadow/.test(r.style.cssText)&&!/est-host|\\.exe/.test(r.selectorText))out.push(k+' :: '+r.selectorText.slice(0,160)+' {'+r.style.cssText.slice(0,200)+'}')}}}
         return out}""")
        print('\n'.join(r[:30]))
        await b.close()
asyncio.run(main())
