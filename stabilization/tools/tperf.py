import asyncio, json, sys, time
from base import *
from aaaseed import SEED
W='.mdi-child[data-mdi-key=aaarep]'
async def main(tag):
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev("setRibbon('fleet')")
        await ev("(()=>{if(!cloud.company)cloud.company=activeCompany;return 1})()")
        t0=time.time(); await ev("mdiOpen('aaarep')")
        await pg.wait_for_function("!!document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-t')",timeout=20000)
        load=(time.time()-t0)*1000
        await pg.wait_for_timeout(800)
        # count DOM writes in the report body
        await ev(f"""(()=>{{window.__mut=0;window.__blank=0;const W=document.querySelector('{W}');window.__muts=[];window.__mo=new MutationObserver(ms=>{{window.__mut+=ms.length;ms.slice(0,3).forEach(m=>window.__muts.push(m.type+':'+(m.attributeName||'')+':'+(m.target.className||m.target.nodeName)));const b=W.querySelector('.aaa-body');if(!b||!b.querySelector('.aaa-t'))window.__blank++;}});window.__mo.observe(W,{{childList:true,subtree:true,attributes:true,characterData:true}});return 1}})()""")
        # idle 10 s while other computers save unrelated things (each triggers the app's normal screen refresh)
        for i in range(10):
            await ev("(()=>{db.v9Notes=(db.v9Notes||[]);cloudApply(cloud.company||activeCompany,'db:unrelatedThing',[{id:'x"+str(i)+"',t:Date.now()}],false);cloud.uiData=true;cloudRefreshUi();return 1})()")
            await pg.wait_for_timeout(1000)
        idle=await ev("[window.__mut,window.__blank]")
        print('IDLE_STAT',await ev("JSON.stringify(window.__aaaStat||{})"),await ev("JSON.stringify((window.__muts||[]).slice(0,5))"))
        # a relevant change arrives
        await ev("window.__mut=0")
        await ev("(()=>{const L=JSON.parse(JSON.stringify(db.aaaExp||[]));L.push({id:'perf1',truck:'590184',date:'2026-11-09',cat:'Parking',desc:'Parking',amount:12,party:'DILMUROD AKA'});cloudApply(cloud.company||activeCompany,'db:aaaExp',L,false);cloud.uiData=true;cloudRefreshUi();return 1})()")
        await pg.wait_for_timeout(1500)
        rel=await ev("[window.__mut,window.__blank,document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-strip').innerText.includes('$15,450.37')]")
        # switching views / owners
        async def tm(js,wait):
            t=time.time(); await ev(js); await pg.wait_for_function(wait,timeout=20000); return round((time.time()-t)*1000)
        sw1=await tm("TMSV42.set('view','detailed')","!!document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-sec')")
        sw2=await tm("TMSV42.set('tab','shorustam')","document.querySelectorAll('.mdi-child[data-mdi-key=aaarep] .aaa-sec').length===1")
        sw3=await tm("TMSV42.set('tab','all')","document.querySelectorAll('.mdi-child[data-mdi-key=aaarep] .aaa-sec').length===2")
        sw4=await tm("TMSV42.set('view','summary')","!!document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-st')")
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(600)
        # open / close the tolls breakdown 30 times with ESC
        h0=await ev("(performance.memory&&performance.memory.usedJSHeapSize)||0")
        escOk=0; tOpen=[]
        for i in range(30):
            t=time.time()
            await pg.locator(W+' td.aaa-is:has-text("Tolls")').first.dblclick()
            await pg.wait_for_function("!!document.querySelector('#aaaDlg')||!!document.querySelector('.mdi-child[data-mdi-key^=aaa-]')",timeout=5000)
            tOpen.append((time.time()-t)*1000)
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(250)
            gone=await ev("!document.querySelector('#aaaDlg')&&![...mdiWindows.keys()].some(k=>k.indexOf('aaa-')===0)&&mdiWindows.has('aaarep')")
            if gone: escOk+=1
            else: await ev("document.getElementById('aaaDlg')?.remove();[...mdiWindows.keys()].filter(k=>k.indexOf('aaa-')===0).forEach(k=>mdiTryClose(k,true))"); await pg.wait_for_timeout(200)
        await pg.wait_for_timeout(900); await ev("window.gc&&gc()")
        h1=await ev("(performance.memory&&performance.memory.usedJSHeapSize)||0")
        left=await ev("[document.querySelectorAll('.aaa-ov').length,document.querySelectorAll('.mdi-child').length,document.querySelectorAll('*').length,[...document.querySelectorAll('.mdi-child')].map(x=>x.dataset.mdiKey).join(',')]")
        print(json.dumps({'build':tag,'initial_load_ms':round(load),'idle_10_unrelated_syncs':{'dom_mutations':idle[0],'moments_report_blank':idle[1]},'relevant_change':{'dom_mutations':rel[0],'blank':rel[1],'updated':rel[2]},
          'switch_ms':{'summary_to_detailed':sw1,'to_one_owner':sw2,'to_all':sw3,'detailed_to_summary':sw4},'tolls_open_ms_avg':round(sum(tOpen)/len(tOpen)),'esc_closed_of_30':escOk,'heap_MB_before_after_30':[round(h0/1e6,1),round(h1/1e6,1)],'leftover_overlays_windows_nodes':left}))
        await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else '?'))
