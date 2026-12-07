"""Audit: popups, dialogs, window management scenario, interaction states, resolutions. Real app build, local test data."""
import asyncio, json, os, time, re
from base import *
from aaaseed import SEED
from invmin import MK
PK='C:/Users/USER/Desktop/PCS/audit/PKG'; IDX='C:/Users/USER/Desktop/PCS/audit/index.jsonl'; LOG='C:/Users/USER/Desktop/PCS/audit/popups_log.json'
NOTES=[]
def idx(**k):
    with open(IDX,'a') as f: f.write(json.dumps(k)+'\n')
def note(sec,item,status,detail=''):
    NOTES.append({'section':sec,'item':item,'status':status,'detail':detail}); print(sec,'|',item,'|',status,'|',str(detail)[:160],flush=True)
VW,VH=1920,1080
async def shot(pg,folder,name,tab,module,window,state,bug='',desc='',theme='Light',res=None,clip=None):
    os.makedirs(PK+'/'+folder,exist_ok=True)
    await scrub(pg)
    if clip: await pg.screenshot(path=PK+'/'+folder+'/'+name,clip=clip)
    else: await pg.screenshot(path=PK+'/'+folder+'/'+name)
    vp=pg.viewport_size
    idx(file=name,folder=folder,tab=tab,module=module,window=window,state=state,theme=theme,dims='',resolution=res or f"{vp['width']}x{vp['height']}",bug=bug,desc=desc)
async def safe(label,coro):
    try: return await coro
    except Exception as ex: note('ERROR',label,'Not captured',str(ex)[:200]); return None
async def boot(p,w=VW,h=VH,dsf=1):
    b=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
    ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=dsf)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.on('console',lambda m:errs.append('console:'+m.text[:200]) if m.type=='error' else None)
    pg.on('dialog',lambda d:asyncio.ensure_future(d.dismiss()))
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
    await pg.wait_for_timeout(600); await clean(pg)
    await ev(SEED()); await ev(MK)
    await ev("""(async()=>{const rr=await fetch('/penske.pdf');if(!rr.ok)return 'no-pdf';const bl=await rr.blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,400));return 1})()""")
    await pg.evaluate("c=>window.__ev(c)",ANON)
    await ev("(()=>{[...mdiWindows.values()].forEach(w=>{try{w.el.querySelector('.mdi-title-actions button[data-action=close]').click()}catch(e){}});return 1})()")
    return b,pg,ev,errs
async def openm(pg,ev,tab,key,w=1400,h=760,left=60,top=170):
    await ev(f"(()=>{{setRibbon('{tab}');mdiOpen('{key}');return 1}})()"); await pg.wait_for_timeout(900)
    await ev(f"(()=>{{const x=mdiWindows.get('{key}');x&&mdiSetRect(x,{{left:{left},top:{top},width:{w},height:{h}}});return 1}})()"); await pg.wait_for_timeout(400)
