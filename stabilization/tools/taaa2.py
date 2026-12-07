import asyncio, json, subprocess, os
from base import *
O='C:/Users/USER/Desktop/PCS/work/shots941/'; P='C:/Users/USER/Desktop/PCS/work/out941/'
os.makedirs(O,exist_ok=True); os.makedirs(P,exist_ok=True)
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''),flush=True)
WO=[('056','587198',0,'PENSKE','1. TRK DRIVE LFO & LFI TIRES WORN OUT 2. TRK STEER TIRE CRACKED FROM THREAD','2026-11-03'),
('059','587198',1342.35,'BIDUR PUN','BODY REPAIR','2026-11-03'),('060','585512',620.00,'DILMUROD AKA','BODY REPAIR','2026-11-03'),
('061','643291',1647.57,'BRANDON EDWARDS','BODY REPAIR','2026-11-03'),('058','587198',0,'PENSKE','TRK FED AND WET PMs','2026-11-08'),
('088','585615',0,'PENSKE','TRUCK IS LOSING POWER','2026-11-09'),('087','587198',0,'PENSKE','FED and WET PMs','2026-11-11'),
('110','585615',651.01,'EUGENE / FLOWERS','TRUCK TOW (ABANDONED)','2026-11-13'),('189','555742',245.18,'SHORUSTAM','3 bags snow chains purchased','2026-11-13'),
('120','590184',328.49,'ANDREW DAVID','PASSENGER SIDE DRIVE TIRE LOW IN AIR','2026-11-15'),('125','587198',0,'PENSKE','RFI BRAKE SMOKING','2026-11-16'),
('051','587198',0,'PENSKE','WHEEL SEAL LEAK','2026-11-19'),('099','585615',0,'PENSKE','FED & WET PMs','2026-11-19'),
('172','588187',0,'PENSKE','COOLANT LEAK','2026-11-26'),('181','555742',1500.00,'SHORUSTAM','TRK BODY REPAIRS.','2026-11-27'),
('203','585615',0,'PENSKE','TRK CAB HEATER INOPERABLE.','2026-11-30'),
('300','159',999.99,'COMPANY','NOT AN AAA TRUCK','2026-11-20')]
TR=[('590184','3AKJHHDR2PSNS6222','Freightliner','Cascadia','2023'),('585615','4V4NC9EH1PN330330','Volvo','VNL','2023'),('588187','4V4NC9EH4PN329799','Volvo','VNL','2023'),
('585512','4V4NC9EH8PN330227','Volvo','VNL','2023'),('587198','4V4NC9EH9PN329636','Volvo','VNL','2023'),('643291','3AKJHHDR2RSLK4578','Freightliner','Cascadia','2024'),('555742','3AKJHHFG6NSNR9649','Freightliner','Cascadia','2022')]
W='.mdi-child[data-mdi-key=maintreports]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(f"""(()=>{{const W={json.dumps(WO)},T={json.dumps(TR)};db.workorders=W.map(([id,u,t,rp,is,d])=>({{id,unit:u,unitType:'Truck',status:'Completed',opened:d,completedDate:d,vendor:'Shop',problem:'Issue: '+is,responsibleParty:rp,lines:[{{d:'work',qty:1,rate:t,serviceDate:d}}]}}));
          T.forEach(([t,v,mk,md,y])=>{{const x=trucksData.find(z=>String(z.truck)===t);if(x)Object.assign(x,{{vin:v,make:mk,model:md,year:y}});else trucksData.push({{truck:t,vin:v,make:mk,model:md,year:y,status:'Active'}});}});save();return 1}})()""")
        # ribbon
        await ev("setRibbon('fleet')"); await pg.wait_for_timeout(300)
        rib=await ev("[...document.querySelectorAll('#ribbon button, .ribbon button, [class*=rib] button')].map(b=>b.textContent.trim()).join('|')")
        ok('Estimates button is back in the FLEET ribbon', 'Estimates' in rib, [x for x in rib.split('|') if x][:14])
        await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(700)
        await ev("(()=>{mdiSetRect(mdiWindows.get('maintreports'),{left:0,top:0,width:1560,height:880});return 1})()")
        await ev("TMSV33M.view('maintreports','expense')"); await ev("(()=>{if(!v31State('maintreports').xbar)TMSV33H.bar('x');return 1})()"); await ev("TMSV33E.chip('lastmonth')"); await pg.wait_for_timeout(400)
        reg=await ev(f"document.querySelectorAll('{W} #v33eTbl tbody tr').length")
        va=await ev(f"getComputedStyle(document.querySelector('{W} #v33eTbl tbody td')).verticalAlign")
        ok('Regular report unchanged (17 work orders) and cells vertically centred', reg==17 and va=='middle', (reg,va))
        await pg.locator(W+' .v33-chip:has-text("AAA Lease")').click(); await pg.wait_for_timeout(500)
        tabs=await ev(f"[...document.querySelectorAll('{W} .aaa-tab')].map(b=>b.textContent)")
        ok('AAA Lease: subtabs All / Dilmurod / Shorustam', tabs==['All Trucks',"Dilmurod Aka's Trucks","Shorustam's Trucks"], tabs)
        D=await ev("aaaData(v31State('maintreports'),'all')")
        tot={o['name']:o['total'] for o in D['owners']}
        ok('November totals (all expenses): Dilmurod $4,589.42, Shorustam $1,745.18, combined $6,334.60', tot.get('Dilmurod Aka')==4589.42 and tot.get('Shorustam')==1745.18 and D['total']==6334.60, (tot,D['total']))
        sc=await ev(f"[...document.querySelectorAll('{W} .aaa-t tfoot td.b')].map(t=>t.textContent).concat([document.querySelector('{W} .aaa-grand b').textContent])")
        ok('…shown on screen the same', sc==['$4,589.42','$1,745.18','$6,334.60'], sc)
        ok('Gross vs owner-payable: gross $6,334.60, owner-payable $2,365.18', D['gross']==6334.60 and D['payable']==2365.18, (D['gross'],D['payable']))
        trucks=[t['truck'] for o in D['owners'] for t in o['trucks']]
        ok('All 7 trucks listed in owner order, even without expenses', trucks==['590184','585615','588187','585512','587198','643291','555742'], trucks)
        t587=[t for o in D['owners'] for t in o['trucks'] if t['truck']=='587198'][0]
        ok('Truck details from the Truck Database', (t587['vin'],t587['make'],t587['model'],t587['year'])==('4V4NC9EH9PN329636','Volvo','VNL','2023'))
        t555=[t for o in D['owners'] for t in o['trucks'] if t['truck']=='555742'][0]
        ok('Each work order is one numbered expense, exact Issue and Total, by serviced date', [(e['wo'],e['issue'],e['amount']) for e in t555['entries']]==[('189','3 bags snow chains purchased',245.18),('181','TRK BODY REPAIRS.',1500.0)])
        t588=[t for o in D['owners'] for t in o['trucks'] if t['truck']=='588187'][0]
        ok('$0.00 work orders left out by default (588187 shows "No expenses")', t588['entries']==[] and 'No expenses' in await ev(f"document.querySelector('{W} .aaa-t').innerText"))
        al=await ev(f"(()=>{{const c=[...document.querySelectorAll('{W} .aaa-t td.aaa-is')],a=[...document.querySelectorAll('{W} .aaa-t td.aaa-am')];return c.length===a.length&&c.every((x,i)=>Math.abs(x.getBoundingClientRect().top-a[i].getBoundingClientRect().top)<1&&Math.abs(x.getBoundingClientRect().height-a[i].getBoundingClientRect().height)<1)}})()")
        ok('Every issue lines up with its amount', al)
        await pg.locator(W).screenshot(path=O+'1 AAA Lease - All Trucks.png')
        await ev("TMSV41.zero(true)"); await pg.wait_for_timeout(300)
        D2=await ev("aaaData(v31State('maintreports'),'all')")
        n2=[(t['truck'],len(t['entries'])) for o in D2['owners'] for t in o['trucks']]
        ok('Ticking "$0.00 work orders" shows them for reference (totals unchanged)', dict(n2)['587198']==6 and dict(n2)['588187']==1 and D2['total']==6334.60, n2)
        await ev("TMSV41.zero(false)"); await ev("TMSV41.mode('owner')"); await pg.wait_for_timeout(300)
        D3=await ev("aaaData(v31State('maintreports'),'all')")
        ok('Owner expenses only: Dilmurod $620.00 (WO 060), Shorustam $1,745.18', [o['total'] for o in D3['owners']]==[620.0,1745.18], [o['total'] for o in D3['owners']])
        await ev("TMSV41.mode('all')"); await ev("TMSV41.tab('shorustam')"); await pg.wait_for_timeout(300)
        ok('Shorustam tab shows only his truck', await ev(f"document.querySelectorAll('{W} .aaa-sec').length")==1 and '555742' in await ev(f"document.querySelector('{W} .aaa-t').innerText") and '590184' not in await ev(f"document.querySelector('{W} .aaa-scroll').innerText"))
        await ev("TMSV41.tab('all')"); await pg.wait_for_timeout(300)
        # double-click opens the work order
        nw=await ev("mdiWindows.size")
        await pg.locator(W+' .aaa-is[data-key="wo:189"]').dblclick(); await pg.wait_for_timeout(800)
        ok('Double-click an issue opens its work order', await ev("mdiWindows.size")>nw or await ev("!!document.querySelector('.mdi-child.active')&&document.querySelector('.mdi-child.active').dataset.mdiKey!=='maintreports'"), await ev("[...mdiWindows.keys()].join(',')"))
        await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(400)
        # a WO change shows at once
        await ev("(()=>{const w=db.workorders.find(x=>x.id==='120');w.lines[0].rate=350;save();v5Rerender('maintreports');return 1})()"); await pg.wait_for_timeout(300)
        ok('Changing a work order updates the report', await ev("aaaData(v31State('maintreports'),'dilmurod').total")==4610.93)
        await ev("(()=>{const w=db.workorders.find(x=>x.id==='120');w.lines[0].rate=328.49;save();v5Rerender('maintreports');return 1})()"); await pg.wait_for_timeout(300)
        # manual expenses
        await pg.locator(W+' .aaa-bar button:has-text("+ Add expense")').click(); await pg.wait_for_timeout(300)
        await pg.select_option('#ax-truck','590184'); await pg.fill('#ax-date','2026-11-01'); await pg.select_option('#ax-cat','Truck monthly payment'); await pg.fill('#ax-amt','5,119.69'); await pg.fill('#ax-note','Included monthly payments')
        await pg.screenshot(path=O+'2 Add expense.png',clip={'x':450,'y':200,'width':700,'height':520})
        await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(400)
        D4=await ev("aaaData(v31State('maintreports'),'dilmurod')")
        t590=[t for t in D4['owners'][0]['trucks'] if t['truck']=='590184'][0]
        ok('Added by hand: appears first (earliest date) and counts in the totals', t590['entries'][0]['issue']=='Truck monthly payment' and t590['total']==5448.18 and D4['total']==9709.11, (t590['total'],D4['total']))
        stored=await ev("JSON.parse(localStorage.getItem(STORE)).aaaExp")
        ok('…saved with the company data (survives a restart)', stored and stored[0]['amount']==5119.69 and stored[0]['by'])
        # duplicates
        await pg.locator(W+' .aaa-bar button:has-text("+ Add expense")').click(); await pg.wait_for_timeout(300)
        await pg.select_option('#ax-truck','590184'); await pg.fill('#ax-date','2026-11-01'); await pg.select_option('#ax-cat','Truck monthly payment'); await pg.fill('#ax-amt','5119.69')
        await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(200)
        ok('The same expense twice is refused', 'already entered' in await ev("document.querySelector('#aaaDlg .aaa-msg').textContent") and await ev("db.aaaExp.length")==1)
        await pg.fill('#ax-date','2026-11-15'); await pg.select_option('#ax-cat','Truck repairs'); await pg.fill('#ax-amt','328.49'); await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(200)
        msg=await ev("document.querySelector('#aaaDlg .aaa-msg').textContent")
        ok('An amount already in a work order of that truck is pointed out (WO #120) and needs "Save anyway"', 'Work order #120' in msg and await ev("db.aaaExp.length")==1, msg[:80])
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        # edit & remove
        mid=await ev("db.aaaExp[0].id")
        await pg.locator(W+f' .aaa-is[data-key="man:{mid}"]').dblclick(); await pg.wait_for_timeout(300)
        await pg.fill('#ax-amt','5000'); await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(300)
        ok('Double-click a hand-added expense to edit it', await ev("db.aaaExp[0].amount")==5000)
        await ev("(()=>{db.aaaExp[0].amount=5119.69;save();v5Rerender('maintreports');return 1})()")
        # outputs
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(200)
        await pg.locator(W).screenshot(path=O+'3 AAA Lease - dark.png'); await ev("document.body.classList.remove('v14-dark')")
        async def dl(js):
            async with pg.expect_download(timeout=60000) as d: await ev(js)
            v=await d.value; f=P+v.suggested_filename; await v.save_as(f); print('WIN',v.suggested_filename,await ev('document.querySelectorAll(".mdi-child").length'),await ev('signedIn'),pg.url); return f
        f=await dl("TMSV41.run('pic','all','png',document.querySelector('.mdi-child[data-mdi-key=maintreports] [title=\"Copy picture\"]'))")
        ok('Picture (combined) saved with the period in the name', os.path.basename(f)=='AAA Lease - All Trucks - November 2026.png', os.path.basename(f))
        from PIL import Image
        im=Image.open(f).convert('RGB'); ok('…high resolution, white with the burgundy header', im.size[0]>3500 and im.getpixel((im.size[0]//2,int(60))) == (76,17,48) and im.getpixel((10,10))==(255,255,255), (im.size, im.getpixel((im.size[0]//2,60))))
        got=[]
        hd=lambda d: got.append(d); pg.on('download',hd)
        await ev("TMSV41.run('pic','sep','jpg',document.querySelector('.mdi-child[data-mdi-key=maintreports] [title=\"Copy picture\"]'))"); await pg.wait_for_timeout(2500)
        for d in got: await d.save_as(P+d.suggested_filename)
        pg.remove_listener('download',hd)
        ok('Both reports separately: two pictures', len([x for x in os.listdir(P) if x.endswith('.jpg')])==2, sorted(os.listdir(P)))
        f=await dl("TMSV41.run('pdf','all','pdf',document.querySelector('.mdi-child[data-mdi-key=maintreports] [title=\"Copy picture\"]'))")
        info=subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout; txt=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
        print('TXT', [l for l in txt.splitlines() if '6,334' in l or 'All AAA' in l or 'Total' in l])
        ok('PDF: A4 landscape, selectable text, each owner from a new page', __import__('re').search(r'Pages:\s+2\b',info) and '841.89 x 595.28' in info and '3 bags snow chains purchased' in txt and '$11,454.29' in txt and 'Total — Shorustam' in txt, [l for l in info.splitlines() if 'Pages' in l or 'size' in l])
        ok('…file name', os.path.basename(f)=='AAA Lease - All Trucks - November 2026.pdf')
        f=await dl("TMSV41.run('xls','all','xlsx',document.querySelector('.mdi-child[data-mdi-key=maintreports] [title=\"Copy picture\"]'))")
        import openpyxl
        wb=openpyxl.load_workbook(f); ws=wb.worksheets
        ok('Excel: one workbook, two sheets', [w.title for w in ws]==["Dilmurod Aka's Trucks","Shorustam's Trucks"], [w.title for w in ws])
        s1=ws[1]; vals=[[c.value for c in r] for r in s1.iter_rows(min_row=1,max_row=6)]
        ok('…burgundy header, real numbers and SUM formulas', s1['A1'].fill.fgColor.rgb=='FF4C1130' and s1['G3'].value==245.18 and str(s1['I3'].value).startswith('=SUM(G3:G4)') and s1['G3'].number_format.startswith('"1) "'), (s1['A1'].fill.fgColor.rgb,s1['G3'].value,s1['I3'].value,s1['G3'].number_format))
        ok('…merged truck cells span its expenses', 'A3:A4' in [str(m) for m in s1.merged_cells.ranges])
        print('STATE',await ev("[...document.querySelectorAll('.mdi-child')].map(w=>w.dataset.mdiKey+':'+w.className+':'+getComputedStyle(w).display).join(' | ')"), await ev("!!document.getElementById('aaaPop')"))
        await pg.screenshot(path=O+'4 AAA Lease - light.png')
        # AAA off: original back
        await pg.locator(W+' .v33-chip:has-text("AAA Lease")').click(); await pg.wait_for_timeout(400)
        ok('AAA Lease off: the regular table and buttons are back', await ev(f"document.querySelectorAll('{W} #v33eTbl tbody tr').length")==17 and not await ev(f"!!document.querySelector('{W} .aaa-wrap')"))
        f=await dl("(()=>{const b=document.querySelector('.mdi-child[data-mdi-key=maintreports] [title=\"Copy picture\"]');navigator.clipboard.write=()=>Promise.reject(new Error('x'));TMSV33E.pic(b);return 1})()")
        ok('…and the regular Copy picture is unchanged', os.path.basename(f)=='maintenance_expenses.png', os.path.basename(f))
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e][:5])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
if __name__=='__main__': asyncio.run(main())
