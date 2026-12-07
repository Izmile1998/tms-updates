import asyncio
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1400,900); await clean(pg)
        await ev("setRibbon('fleet')"); await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(600)
        await ev("(()=>{mdiSetRect(mdiWindows.get('maintreports'),{left:0,top:0,width:852,height:560});return 1})()")
        await ev("TMSV33M.view('maintreports','expense')"); await ev("(()=>{if(!v31State('maintreports').xbar)TMSV33H.bar('x');return 1})()"); await pg.wait_for_timeout(400)
        print(await ev("""(()=>{const b=[...document.querySelectorAll('.mdi-child[data-mdi-key=maintreports] .v33e-bar')].find(b=>b.querySelector(':scope>.v33-chips'));const t=b.querySelector('.v33d-t');return t.parentElement.outerHTML.slice(0,400)+' || '+getComputedStyle(t.parentElement).width})()"""));print(await ev("""(()=>{const b=[...document.querySelectorAll('.mdi-child[data-mdi-key=maintreports] .v33e-bar')].find(b=>b.querySelector(':scope>.v33-chips'));const o=[];b.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&['BUTTON','INPUT','LABEL','DIV','SPAN'].includes(e.tagName)&&e.parentElement&&(e.parentElement===b||e.parentElement.parentElement===b||e.tagName==='INPUT'))o.push(e.tagName+'.'+e.className+' '+Math.round(r.left)+'+'+Math.round(r.width)+' ml='+getComputedStyle(e).marginLeft)});return o.join('\\n')})()"""))
        await b.close()
asyncio.run(main())