async def closeall(pg,ev):
    await ev("(()=>{[...mdiWindows.values()].forEach(w=>{try{w.el.querySelector('.mdi-title-actions button[data-action=close]').click()}catch(e){}});document.querySelectorAll('#v11ConfirmShade:not([hidden]) #v11ConfirmYes').forEach(b=>b.click());return 1})()"); await pg.wait_for_timeout(500)
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        F='03_Popups_and_Dialogs'
        # ---------- AAA Lease Reports views ----------
        await openm(pg,ev,'fleet','aaarep',1500,820,40,160)
        await ev("(()=>{const p=aaaP();p.preset='lastmonth';aaaPSave();return 1})()")
        for view in ['summary','detailed']:
            for tab,lab in [('all','AllTrucks'),('dilmurod','Dilmurod'),('shorustam','Shorustam')]:
                await ev(f"(()=>{{TMSV42.set('view','{view}');TMSV42.set('tab','{tab}');return 1}})()"); await pg.wait_for_timeout(700)
                await shot(pg,'02_All_Modules/Fleet/AAA_Lease_Reports',f'FLEET_AAALease_{view.title()}_{lab}.png','FLEET','AAA Lease Reports','AAA Lease Reports',f'{view.title()} view, {lab}',desc='Last month (November 2026) test data')
        # classification dialog
        k=await ev("(()=>{const e=[...aaaRepD.idx.values()].find(e=>e.src==='wo');return e?e.key:''})()")
        if k:
            r=await safe('classification',ev(f"(()=>{{TMSV42.cls('{k}');return 1}})()")); await pg.wait_for_timeout(700)
            await shot(pg,F,'FLEET_AAALease_Classification_Window.png','FLEET','AAA Lease Reports','Classify expense dialog','Open over the report',desc='Responsible party / category dialog (child window)')
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
            note('AAA','Classification dialog','Captured',f'Esc closed it: {await ev("!document.querySelector(\'.mdi-child[data-mdi-key=aaa-dlg]\')")}')
        # payment breakdown -> open invoice from it
        await ev("(()=>{TMSV42.set('view','detailed');TMSV42.set('tab','dilmurod');return 1})()"); await pg.wait_for_timeout(600)
        lk=await ev("(()=>{const e=[...aaaRepD.idx.values()].find(e=>e.src==='comb'&&e.cat==='lease'&&e.truck==='585512');return e?e.key:''})()")
        if lk:
            await ev(f"(()=>{{TMSV42.leaseDlg('{lk}');return 1}})()"); await pg.wait_for_timeout(800)
            await shot(pg,F,'FLEET_AAALease_PaymentBreakdown_585512.png','FLEET','AAA Lease Reports','Payment breakdown (child window)','Breakdown for truck 585512 incl. substitutes')
            await safe('open invoice from breakdown',pg.click('.mdi-child[data-mdi-key=aaa-lease] .aaa-lk',timeout=3000)); await pg.wait_for_timeout(1200)
            act=await ev("typeof mdiActive!=='undefined'?mdiActive:''")
            front=await ev("(()=>{const ws=[...document.querySelectorAll('.mdi-child')].filter(w=>w.offsetParent);const z=ws.map(w=>[w.dataset.mdiKey,+getComputedStyle(w).zIndex||0]);z.sort((a,b)=>b[1]-a[1]);return JSON.stringify(z.slice(0,4))})()")
            await shot(pg,F,'FLEET_AAALease_OpenInvoice_FromBreakdown.png','FLEET','AAA Lease Reports → Invoices','Invoices opened from payment breakdown','Window stacking after Open invoice',desc='Checks the opened window is in front')
            note('Window management','Open an invoice from the AAA monthly payment breakdown','Captured',f'active={act}; top windows by z-index={front}')
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        # right-click menu + eye menu
        await ev("(()=>{const w=mdiWindows.get('aaa-lease');w&&w.el.querySelector('.mdi-title-actions button[data-action=close]').click();mdiFocus&&mdiFocus('aaarep');return 1})()"); await pg.wait_for_timeout(400)
        td=pg.locator(".mdi-child[data-mdi-key=aaarep] .aaa-t td.aaa-is[data-key]").first
        if await td.count():
            await td.click(button='right'); await pg.wait_for_timeout(300)
            await shot(pg,F,'FLEET_AAALease_RightClick_Menu.png','FLEET','AAA Lease Reports','Context menu','Right-click on an expense')
            await pg.keyboard.press('Escape')
        await safe('eye',pg.click('#aaaEye .v33e-ic',timeout=3000)); await pg.wait_for_timeout(300)
        await shot(pg,F,'FLEET_AAALease_ColumnList_Eye.png','FLEET','AAA Lease Reports','Column list (eye)','Open under the eye button')
        await pg.mouse.click(1800,1000); await pg.wait_for_timeout(200)
        # delete confirmation (remove from report)
        if await td.count():
            await td.click(); await pg.wait_for_timeout(350); await pg.keyboard.press('Delete'); await pg.wait_for_timeout(400)
            await shot(pg,F,'FLEET_AAALease_RemoveFromReport_Confirm.png','FLEET','AAA Lease Reports','Confirmation dialog','Remove-from-report confirmation')
            await ev("(()=>{const b=document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmNo');b&&b.click();return 1})()")
        await closeall(pg,ev)
        # ---------- Invoices: dropdown + window management scenario ----------
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(800)
        await shot(pg,'02_All_Modules/Fleet/Invoices','FLEET_Invoices_Light_Ryder_Charges.png','FLEET','Invoices','Invoices','Charges invoice (8 columns)')
        await ev("(()=>{const iv=LI.aaaSrc.INV().find(x=>x.no===window.__pkno);LI.lessor='Penske';LI.openI(iv.id);return 1})()"); await pg.wait_for_timeout(800)
        await shot(pg,'02_All_Modules/Fleet/Invoices','FLEET_Invoices_Light_Penske_Lease.png','FLEET','Invoices','Invoices','Penske contract & rental invoice (14 columns)')
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(400)
        await shot(pg,F,'FLEET_Invoices_Dropdown_Open.png','FLEET','Invoices','Invoice selector','Searchable dropdown open')
        steps=[]
        rel="(()=>{const b=document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'),m=document.getElementById('liIM');if(!m)return 'closed';if(!b)return 'button gone';const r=m.getBoundingClientRect(),q=b.getBoundingClientRect();return Math.round(Math.min(Math.abs(q.top-r.bottom),Math.abs(r.top-q.bottom)))+'px from button'})()"
        t=await pg.locator('.mdi-child[data-mdi-key=leaseinv] .mdi-title').bounding_box()
        await pg.mouse.move(t['x']+200,t['y']+10); await pg.mouse.down(); await pg.mouse.move(t['x']+500,t['y']+120,steps=8); await pg.mouse.up(); await pg.wait_for_timeout(300)
        steps.append(('3 drag window',await ev(rel)))
        await shot(pg,'04_Window_Resizing/Fleet','FLEET_Invoices_Dropdown_AfterDrag.png','FLEET','Invoices','Invoice selector','Dropdown after dragging the window')
        await ev("(()=>{const w=mdiWindows.get('leaseinv');mdiSetRect(w,{left:w.el.offsetLeft,top:w.el.offsetTop,width:1000,height:560});return 1})()"); await pg.wait_for_timeout(400)
        steps.append(('4 resize window',await ev(rel)))
        await openm(pg,ev,'fleet','maintreports',900,500,900,200); steps.append(('5 switch to another window',await ev(rel)))
        await ev("(()=>{mdiOpen('leaseinv');return 1})()"); await pg.wait_for_timeout(400)
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        await pg.click(".mdi-child[data-mdi-key=leaseinv] .mdi-title-actions button[data-action=min]"); await pg.wait_for_timeout(400)
        steps.append(('6 minimize',await ev(rel)))
        await ev("(()=>{mdiOpen('leaseinv');return 1})()"); await pg.wait_for_timeout(500); steps.append(('6b restore',await ev(rel)))
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(300)
        await pg.click(".mdi-child[data-mdi-key=leaseinv] .mdi-title-actions button[data-action=close]"); await pg.wait_for_timeout(500)
        steps.append(('7 close window',await ev("document.querySelectorAll('.li-im').length+' dropdown elements left'")))
        note('Window management','Invoices dropdown scenario (open, drag, resize, switch, minimize/restore, close)','Tested',steps)
        await closeall(pg,ev)
        # upload dialog + import progress
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await safe('upload dialog',ev("(()=>{LI.dlgOpen?LI.dlgOpen():LI.add&&LI.add();return 1})()")); await pg.wait_for_timeout(600)
        await shot(pg,F,'FLEET_Invoices_UploadDialog.png','FLEET','Invoices','Upload invoices dialog','Before choosing files')
        # progress during processing: start an upload and capture mid-way
        await ev("""(()=>{window.__up=(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const fs=[0,1,2].map(i=>new File([bl],'Copy_'+i+'.pdf',{type:'application/pdf'}));LI.dlg={files:fs,lessor:'Auto',kind:'Auto'};LI.paint&&LI.paint();await LI.upGo();})();return 1})()""")
        caps=0
        for i in range(80):
            await pg.wait_for_timeout(40)
            busy=await ev("!!LI.busy||/%|Reading/.test((document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-msg')||{}).innerText||'')")
            if busy:
                await shot(pg,'06_Interaction_States','FLEET_Invoices_ImportProgress_Processing_%d.png'%caps,'FLEET','Invoices','Import progress','Processing (3 PDFs)'); caps+=1
                if caps>=2: break
        await pg.wait_for_timeout(2500)
        await shot(pg,'06_Interaction_States','FLEET_Invoices_ImportProgress_Completed.png','FLEET','Invoices','Import progress','Completed (duplicates of an existing invoice)')
        if await ev("!!document.getElementById('liUpRep')"):
            await shot(pg,F,'FLEET_Invoices_UploadResult_Dialog.png','FLEET','Invoices','Upload result window','After uploading 3 files')
            await ev("(()=>{const o=document.getElementById('liUpRep');const b=o&&[...o.querySelectorAll('button')].find(b=>/close|ok|done/i.test(b.innerText||b.title));b?b.click():o&&o.remove();return 1})()"); await pg.wait_for_timeout(300)
        note('Interaction','Invoice import progress','Captured' if caps else 'Not captured (finished before first frame)',f'processing frames: {caps}')
        # failure: a non-PDF file
        await ev("""(()=>{window.__bad=Date.now();(async()=>{const f=new File([new Blob(['not a pdf'])],'broken.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};try{await LI.upGo();window.__badDone=Date.now();}catch(e){window.__badErr=String(e);}})();return 1})()""")
        await pg.wait_for_timeout(2500)
        await shot(pg,'06_Interaction_States','FLEET_Invoices_ImportProgress_Failure_2s.png','FLEET','Invoices','Import progress','Unreadable PDF, 2.5 s after start')
        await pg.wait_for_timeout(15000)
        st=await ev("JSON.stringify({busy:!!LI.busy,done:window.__badDone?window.__badDone-window.__bad:null,err:window.__badErr||null,msg:(document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-msg')||{}).innerText||''})")
        await shot(pg,'06_Interaction_States','FLEET_Invoices_ImportProgress_Failure_17s.png','FLEET','Invoices','Import progress','Unreadable PDF, 17 s after start',bug='BUG-IMPORT-HANG?',desc=st)
        note('Interaction','Invoice import of an unreadable PDF','Tested',st)
        if await ev("!![...document.querySelectorAll('.wod-ov')].find(o=>/Claude/.test(o.innerText))"):
            await shot(pg,F,'FLEET_Invoices_UnreadablePDF_ReadWithAI_Prompt.png','FLEET','Invoices','Read with Claude AI? dialog','Shown for an unreadable PDF')
            await ev("(()=>{const o=[...document.querySelectorAll('.wod-ov')].find(o=>/Claude/.test(o.innerText));const b=o&&[...o.querySelectorAll('button')].find(b=>/^no$/i.test(b.innerText.trim()));b&&b.click();return 1})()"); await pg.wait_for_timeout(1500)
            note('Interaction','Unreadable PDF','Tested','The upload waits on a "Read with Claude AI?" question; answered No in the test. Status after No: '+await ev("JSON.stringify({busy:!!LI.busy,msg:(document.querySelector('.mdi-child[data-mdi-key=leaseinv] .li-msg')||{}).innerText||''})"))
        note('Interaction','Invoice import cancellation','Not tested','No cancel control was found in the upload flow (LI.upGo has no cancel path).')
        await closeall(pg,ev)
        # ---------- top-right panels ----------
        for bid,name in [('v60Gear','Settings'),('v65Bell','Reminders'),('v52Help','SoftwareUpdate')]:
            await safe(name,pg.click('#'+bid,timeout=2000)); await pg.wait_for_timeout(700)
            await shot(pg,F,f'MAIN_{name}_Panel.png','(top bar)',name,name+' panel','Open')
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300); await closeall(pg,ev)
        # quit confirmation
        await safe('quit',ev("(()=>{TMSV11.requestQuit();return 1})()")); await pg.wait_for_timeout(500)
        await shot(pg,F,'MAIN_Quit_Confirmation.png','(top bar)','Quit','Quit confirmation','Open')
        await safe('quitno',ev("(()=>{const b=document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmNo');b&&b.click();return 1})()")); await pg.wait_for_timeout(300)
        # ---------- Work orders: record form, delete confirmation, files ----------
        await openm(pg,ev,'fleet','workorders',1400,700,60,170)
        wid=await ev("(db.workorders[0]||{}).id||''")
        if wid:
            await ev(f"(()=>{{v9OpenWO('{wid}');return 1}})()"); await pg.wait_for_timeout(900)
            await shot(pg,F,'FLEET_WorkOrders_Record_Form.png','FLEET','Work Orders','Work order record window','Existing record open (editable form)')
            await safe('files',ev(f"(()=>{{TMSV10.files('{wid}');return 1}})()")); await pg.wait_for_timeout(800)
            await shot(pg,F,'FLEET_WorkOrders_Files_Attachments.png','FLEET','Work Orders','Files & Media','Attachment viewer for a work order')
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','workorders',1400,700,60,170)
        await safe('new wo',ev("(()=>{const b=[...mdiWindows.get('workorders').pane.querySelectorAll('button')].find(b=>/new|add/i.test(b.title||b.innerText));b&&b.click();return 1})()")); await pg.wait_for_timeout(900)
        await shot(pg,F,'FLEET_WorkOrders_New_Record_Form.png','FLEET','Work Orders','New work order form','Create form')
        await safe('esc on new form',pg.keyboard.press('Escape')); await pg.wait_for_timeout(500)
        await shot(pg,F,'FLEET_WorkOrders_New_Form_AfterEsc.png','FLEET','Work Orders','New work order form','After pressing Esc (unsaved changes check)')
        await closeall(pg,ev)
        # Estimates saved list / preview
        await openm(pg,ev,'fleet','estimates',1300,720,60,170)
        await safe('svb',pg.click('.mdi-child[data-mdi-key=estimates] .est-host .svb',timeout=2000)); await pg.wait_for_timeout(400)
        await shot(pg,F,'FLEET_Estimates_SavedList_Open.png','FLEET','Estimates','Saved estimates list','Dropdown open')
        await pg.keyboard.press('Escape'); await closeall(pg,ev)
        # Maintenance reports filters / period dropdown
        await openm(pg,ev,'fleet','maintreports',1500,760,40,160)
        await shot(pg,'02_All_Modules/Fleet/Maintenance_Reports','FLEET_MaintenanceReports_Light_Default_Tab.png','FLEET','Maintenance Reports','Maintenance Reports','Default tab')
        tabs=json.loads(await ev("JSON.stringify([...mdiWindows.get('maintreports').pane.querySelectorAll('.v33tabs button,.v33tabs .v33tab,[data-tab]')].filter(b=>b.offsetParent).map(b=>b.innerText.trim()).filter(Boolean).slice(0,8))"))
        for i,tn in enumerate(tabs):
            await ev(f"(()=>{{const bs=[...mdiWindows.get('maintreports').pane.querySelectorAll('.v33tabs button,.v33tabs .v33tab,[data-tab]')].filter(b=>b.offsetParent&&b.innerText.trim());bs[{i}]&&bs[{i}].click();return 1}})()"); await pg.wait_for_timeout(800)
            await shot(pg,'02_All_Modules/Fleet/Maintenance_Reports',f'FLEET_MaintenanceReports_Tab_{i+1}_{re.sub("[^A-Za-z0-9]+","_",tn)[:30]}.png','FLEET','Maintenance Reports','Maintenance Reports',f'Tab: {tn}')
        await closeall(pg,ev)
        # Ctrl+F behaviour, Esc on a module, keyboard
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await pg.keyboard.press('Control+f'); await pg.wait_for_timeout(300)
        foc=await ev("(()=>{const a=document.activeElement;return a?(a.tagName+' '+(a.className||'')+' '+(a.placeholder||'')):''})()")
        await shot(pg,'06_Interaction_States','FLEET_Invoices_CtrlF.png','FLEET','Invoices','Invoices','After Ctrl+F',desc='Focus: '+foc)
        note('Interaction','Ctrl+F in Invoices','Tested','focused element: '+foc)
        await pg.mouse.click(400,600); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        note('Interaction','Esc in Invoices window (no popup open)','Tested','window still open: '+str(await ev("mdiWindows.has('leaseinv')")))
        # selection states on invoices table
        r=pg.locator('.mdi-child[data-mdi-key=leaseinv] table.li-tb tbody tr').nth(1)
        if await r.count():
            await r.hover(); await pg.wait_for_timeout(200)
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_Hover.png','FLEET','Invoices','Invoices','Row hover')
            await r.click(); await pg.wait_for_timeout(300)
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_Selected.png','FLEET','Invoices','Invoices','Row selected')
            await r.click(); await pg.wait_for_timeout(500)
            sel=await ev("document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] tr.li-sel').length")
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_ClickAgain.png','FLEET','Invoices','Invoices','Clicked selected row again',desc=f'selected rows after second click: {sel}')
            note('Interaction','Click a selected row again (deselect)','Tested',f'selected rows after second click: {sel}')
            await r.click(); await pg.wait_for_timeout(300); await pg.mouse.click(700,560); await pg.wait_for_timeout(300)
            sel2=await ev("document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] tr.li-sel').length")
            note('Interaction','Click empty space under the table to clear the selection','Tested',f'selected rows after: {sel2}')
            await r.dblclick(); await pg.wait_for_timeout(800)
            note('Interaction','Double-click an invoice line','Tested','active window after: '+str(await ev("typeof mdiActive!=='undefined'?mdiActive:''")))
            await shot(pg,'06_Interaction_States','FLEET_Invoices_Row_DoubleClick.png','FLEET','Invoices','Invoices','After double-click on a line')
            await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(200)
            note('Interaction','Arrow keys in Invoices','Tested','selected rows: '+str(await ev("JSON.stringify([...document.querySelectorAll('.mdi-child[data-mdi-key=leaseinv] tr.li-sel')].map(r=>r.dataset.k))")))
        # focus state of search
        await safe('focus',pg.click('.mdi-child[data-mdi-key=leaseinv] input.li-q')); await pg.wait_for_timeout(200)
        await shot(pg,'06_Interaction_States','FLEET_Invoices_Search_Focused.png','FLEET','Invoices','Invoices','Search field focused')
        await pg.keyboard.type('585'); await pg.wait_for_timeout(600)
        await shot(pg,'06_Interaction_States','FLEET_Invoices_Search_Typed.png','FLEET','Invoices','Invoices','Search "585"')
        await closeall(pg,ev)
        # multiple windows + minimize/restore
        for k,x in [('leaseinv',40),('aaarep',260),('maintreports',480),('workorders',700)]:
            await openm(pg,ev,'fleet',k,1000,560,x,160+x//4)
        await shot(pg,'06_Interaction_States','MAIN_Multiple_Windows_Open.png','FLEET','(several)','4 windows','Several windows open at once')
        await pg.click(".mdi-child[data-mdi-key=aaarep] .mdi-title-actions button[data-action=min]"); await pg.wait_for_timeout(500)
        await shot(pg,'06_Interaction_States','MAIN_Window_Minimized.png','FLEET','AAA Lease Reports','Minimized','AAA Lease Reports minimized (where does it go?)')
        note('Window management','Minimize','Tested','minimized window element visible: '+str(await ev("(()=>{const w=mdiWindows.get('aaarep');return w?getComputedStyle(w.el).display+' '+w.el.className:'none'})()")))
        await closeall(pg,ev)
        # dark mode popups
        await ev("(()=>{v14ApplyTheme('dark');return 1})()"); await pg.wait_for_timeout(400)
        await openm(pg,ev,'fleet','leaseinv',1200,620,100,200)
        await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(700)
        r=pg.locator('.mdi-child[data-mdi-key=leaseinv] table.li-tb tbody tr').nth(1); await r.click(); await pg.wait_for_timeout(200)
        await r.nth(0).hover() if False else None
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(400)
        await shot(pg,'05_Dark_Mode','FLEET_Invoices_Dark_SelectedRow_Dropdown.png','FLEET','Invoices','Invoices','Dark: selected row + invoice dropdown',theme='Dark')
        await pg.keyboard.press('Escape'); await closeall(pg,ev)
        await openm(pg,ev,'fleet','aaarep',1500,820,40,160)
        await ev("(()=>{TMSV42.set('view','detailed');TMSV42.set('tab','all');return 1})()"); await pg.wait_for_timeout(700)
        await shot(pg,'05_Dark_Mode','FLEET_AAALease_Dark_Detailed_AllOwners.png','FLEET','AAA Lease Reports','AAA Lease Reports','Dark: detailed, all owners',theme='Dark')
        k=await ev("(()=>{const e=[...aaaRepD.idx.values()].find(e=>e.src==='wo');return e?e.key:''})()")
        if k:
            await ev(f"(()=>{{TMSV42.cls('{k}');return 1}})()"); await pg.wait_for_timeout(700)
            await shot(pg,'05_Dark_Mode','FLEET_AAALease_Dark_Classification.png','FLEET','AAA Lease Reports','Classify expense dialog','Dark dialog',theme='Dark')
            await pg.keyboard.press('Escape')
        await closeall(pg,ev)
        await openm(pg,ev,'fleet','workorders',1400,700,60,170)
        wid=await ev("(db.workorders[0]||{}).id||''")
        if wid:
            await ev(f"(()=>{{v9OpenWO('{wid}');return 1}})()"); await pg.wait_for_timeout(900)
            await shot(pg,'05_Dark_Mode','FLEET_WorkOrders_Dark_Record_Form.png','FLEET','Work Orders','Work order record','Dark: form',theme='Dark')
        await closeall(pg,ev)
        await safe('bell dark',pg.click('#v65Bell',timeout=2000)); await pg.wait_for_timeout(600)
        await shot(pg,'05_Dark_Mode','MAIN_Reminders_Dark.png','(top bar)','Reminders','Reminders panel','Dark',theme='Dark')
        await pg.keyboard.press('Escape'); await closeall(pg,ev)
        await safe('quit dark',ev("(()=>{TMSV11.requestQuit();return 1})()")); await pg.wait_for_timeout(500)
        await shot(pg,'05_Dark_Mode','MAIN_Quit_Confirmation_Dark.png','(top bar)','Quit','Confirmation dialog','Dark',theme='Dark')
        await safe('quitno',ev("(()=>{const b=document.querySelector('#v11ConfirmShade:not([hidden]) #v11ConfirmNo');b&&b.click();return 1})()"))
        note('Not testable here','Native date pickers, native <select> lists, native tooltips (title attributes), browser print preview','Not captured','These are drawn by the browser/OS outside the page and do not appear in page screenshots in headless Chrome.')
        json.dump({'notes':NOTES,'errors':errs[-40:]},open(LOG,'w'),indent=1)
        await b.close()
        # ---------- resolutions and scaling ----------
        for (w,h,dsf,lab) in [(1280,720,1,'1280x720'),(1366,768,1,'1366x768'),(1920,1080,1,'1920x1080'),(2560,1440,1,'2560x1440'),(1536,864,1.25,'1920x1080_at_125pct'),(1280,720,1.5,'1920x1080_at_150pct')]:
            b,pg,ev,errs=await boot(p,w,h,dsf)
            await ev("(()=>{setRibbon('fleet');return 1})()"); await pg.wait_for_timeout(300)
            await shot(pg,'04_Window_Resizing/Resolutions',f'MAIN_Fleet_{lab}.png','FLEET','(ribbon)','Main window','Fleet ribbon',res=lab,desc=f'viewport {w}x{h} css px, device scale {dsf}')
            for k in ['leaseinv','aaarep','maintreports','workorders']:
                await ev(f"(()=>{{mdiOpen('{k}');return 1}})()"); await pg.wait_for_timeout(1000)
                m=json.loads(await ev(f"""(()=>{{const w=mdiWindows.get('{k}');if(!w)return 'null';const r=w.el.getBoundingClientRect(),d=mdiDesktop().getBoundingClientRect();return JSON.stringify([Math.round(r.width),Math.round(r.height),Math.round(r.right-d.right),Math.round(r.bottom-d.bottom)])}})()"""))
                await shot(pg,'04_Window_Resizing/Resolutions',f'FLEET_{k}_{lab}.png','FLEET',k,k,'Default open size',res=lab,desc=f'window {m[0]}x{m[1]}; overflow past workspace right/bottom: {m[2]}/{m[3]} px')
                note('Resolution',f'{k} at {lab}','Captured',f'window {m[0]}x{m[1]}, past workspace right={m[2]} bottom={m[3]}')
                await ev(f"(()=>{{const w=mdiWindows.get('{k}');w&&w.el.querySelector('.mdi-title-actions button[data-action=close]').click();return 1}})()"); await pg.wait_for_timeout(300)
            await b.close()
        json.dump({'notes':NOTES},open(LOG,'w'),indent=1)
if __name__=="__main__": asyncio.run(main())
