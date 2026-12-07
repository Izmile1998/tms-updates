import asyncio, json
from base import *
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        r=await pg.evaluate("""async()=>{const buf=await (await fetch('/penske.pdf')).arrayBuffer();const lib=await window.LI.pdf();const doc=await lib.getDocument({data:new Uint8Array(buf)}).promise;const out=[];
          for(const pn of [3,4]){const pg=await doc.getPage(pn);const tc=await pg.getTextContent();out.push(tc.items.filter(t=>t.str.trim()).map(t=>[Math.round(t.transform[5]),Math.round(t.transform[4]),Math.round(t.width),t.str]));}return out;}""")
        for pgi in r:
            pgi.sort(key=lambda t:(-t[0],t[1]))
            for t in pgi:
                if 100<t[0]<700: print(t)
            print('=======')
        await b.close()
asyncio.run(main())
