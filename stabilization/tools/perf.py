import asyncio,json,time,statistics
from base import *
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
MAKE=r"""(n)=>{const S=EST.ed.getState(),C=EstimateCore,U=C.uid;const e=EstimateCore.newEstimate(S);e.number='P'+n;e.customer='Perf test';
  const items=Array.from({length:n},(_,i)=>i%5===4?{id:U(),t:'Labor',d:'Replace and adjust assembly '+i+', road test, check for leaks and torque all fasteners to spec',h:1.5,r:155}:{id:U(),t:'Part',d:'brake chamber kit BK-'+(1000+i),p:20+i%30,q:1+i%3});
  e.sections=[];for(let i=0;i<n;i+=25)e.sections.push({id:U(),title:'Repair '+(e.sections.length+1),tax:6.25,items:items.slice(i,i+25)});
  S.estimates.push(e);S.current=e.id;estAdapter().save(S);Object.keys(localStorage).filter(k=>k.startsWith('estmaker-draft-')).forEach(k=>localStorage.removeItem(k));localStorage.setItem(estCurKey(),e.id);return e.id}"""
async def main():
    out={}
    async with async_playwright() as p:
        # 1) app load with and without the bundled PDF libraries (same machine, same conditions)
        b=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
        for name in ['v933.html','index.html']*3:
            pg=await b.new_page()
            async def rt(route):
                return await (route.continue_() if route.request.url.startswith('http://localhost') else route.abort())
            await pg.route('**/*',rt)
            await pg.goto('http://localhost:8765/'+name,wait_until='load')
            t=await pg.evaluate("(()=>{const n=performance.getEntriesByType('navigation')[0];return {dcl:Math.round(n.domContentLoadedEventEnd),load:Math.round(n.loadEventEnd),parse:Math.round(n.domInteractive)}})()")
            out.setdefault(name,[]).append(t); await pg.close()
        await b.close()
        for k,v in out.items(): print('load',k,'domInteractive ms',statistics.median(x['parse'] for x in v),'DOMContentLoaded ms',statistics.median(x['dcl'] for x in v),'load ms',statistics.median(x['load'] for x in v))
        # 2) estimates of 10 / 50 / 100 / 250 items
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev); res=[]
        for n in [10,50,100,250]:
            await pg.evaluate("([m,n])=>window.__ev('('+m+')('+n+')')",[MAKE,n])
            r=await pg.evaluate("""()=>window.__ev(`(()=>{const m0=performance.memory?performance.memory.usedJSHeapSize:0;EST.ui.mode='edit';const t0=performance.now();estMount(true);const t1=performance.now();
                const ta=document.querySelector('.est-host .rep .it .dsc');return {open:Math.round(t1-t0),pages:document.querySelectorAll('.est-host .ex-pg').length,nodes:document.querySelectorAll('.est-host *').length}})()`)""")
            await pg.wait_for_timeout(600)
            # typing: time spent handling each keystroke (recalculation included), 20 keystrokes into a price box
            k=await pg.evaluate("""()=>window.__ev(`(()=>{const it=document.querySelector('.est-host .rep .it');if(it.classList.contains('icol'))it.querySelector('.itc').click();const f=it.querySelector('[data-money]')||it.querySelector('input[type=number]');const ts=[];
               for(let i=0;i<20;i++){const t0=performance.now();f.value=String(20+i/10);f.dispatchEvent(new Event('input',{bubbles:true}));ts.push(performance.now()-t0);}return {avg:+(ts.reduce((a,b)=>a+b,0)/ts.length).toFixed(2),max:+Math.max(...ts).toFixed(2)}})()`)""")
            await pg.wait_for_timeout(300)
            rr=await pg.evaluate("""()=>window.__ev(`(()=>{const t0=performance.now();EST.ed.render();return Math.round(performance.now()-t0)})()`)""")
            # scrolling the editor panel: frame times over ~1 s
            sc=await pg.evaluate("""()=>new Promise(res=>{const ed=document.querySelector('.est-host .ed');let last=performance.now(),fr=[],y=0;ed.scrollTop=0;
               const step=t=>{fr.push(t-last);last=t;y+=60;ed.scrollTop=y;if(fr.length<60)requestAnimationFrame(step);else res({avg:+(fr.reduce((a,b)=>a+b,0)/fr.length).toFixed(1),max:+Math.max(...fr).toFixed(1)});};requestAnimationFrame(step);})""")
            t0=time.time()
            async with pg.expect_download(timeout=300000) as d: await pg.locator(H+' .top .pdfb').click()
            await d.value; tpdf=round(time.time()-t0,1)
            mem=await pg.evaluate("(()=>performance.memory?Math.round(performance.memory.usedJSHeapSize/1048576):-1)()")
            row=dict(items=n,pages=r['pages'],open_ms=r['open'],keystroke_ms=k,preview_redraw_ms=rr,scroll_frame_ms=sc,text_pdf_s=tpdf,heap_mb=mem,dom_nodes=r['nodes'])
            print(json.dumps(row)); res.append(row)
        json.dump(res,open('C:/Users/USER/Desktop/PCS/work/perf.json','w'),indent=1)
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:6])
        await b.close()
asyncio.run(main())
