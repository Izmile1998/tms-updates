import asyncio, json
from apop import boot, closeall
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); cdp=await pg.context.new_cdp_session(pg)
        for i in range(4):
            await ev("(()=>{setRibbon('fleet');mdiOpen('estimates');return 1})()"); await pg.wait_for_timeout(700); await closeall(pg,ev)
        print(await ev("JSON.stringify({ro:V956RO.size,roT:[...V956RO].map(o=>[...o.__t].map(t=>(t.className||t.tagName)+':'+t.isConnected).join(',')).slice(0,12)})"))
        await cdp.send('HeapProfiler.collectGarbage')
        r=await cdp.send('Runtime.evaluate',{'expression':'HTMLDivElement.prototype'}); 
        q=await cdp.send('Runtime.queryObjects',{'prototypeObjectId':r['result']['objectId']})
        f=await cdp.send('Runtime.callFunctionOn',{'objectId':q['objects']['objectId'],'functionDeclaration':"function(){const c={};for(const d of this){if(d.isConnected)continue;let top=d;while(top.parentNode)top=top.parentNode;const k=(top.className||top.nodeName||'?')+'';c[k]=(c[k]||0)+1;}return JSON.stringify(Object.entries(c).sort((a,b)=>b[1]-a[1]).slice(0,15));}",'returnByValue':True})
        print(f['result']['value'])
        await b.close()
asyncio.run(main())
