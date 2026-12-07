import asyncio, json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        r=json.loads(await ev("""(async()=>{const buf=await (await fetch('/penske.pdf')).arrayBuffer();const P=await LI.read(buf);const T=P.map(L=>{const a=L.slice();return a;});const A=liParse(P,'Auto'),B=liParse(T,'Auto');const f=i=>i.lines.map(l=>[l.unit,l.myUnit||'',l.sub||'',l.cont?1:0,l.miles,l.variable,l.fixed,l.adjust,l.tax,l.total,l.ra,l.driver,l.begin,l.end].join('|'));return JSON.stringify({pos:A.parsed.pos,txt:B.parsed.pos,same:JSON.stringify(f(A))===JSON.stringify(f(B)),a:f(A),b:f(B),wb:B.parseWarn||''})})()"""))
        print('position read:',r['pos'],' text-only read:',r['txt'],' identical:',r['same'],r['wb'])
        if not r['same']:
            for x,y in zip(r['a'],r['b']):
                if x!=y: print(' P',x,'\n T',y)
        k=await ev("(()=>{const inv=LI.aaaSrc.INV()[0];return 1})()")
        await b.close()
asyncio.run(main())
