"""Audit crawler: opens every ribbon module of the real app build and records screenshots + measurements.
usage: python3 acrawl.py <theme light|dark> <data empty|populated> <full 0|1>"""
import asyncio, json, sys, os, re, time
from base import *
from aaaseed import SEED
from invmin import MK
THEME,DATA,FULL=sys.argv[1],sys.argv[2],sys.argv[3]=='1'
PK='C:/Users/USER/Desktop/PCS/audit/PKG'; IDX='C:/Users/USER/Desktop/PCS/audit/index.jsonl'; MET='C:/Users/USER/Desktop/PCS/audit/modules_%s_%s.jsonl'%(THEME,DATA)
VW,VH=1920,1080
def slug(s): return re.sub(r'[^A-Za-z0-9]+','_',s.replace('&amp;','and').replace('&','and')).strip('_')
def idx(**k):
    with open(IDX,'a') as f: f.write(json.dumps(k)+'\n')
async def shot(pg,folder,name,**meta):
    os.makedirs(PK+'/'+folder,exist_ok=True); path=PK+'/'+folder+'/'+name
    await scrub(pg); await pg.screenshot(path=path); idx(file=name,folder=folder,theme=THEME.title(),resolution=f'{VW}x{VH}',**meta); return path
ROWS=[]
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,VW,VH); await clean(pg)
        dialogs=[]
        pg.on('dialog',lambda d:(dialogs.append(d.message[:200]),asyncio.ensure_future(d.dismiss())))
        if DATA=='populated':
            await ev(SEED()); await ev(MK)
            await ev("""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,500));return 1})()""")
            await pg.wait_for_timeout(500); await ev(ANON)
        if THEME=='dark': await ev("(()=>{v14ApplyTheme('dark');return 1})()"); await pg.wait_for_timeout(500)
        rib=json.load(open('C:/Users/USER/Desktop/PCS/ribbon.json'))
        # main interface screenshots
        for t in rib:
            if not t['vis']: continue
            await ev(f"(()=>{{setRibbon('{t['tab']}');return 1}})()"); await pg.wait_for_timeout(400)
            if os.path.exists(PK+'/'+('01_Main_Interface' if THEME=='light' else '05_Dark_Mode/Main_Interface')+'/'+f"MAIN_{t['label']}_{THEME.title()}_{'Populated' if DATA=='populated' else 'Empty'}.png"): continue
            if DATA=='populated' or t['tab']=='home':
                await shot(pg,'01_Main_Interface' if THEME=='light' else '05_Dark_Mode/Main_Interface',f"MAIN_{t['label']}_{THEME.title()}_{'Populated' if DATA=='populated' else 'Empty'}.png",tab=t['label'],module='(ribbon)',window='Main window',state='Ribbon tab',dims=f'{VW}x{VH}',bug='',desc=f"{t['label']} ribbon tab and empty workspace")
        for t in rib:
            if not t['vis']: continue
            for g in t['groups']:
                for ii,label in enumerate(g['items']):
                  done=set()
                  try: done={(json.loads(l)['tab'],json.loads(l)['module']) for l in open(MET)}
                  except Exception: pass
                  if (t['label'],label) in done: continue
                  try:
                    await one(pg,ev,errs,dialogs,t,g,ii,label)
                  except Exception as ex:
                    rec={'tab':t['label'],'group':g['group'],'module':label,'theme':THEME,'data':DATA,'error':'crawler error: '+str(ex)[:300]}
                    open(MET,'a').write(json.dumps(rec)+'\n'); print('ERR',label,str(ex)[:200],flush=True)
                    try: await ev("(()=>{[...mdiWindows.values()].forEach(w=>{try{w.el.querySelector('.mdi-title-actions button[data-action=close]').click()}catch(e){}});return 1})()")
                    except Exception: pass
        await b.close()
