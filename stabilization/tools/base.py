import asyncio,json,sys
from playwright.async_api import async_playwright
async def start(p,w=1500,h=900):
    b=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
    pg=await b.new_page(viewport={'width':w,'height':h});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.on('console',lambda m:errs.append('console:'+m.text[:200]) if m.type=='error' else None)
    async def rt(route):
        u=route.request.url
        if u.startswith('http://localhost'): return await route.continue_()
        if 'pdf.js/3.11.174/pdf.min.js' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/pdfjs-dist/build/pdf.min.js',content_type='application/javascript')
        if 'pdf.js/3.11.174/pdf.worker.min.js' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/pdfjs-dist/build/pdf.worker.min.js',content_type='application/javascript')
        await route.abort()
    await pg.route('**/*',rt)
    await pg.goto(__import__('os').environ.get('TMS_URL','http://localhost:8765/index.html'),wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
    ev=lambda c:pg.evaluate("c=>window.__ev(c)",c)
    await ev("""(()=>{document.getElementById('loginCompany').value='westmore';document.getElementById('loginUser').value='izzy';document.getElementById('loginPassword').value='x';cloudOldLogin({preventDefault(){}});return signedIn})()""")
    await pg.wait_for_timeout(600)
    return b,pg,ev,errs
async def clean(pg):
    await pg.add_style_tag(content='#wnOv,#v94ConnOverlay{display:none!important}')
async def openEst(pg,ev):
    await clean(pg)
    await ev("setRibbon('fleet')");await pg.wait_for_timeout(200)
    await ev("mdiOpen('estimates')");await pg.wait_for_timeout(1200)

SEED=r"""(async()=>{const S=EST.ed.getState();S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};const e=EstimateCore.sampleEstimate();e.templateId=S.templates.find(t=>!t.hidden).id;
 e.sections[0].items.push({id:EstimateCore.uid(),t:'Part',d:'brake chamber 30/30',p:89.5,q:2});
 S.estimates.push(e);
 const o=EstimateCore.sampleEstimate();o.number='24301';o.date='2026-09-14';o.customer='Straight Line Freight\nDispatch';o.vehTitle='Unit 4412';o.templateId=e.templateId;o.sections=[{id:EstimateCore.uid(),title:'Brakes',tax:6.25,items:[{id:EstimateCore.uid(),t:'Part',d:'brake chamber 30/30',p:82,q:2},{id:EstimateCore.uid(),t:'Labor',d:'Replace chambers',h:1.5,r:155}]}];S.estimates.push(o);
 const o2=EstimateCore.sampleEstimate();o2.number='24330';o2.date='2026-11-02';o2.customer='Westmore Transportation LLC';o2.vehTitle='Unit 2207';o2.templateId=e.templateId;o2.sections=[{id:EstimateCore.uid(),title:'Brakes',tax:6.25,items:[{id:EstimateCore.uid(),t:'Part',d:'brake chamber 30/30',p:94.75,q:1}]}];S.estimates.push(o2);
 S.current=e.id;await estAdapter().save(S);try{localStorage.setItem(estCurKey(),e.id)}catch(x){}EST.ui.mode='edit';estMount(true);return EST.ed.mode()})()"""
async def seed(pg,ev):
    r=await ev(SEED);await pg.wait_for_timeout(900);return r

# ---- audit privacy: anonymize test data that came from real documents, and scrub identifiers from the screen before screenshots
ANON=r"""(()=>{const map=window.__nomap||(window.__nomap={});let n=Object.keys(map).length;const no=s=>s?(map[s]||(map[s]='00999'+String(++n).padStart(5,'0'))):s;
 (db.leaseInv||[]).forEach(i=>{if(/^00999/.test(i.no||''))return;i.no=no(i.no);if(i.customer)i.customer='00000000-0000';i.file='Invoice_'+i.no+'.pdf';(i.lines||[]).forEach(l=>{if(l.driver)l.driver='';if(l.ra)l.ra='';});});
 {const keep=/^(PENSKE|RYDER|COMPANY|DILMUROD AKA|SHORUSTAM|OWNER|DRIVER|)$/i,pm={};let pn=0;(db.workorders||[]).forEach(w=>{const v=String(w.responsibleParty||'').trim();if(v&&!keep.test(v)){w.responsibleParty=pm[v]||(pm[v]='DRIVER '+String.fromCharCode(65+(pn++%26)));}});}
 (trucksData||[]).forEach((t,k)=>{if(t.vin)t.vin='SANITIZEDVIN'+String(k).padStart(5,'0');if(t.plate)t.plate='REDACTED';if(t.license)t.license='REDACTED';});
 (db.fleet||[]).forEach((t,k)=>{if(t.vin)t.vin='SANITIZEDVIN'+String(k).padStart(5,'0');if(t.plate)t.plate='XX - REDACTED';});
 try{save();}catch(e){}window.__pkno=map['0034531196']||'';return JSON.stringify(map)})()"""
SCRUB=r"""(()=>{const pairs=[[/0034531196/g,window.__pkno||'0099900001'],[/69677300-?7110/g,'00000000-0000'],[/69677300/g,'00000000']];
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let x;while((x=w.nextNode())){let t=x.nodeValue,o=t;for(const [r,v] of pairs)t=t.replace(r,v);if(t!==o)x.nodeValue=t;}
 document.querySelectorAll('input,textarea').forEach(e=>{let t=e.value,o=t;for(const [r,v] of pairs)t=t.replace(r,v);if(t!==o)e.value=t;});return 1})()"""
async def scrub(pg):
    try: await pg.evaluate(SCRUB)
    except Exception: pass
