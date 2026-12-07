import asyncio,json,subprocess,os,re,time
from base import *
from pdf2 import LOGO
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
OUT='C:/Users/USER/Desktop/PCS/work/pdf936/'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
MAKE=r"""async(nParts,longLabor,font,style,hdr)=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current),C=EstimateCore,U=C.uid;
  e.customer='Straight Line Freight\nDispatch: (321) 555-0144';e.vehTitle='Unit 4412 — 2019 Volvo VNL';e.vehDetail='VIN: 4V4NC9EH5KN212345';e.comTitle='Customer Comments';e.comments='Driver reports grinding on brake application.';
  const items=Array.from({length:nParts},(_,i)=>({id:U(),t:'Part',d:'brake chamber 30/30 kit, part no. BK-'+(1000+i)+(i%7===0?' (with gaskets, clamps and dust boot)':''),p:(12.5+i%40).toFixed(2),q:1+(i%3)}));
  const secs=[];for(let i=0;i<items.length;i+=25)secs.push({id:U(),title:'Repair '+(secs.length+1),tax:6.25,items:items.slice(i,i+25)});
  if(longLabor)secs[0].items.push({id:U(),t:'Labor',d:Array.from({length:longLabor},(_,i)=>'Step '+(i+1)+': removed, inspected, cleaned and refitted the assembly, torqued to spec and road tested.').join(' '),h:6.5,r:155});
  secs[secs.length-1].items.push({id:U(),t:'Fee',d:'Shop supplies',a:25});
  e.sections=secs;const t=S.templates.find(x=>x.id===e.templateId);t.theme.font=font;t.theme.sectionStyle=style;t.theme.headerLayout=hdr;t.theme=C.normalizeTheme(t.theme);
  await estAdapter().save(S);Object.keys(localStorage).filter(k=>k.startsWith('estmaker-draft-')).forEach(k=>localStorage.removeItem(k));EST.ui.mode='edit';estMount(true);return 1}"""
async def dl(pg,kind,name):
    t0=time.time()
    async with pg.expect_download(timeout=900000) as d:
        if kind=='text': await pg.locator(H+' .top .pdfb').click()
        else:
            await pg.locator(H+' .top .pdfc').click(); await pg.wait_for_timeout(150); await pg.locator(H+' .pdfm [data-g=pdfp]').click()
    dd=await d.value; await dd.save_as(OUT+name); return time.time()-t0
def info(f):
    pages=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',OUT+f],capture_output=True,text=True).stdout).group(1))
    txt=subprocess.run(['pdftotext','-layout',OUT+f,'-'],capture_output=True,text=True).stdout
    return pages,txt,os.path.getsize(OUT+f)
async def main():
    os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900)
        await openEst(pg,ev)
        logo=await ev(LOGO); await pg.evaluate("l=>{window.__logo=l}",logo)
        await ev("(()=>{const S=EST.ed.getState();S.settings.co={name:'Westmore Transportation LLC',street:'2150 Commerce Park Dr',csz:'Orlando, FL 32819',phone:'(407) 987-4555',email:'service@westmoretransportationllc.com',web:''};S.settings.logo=window.__logo;estAdapter().save(S);estMount(true);return 1})()"); await pg.wait_for_timeout(700)
        rows=[]
        import sys
        cases=[c for c in [('1 page',6,0,'Roboto','boxed','logo-left'),('6 pages',95,30,'Roboto','boxed','logo-left'),('20 pages',470,40,'Roboto','boxed','logo-left'),('serif font',20,8,'Tinos (Times)','flat','title-left')] if c[0] in sys.argv[1:]]
        for label,np,ll,font,style,hdr in cases:
            await ev("(()=>{if(EST.ed.mode()==='edit')document.querySelector('.est-host .top [data-g=back]').click();return 1})()"); await pg.wait_for_timeout(300)
            await pg.locator(H+' .top .use').click(); await pg.wait_for_timeout(500)
            await pg.evaluate("([m,a])=>window.__ev('('+m+')('+a.map(x=>JSON.stringify(x)).join(',')+')')",[MAKE,[np,ll,font,style,hdr]]); await pg.wait_for_timeout(2500)
            ed=await ev("(()=>{const S=EST.ed.getState(),e=S.estimates.find(x=>x.id===S.current);return {grand:EstimateCore.totals(e,S.settings).grand,bar:document.querySelector('.est-host .sbt').textContent,pages:document.querySelectorAll('.est-host .ex-pg').length,num:e.number}})()")
            tt=await dl(pg,'text',f'Text PDF - {label}.pdf')
            if label=='20 pages': tp=None; P2,S2=ed['pages'],None
            else: tp=await dl(pg,'picture',f'Picture PDF - {label}.pdf'); P2,T2,S2=info(f'Picture PDF - {label}.pdf')
            P1,T1,S1=info(f'Text PDF - {label}.pdf')
            rows.append((label,ed['pages'],P1,S1,round(tt,1),P2,S2,tp and round(tp,1)))
            ok(f'{label}: page count same as preview (text and picture)', P1==ed['pages']==P2, (ed['pages'],P1,P2))
            ok(f'{label}: total {ed["bar"]} in the text PDF and searchable', ed['bar'] in T1)
            ok(f'{label}: every page numbered', T1.count('Page ')==P1)
            ok(f'{label}: a part number on the last page can be found (Ctrl+F)', ('BK-'+str(1000+np-1)) in T1)
        print('\nsize/time table: label | preview pages | text pages, bytes, s | picture pages, bytes, s')
        for r in rows: print('  ',r)
        json.dump(rows,open(OUT+'sizes-'+'-'.join(sys.argv[1:]).replace(' ','')+'.json','w'))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:6])
        print('SUMMARY',sum(R.values()),'/',len(R))
        await b.close()
asyncio.run(main())
