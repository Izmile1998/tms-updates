"""Audit: real exports from report windows. Captures file downloads, clipboard pictures/tables and print calls."""
import asyncio, json, os, re, base64
from apop import boot, openm, closeall
PK='C:/Users/USER/Desktop/PCS/audit/PKG/07_Exports'; LOG='C:/Users/USER/Desktop/PCS/audit/exports_log.json'
OUT=[]
HOOK="""(()=>{if(window.__hk)return 1;window.__hk=1;window.__clip=[];window.__prints=0;
 const P=window.print;window.print=function(){window.__prints++;window.__printHTML=document.title;return undefined};
 const toB64=b=>new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)});
 try{navigator.clipboard.write=async items=>{for(const it of items){for(const t of it.types){const b=await it.getType(t);window.__clip.push({type:t,data:await toB64(b)});}}};
 navigator.clipboard.writeText=async t=>{window.__clip.push({type:'text/plain',data:'data:text/plain;base64,'+btoa(unescape(encodeURIComponent(t)))});};}catch(e){}
 return 1})()"""
async def run_buttons(pg,ev,key,label,sub=''):
    folder=f"{PK}/{label}"; os.makedirs(folder,exist_ok=True)
    btns=json.loads(await ev(f"""(()=>{{const w=mdiWindows.get('{key}');if(!w)return '[]';const p=w.pane||w.area||w.el;
      return JSON.stringify([...p.querySelectorAll('button,[role=button]')].filter(b=>b.offsetParent&&/excel|xlsx|pdf|picture|png|copy|print|export|download|csv/i.test((b.title||'')+' '+(b.getAttribute('aria-label')||'')+' '+(b.innerText||''))).map((b,i)=>{{b.dataset.auditExp='x'+i;return (b.title||b.getAttribute('aria-label')||b.innerText||'').trim().slice(0,60)}}))}})()"""))
    for i,t in enumerate(btns):
        await ev("(()=>{window.__clip=[];window.__prints=0;return 1})()")
        name=re.sub(r'[^A-Za-z0-9]+','_',f"{label}_{sub}_{t}").strip('_')[:90]
        got=[]
        try:
            async with pg.expect_download(timeout=4000) as dl:
                await ev(f"(()=>{{const b=document.querySelector('[data-audit-exp=x{i}]');b&&b.click();return 1}})()")
            d=await dl.value; fn=name+'__'+d.suggested_filename.replace(' ','_'); await d.save_as(f"{folder}/{fn}"); got.append(fn)
        except Exception: pass
        await pg.wait_for_timeout(1500)
        # menus that open after the click (format choices)
        menu=json.loads(await ev("""(()=>{const m=[...document.querySelectorAll('.fm-menu:not([hidden]) button,.aaa-menu button,.v33-menu button,.li-xm button,#aaaPop button')].filter(b=>b.offsetParent);return JSON.stringify(m.map(b=>b.innerText.trim()).slice(0,8))})()"""))
        clip=json.loads(await ev("JSON.stringify(window.__clip)")); prints=await ev("window.__prints")
        for j,c in enumerate(clip):
            ext={'image/png':'png','text/html':'html','text/plain':'txt'}.get(c['type'],'bin')
            fn=f"{name}__clipboard_{j}.{ext}"; open(f"{folder}/{fn}",'wb').write(base64.b64decode(c['data'].split(',',1)[1])); got.append(fn)
        OUT.append({'module':label,'view':sub,'button':t,'files':got,'print_called':prints,'menu_after_click':menu})
        print(label,sub,'|',t,'|',got,'| print' if prints else '','| menu:',menu,flush=True)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        await ev("(()=>{document.querySelectorAll('#v11ConfirmShade:not([hidden]) #v11ConfirmNo').forEach(b=>b.click());return 1})()")
        # click menu items too
        for mi,mt in enumerate(menu):
            await ev("(()=>{window.__clip=[];window.__prints=0;return 1})()")
            await ev(f"(()=>{{const b=document.querySelector('[data-audit-exp=x{i}]');b&&b.click();return 1}})()"); await pg.wait_for_timeout(500)
            got=[]
            try:
                async with pg.expect_download(timeout=5000) as dl:
                    await ev(f"""(()=>{{const m=[...document.querySelectorAll('.fm-menu:not([hidden]) button,.aaa-menu button,.v33-menu button,.li-xm button,#aaaPop button')].filter(b=>b.offsetParent);m[{mi}]&&m[{mi}].click();return 1}})()""")
                d=await dl.value; fn=name+'__'+re.sub(r'[^A-Za-z0-9]+','_',mt)[:20]+'__'+d.suggested_filename.replace(' ','_'); await d.save_as(f"{folder}/{fn}"); got.append(fn)
            except Exception: pass
            await pg.wait_for_timeout(1200)
            clip=json.loads(await ev("JSON.stringify(window.__clip)"))
            for j,c in enumerate(clip):
                ext={'image/png':'png','text/html':'html','text/plain':'txt'}.get(c['type'],'bin')
                fn=f"{name}__{re.sub(r'[^A-Za-z0-9]+','_',mt)[:20]}__clipboard_{j}.{ext}"; open(f"{folder}/{fn}",'wb').write(base64.b64decode(c['data'].split(',',1)[1])); got.append(fn)
            OUT.append({'module':label,'view':sub,'button':t+' → '+mt,'files':got,'print_called':await ev("window.__prints")})
            print(label,sub,'|',t,'→',mt,'|',got,flush=True)
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        ctx=pg.context
        await ctx.grant_permissions(['clipboard-read','clipboard-write'])
        async def rt(route):
            u=route.request.url
            if 'html2canvas' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/html2canvas/dist/html2canvas.min.js',content_type='application/javascript')
            if 'jspdf' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/jspdf/dist/jspdf.umd.min.js',content_type='application/javascript')
            return await route.fallback()
        await pg.route('**/*{html2canvas,jspdf}*',rt)
        await ev(HOOK)
        # AAA Lease Reports: summary & detailed, each owner tab
        await openm(pg,ev,'fleet','aaarep',1500,820,40,160)
        await ev("(()=>{const p=aaaP();p.preset='lastmonth';aaaPSave();return 1})()")
        for view in ['summary','detailed']:
            for tab in ['all','dilmurod','shorustam']:
                await ev(f"(()=>{{TMSV42.set('view','{view}');TMSV42.set('tab','{tab}');return 1}})()"); await pg.wait_for_timeout(700)
                await run_buttons(pg,ev,'aaarep','AAA_Lease_Reports',f'{view}_{tab}')
        await closeall(pg,ev)
        for key,lab in [('maintreports','Maintenance_Reports'),('invreports','Invoice_Reports'),('tollreports','Toll_Reports'),('fuelreports','Fuel_Reports'),('leaseinv','Invoices'),('safetyreports','Safety_Reports'),('hrreports','HR_Reports'),('accountingreports','Accounting_Reports')]:
            try:
                await openm(pg,ev,'fleet',key,1500,800,40,160)
                if not await ev(f"mdiWindows.has('{key}')"):
                    OUT.append({'module':lab,'button':'(window did not open)','files':[]}); continue
                await run_buttons(pg,ev,key,lab,'default')
            except Exception as ex:
                OUT.append({'module':lab,'button':'(error)','files':[],'error':str(ex)[:200]}); print('ERR',lab,ex)
            await closeall(pg,ev)
        json.dump(OUT,open(LOG,'w'),indent=1)
        await b.close()
if __name__=='__main__': asyncio.run(main())