async def one(pg,ev,errs,dialogs,t,g,ii,label):
                    mod=slug(label); tab=t['label'].title(); folder=(f'02_All_Modules/{tab}/{mod}' if THEME=='light' else f'05_Dark_Mode/{tab}')
                    rec={'tab':t['label'],'group':g['group'],'module':label,'theme':THEME,'data':DATA}
                    await ev(f"(()=>{{setRibbon('{t['tab']}');return 1}})()"); await pg.wait_for_timeout(250)
                    before=json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")); e0=len(errs); d0=len(dialogs)
                    sel=f".ribbon-item[data-group=\"{g['group']}\"][data-index=\"{ii}\"]"
                    t0=time.time()
                    try: await pg.click(sel,timeout=3000)
                    except Exception as ex: rec['error']='click failed: '+str(ex)[:120]; ROWS.append(rec); open(MET,'a').write(json.dumps(rec)+'\n'); return
                    # wait for a new window with content
                    newk=[]; 
                    for _ in range(60):
                        await pg.wait_for_timeout(50)
                        ks=json.loads(await ev("JSON.stringify([...mdiWindows.keys()])")); newk=[k for k in ks if k not in before]
                        if newk:
                            ok=await ev(f"(()=>{{const w=mdiWindows.get('{newk[-1]}');const p=w&&(w.pane||w.area||w.el);return !!(p&&(p.innerText.trim().length>0||p.querySelector('canvas,iframe,img')))}})()")
                            if ok: break
                    rec['open_ms']=round((time.time()-t0)*1000); await pg.wait_for_timeout(700)
                    rec['windows']=newk; rec['dialogs']=dialogs[d0:]
                    key=newk[-1] if newk else None
                    if not key:
                        # maybe an existing window was focused (same module already open) or a dialog
                        act=await ev("typeof mdiActive!=='undefined'?mdiActive:''"); rec['active']=act
                        await shot(pg,folder,f"{t['label']}_{mod}_{THEME.title()}_{DATA.title()}_Default.png",tab=t['label'],module=label,window=act or '(no window)',state='Default after ribbon click'+(' — dialog: '+dialogs[-1] if dialogs[d0:] else ''),dims=f'{VW}x{VH}',bug='',desc='No new window opened by this button' if not act else 'Existing window focused')
                        rec['errs']=errs[e0:]; ROWS.append(rec); open(MET,'a').write(json.dumps(rec)+'\n')
                        await ev("(()=>{document.querySelectorAll('#v11ConfirmShade:not([hidden]) #v11ConfirmNo').forEach(b=>b.click());return 1})()")
                        return
                    W=f"((w=>{{w=w||{{el:document.createElement('div')}};if(!w.pane)w.pane=w.area||w.el.querySelector('.mdi-content')||w.el;return w}})(mdiWindows.get('{key}')))"
                    rec['title']=await ev(f"(()=>{{const w={W};return (w.el.querySelector('.mdi-title-text')||{{}}).innerText||''}})()")
                    rec['size']=json.loads(await ev(f"JSON.stringify([{W}.el.offsetWidth,{W}.el.offsetHeight])"))
                    st='Populated' if DATA=='populated' else 'Empty'
                    await shot(pg,folder,f"{t['label']}_{mod}_{THEME.title()}_{st}_Normal.png",tab=t['label'],module=label,window=rec['title'],state=f'{st} data, default size',dims='%sx%s'%tuple(rec['size']),bug='',desc=f'{label} as it opens')
                    if FULL:
                        # subtabs / views
                        subs=json.loads(await ev(f"""(()=>{{const w={W};const bs=[...w.pane.querySelectorAll('.v33tabs button,.v33tabs .v33tab,[role=tab],.li-tabs button,.aaa-seg button,.v92-tabs button,.seg button,.tabbar button')].filter(b=>b.offsetParent&&b.innerText.trim());return JSON.stringify(bs.map(b=>b.innerText.trim()).slice(0,10))}})()"""))
                        rec['subtabs']=subs
                        for si,sn in enumerate(subs):
                            try:
                                await ev(f"""(()=>{{const w={W};const bs=[...w.pane.querySelectorAll('.v33tabs button,.v33tabs .v33tab,[role=tab],.li-tabs button,.aaa-seg button,.v92-tabs button,.seg button,.tabbar button')].filter(b=>b.offsetParent&&b.innerText.trim());if(bs[{si}])bs[{si}].click();return 1}})()"""); await pg.wait_for_timeout(700)
                                await shot(pg,folder,f"{t['label']}_{mod}_{THEME.title()}_Subtab_{si+1}_{slug(sn)[:30]}.png",tab=t['label'],module=label,window=rec['title'],state=f'Subtab / view: {sn}',dims='%sx%s'%tuple(rec['size']),bug='',desc=f'{label} — {sn}')
                            except Exception as ex: pass
                        # maximized
                        try:
                            await pg.click(f".mdi-child[data-mdi-key=\"{key}\"] .mdi-title-actions button[data-action=max]",timeout=2000); await pg.wait_for_timeout(600)
                            await shot(pg,'04_Window_Resizing/'+tab,f"{t['label']}_{mod}_{THEME.title()}_Maximized.png",tab=t['label'],module=label,window=rec['title'],state='Maximized',dims=f'{VW}x{VH-110}',bug='',desc='Maximized inside the 1920x1080 workspace')
                            await pg.click(f".mdi-child[data-mdi-key=\"{key}\"] .mdi-title-actions button[data-action=max]",timeout=2000); await pg.wait_for_timeout(400)
                        except Exception as ex: rec['max_err']=str(ex)[:100]
                        # minimum size
                        await ev(f"(()=>{{const w={W};mdiSetRect(w,{{left:30,top:30,width:{rec['size'][0]},height:{rec['size'][1]}}});return 1}})()"); await pg.wait_for_timeout(300)
                        try:
                            gb=await pg.locator(f".mdi-child[data-mdi-key=\"{key}\"] .mdi-resize.se").bounding_box()
                            await pg.mouse.move(gb['x']+gb['width']/2,gb['y']+gb['height']/2); await pg.mouse.down(); await pg.mouse.move(60,60,steps=10); await pg.mouse.up()
                        except Exception as ex: rec['grip_err']=str(ex)[:80]
                        await pg.wait_for_timeout(700)
                        m=json.loads(await ev(f"""(()=>{{const w={W},el=w.el,r=el.getBoundingClientRect(),p=w.pane;
                          const sc=[...p.querySelectorAll('*')].filter(x=>{{const cs=getComputedStyle(x);return (cs.overflowX==='auto'||cs.overflowX==='scroll')&&x.scrollWidth>x.clientWidth+2&&x.clientWidth>0;}});
                          const out=[...p.querySelectorAll('button,select,input,a')].filter(x=>{{const b=x.getBoundingClientRect();return b.width>0&&(b.right>r.right+1||b.bottom>r.bottom+1);}});
                          const wrapped=[...p.querySelectorAll('.li-top,.v92-tb-bar,.v33e-bar,.aaa-tb,.toolbar,.v92-bar')].filter(t=>t.offsetHeight>60).length;
                          return JSON.stringify({{min:[el.offsetWidth,el.offsetHeight],hscroll:sc.length,hidden_controls:out.length,hidden_names:out.slice(0,6).map(x=>(x.title||x.innerText||x.placeholder||x.tagName).trim().slice(0,30)),tall_toolbars:wrapped}})}})()"""))
                        rec['min']=m
                        bug=''
                        await shot(pg,'04_Window_Resizing/'+tab,f"{t['label']}_{mod}_{THEME.title()}_MinimumSize.png",tab=t['label'],module=label,window=rec['title'],state='Smallest size reached by dragging the corner grip to the top-left',dims='%sx%s'%tuple(m['min']),bug='',desc=f"min {m['min'][0]}x{m['min'][1]}; sideways-scroll areas {m['hscroll']}; controls outside window {m['hidden_controls']}")
                        await ev(f"(()=>{{const w={W};mdiSetRect(w,{{left:30,top:30,width:{rec['size'][0]},height:{rec['size'][1]}}});return 1}})()"); await pg.wait_for_timeout(300)
                    # close
                    t1=time.time()
                    await ev(f"(()=>{{const w={W};if(w){{const b=w.el.querySelector('.mdi-title-actions button[data-action=close]');b&&b.click();}}return 1}})()")
                    for _ in range(40):
                        await pg.wait_for_timeout(50)
                        if not await ev(f"mdiWindows.has('{key}')"): break
                    rec['close_ms']=round((time.time()-t1)*1000)
                    # unsaved-changes prompt?
                    if await ev("!!document.querySelector('#v11ConfirmShade:not([hidden])')"):
                        rec['close_prompt']=await ev("document.getElementById('v11ConfirmText').textContent")
                        await ev("(()=>{const b=document.querySelector('#v11ConfirmShade #v11ConfirmYes');b&&b.click();return 1})()"); await pg.wait_for_timeout(300)
                    for k in newk[:-1]:
                        await ev(f"(()=>{{const w=mdiWindows.get('{k}');if(w){{const b=w.el.querySelector('.mdi-title-actions button[data-action=close]');b&&b.click();}}return 1}})()")
                    rec['errs']=[e for e in errs[e0:] if 'ERR_FAILED' not in e and 'unload' not in e]
                    ROWS.append(rec); open(MET,'a').write(json.dumps(rec)+'\n'); print(json.dumps(rec)[:220],flush=True)
asyncio.run(main())
