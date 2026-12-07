import asyncio, json, subprocess, os, re
from base import *
O='C:/Users/USER/Desktop/PCS/work/shots942/'; P='C:/Users/USER/Desktop/PCS/work/out942/'
os.makedirs(O,exist_ok=True); os.makedirs(P,exist_ok=True)
for f in os.listdir(P): os.remove(P+f)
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
('300','159',999.99,'COMPANY','NOT AN AAA TRUCK','2026-11-20'),
('400','643291',400.00,'DILMUROD AKA','BRAKE REPAIR','2026-12-02')]
TR=[('590184','3AKJHHDR2PSNS6222','Freightliner','Cascadia','2023','Penske'),('585615','4V4NC9EH1PN330330','Volvo','VNL','2023','Penske'),('588187','4V4NC9EH4PN329799','Volvo','VNL','2023','Penske'),
('585512','4V4NC9EH8PN330227','Volvo','VNL','2023','Ryder'),('587198','4V4NC9EH9PN329636','Volvo','VNL','2023','Penske'),('643291','3AKJHHDR2RSLK4578','Freightliner','Cascadia','2024','Company'),('555742','3AKJHHFG6NSNR9649','Freightliner','Cascadia','2022','AAA Lease LLC')]
NC=lambda u,typ,desc,amt,frm,**k: dict(dict(unit=u,type=typ,desc=desc,from_=frm,to='',days=0,begin=0,end=0,miles=0,rate=0,fixed=0,variable=0,other=amt,adjust=0,tax=0,total=amt,driver='',ra='',memo='',orig='',nc=1),**k)
INV=[
 dict(id='iA',lessor='Penske',no='P-1105',date='2026-11-05',kind='Contract & Rental',lines=[
   dict(unit='587198',miles=2000,rate=0.19618,fixed=1800,variable=392.36,other=0,adjust=0,tax=0,total=2192.36,frm='2026-10-01',to='2026-10-31'),
   dict(unit='590184',miles=0,rate=0,fixed=1789.60,variable=0,other=150,otherNote='Tire replacement',adjust=0,tax=0,total=1939.60,frm='2026-10-01',to='2026-10-31')]),
 dict(id='iB',lessor='Penske',no='P-TOLL-12',date='2026-11-12',kind='Toll',lines=[NC('585615','Toll','Toll TX',33.09,'2026-11-08')]),
 dict(id='iC',lessor='AAA Lease LLC',no='AAA-11',date='2026-11-01',kind='Other',lines=[NC('555742','','Weekly rental Nov 1 - Nov 28',3154.24,'2026-11-01')]),
 dict(id='iD',lessor='Ryder',no='R-DEC-1',date='2026-12-03',kind='Maintenance',lines=[NC('643291','Service','Brake repair',400.00,'2026-12-02')]),
 dict(id='iF',lessor='Penske',no='P-MISC-9',date='2026-12-01',kind='Other',lines=[NC('588187','','Misc charge XQ',25.00,'2026-12-01')]),
 dict(id='iE',lessor='Penske',no='P-CR-1',date='2026-12-02',kind='Credit',lines=[NC('587198','Credit','Credit for invoice P-1105',-100.00,'2026-12-02',orig='P-1105')]),
]
TOLL=[dict(no='PP-1130',date='11/30/2026',iso='2026-11-30',rows=[dict(dev='D1',equip='590184',toll=1500,svc=20,ptc=10,tag=11.39,total=1541.39),dict(dev='D2',equip='NONE',toll=12,svc=0,ptc=0,tag=0,total=12),dict(dev='D3',equip='159',toll=50,svc=0,ptc=0,tag=0,total=50),dict(dev='D4',equip='585615',toll=33.09,svc=0,ptc=0,tag=0,total=33.09)],
  det={'D1':[['2026-11-02 10:00','NTTA','Plaza 1','5',700,'',''],['2026-11-03 11:00','OTA','Plaza 2','5',800,'','']],'D4':[['2026-11-08 09:12','TXDOT','Plaza 9','5',33.09,'','']]}),
 dict(no='PP-1130',date='11/30/2026',iso='2026-11-30',rows=[dict(dev='D1',equip='590184',toll=1500,svc=20,ptc=10,tag=11.39,total=1541.39)],det={})]
W='.mdi-child[data-mdi-key=aaarep]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        seed=f"""(()=>{{const W={json.dumps(WO)},T={json.dumps(TR)};db.workorders=W.map(([id,u,t,rp,is,d])=>({{id,unit:u,unitType:'Truck',status:'Completed',opened:d,completedDate:d,vendor:'Shop',problem:'Issue: '+is,responsibleParty:rp,lines:[{{d:'work',qty:1,rate:t,serviceDate:d}}]}}));
          db.workorders.push({{id:'401',unit:'T-77',unitType:'Trailer',status:'Completed',opened:'2026-11-20',completedDate:'2026-11-20',vendor:'Shop',problem:'Truck #: 587198\\nIssue: TRAILER LIGHTS REPAIR',responsibleParty:'DILMUROD AKA',lines:[{{qty:1,rate:210,serviceDate:'2026-11-20'}}]}});
          db.workorders.push({{id:'402',unit:'T-88',unitType:'Trailer',status:'Completed',opened:'2026-11-21',completedDate:'2026-11-21',vendor:'Shop',problem:'Issue: TRAILER TIRE',responsibleParty:'COMPANY',lines:[{{qty:1,rate:300,serviceDate:'2026-11-21'}}]}});
          T.forEach(([t,v,mk,md,y,ls])=>{{const x=trucksData.find(z=>String(z.truck)===t);if(x)Object.assign(x,{{vin:v,make:mk,model:md,year:y}});else trucksData.push({{truck:t,vin:v,make:mk,model:md,year:y,status:'Active'}});db.fleet=db.fleet||[];const f=db.fleet.find(z=>z.id===t);if(f)f.leasing=ls;else db.fleet.push({{id:t,leasing:ls,drv:[]}});}});
          const fixL=l=>{{if(l.from_!==undefined){{l.from=l.from_;delete l.from_;}}if(l.frm){{l.from=l.frm;delete l.frm;}}return l;}};
          db.leaseInv={json.dumps(INV)}.map(i=>Object.assign(i,{{lines:i.lines.map(fixL)}}));db.tollInv={json.dumps(TOLL)};db.aaaExp=[];db.aaaRec=[];db.aaaAudit=[];delete db.aaaLease;save();return 1}})()"""
        await ev(seed)
        await ev("setRibbon('fleet')"); await pg.wait_for_timeout(300)
        btn=await ev("[...document.querySelectorAll('#expressRibbon .ribbon-item')].map(b=>b.textContent.replace(/\\s+/g,' ').trim())")
        bi=[x for x in btn if x]
        bi=[x.replace(' ','') for x in bi]
        ok('FLEET ribbon has AAA Lease Reports next to Toll Reports', 'AAALeaseReports' in bi and bi.index('AAALeaseReports')==bi.index('TollReports')+1, bi)
        await pg.locator('#expressRibbon .ribbon-item:has-text("AAA Lease")').click(); await pg.wait_for_timeout(1200)
        ok('…clicking it opens the AAA Lease Reports window', await ev("mdiWindows.has('aaarep')") and await ev(f"!!document.querySelector('{W} .aaa-w')"))
        title=await ev(f"document.querySelector('{W}').innerText.slice(0,60)")
        await ev("(()=>{mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:1580,height:770});return 1})()"); await pg.wait_for_timeout(300)
        st=await ev(f"[...document.querySelectorAll('{W} .aaa-tab.on')].map(b=>b.textContent).concat([document.querySelector('{W} .aaa-pon').textContent,String(!!document.querySelector('{W} .aaa-tb select'))])")
        ok('Defaults: Summary, All Trucks, Last month (shown next to the clock), no expense filter', st==['Summary','All Trucks','Last month','false'], st)
        hdr=await ev(f"document.querySelector('{W} .aaa-cap').innerText")
        ok('Header shows the period (November 2026 | 11/01/2026 – 11/30/2026)', 'November 2026 | 11/01/2026 – 11/30/2026' in hdr, hdr)
        D=await ev("(()=>{const D=aaaRepData('all');return JSON.parse(JSON.stringify({o:D.owners.map(o=>({n:o.name,t:o.total,c:o.byCat,tr:o.trucks.map(t=>({n:t.truck,t:t.total,m:t.make,e:t.entries.map(e=>[e.issue,e.amount,e.cat,e.party]),note:t.note}))})),t:D.total,c:D.byCat,rv:D.review.map(r=>r.t+(r.info?'i':'')),n:D.nTrucks}))})()")
        trucks={t['n']:t for o in D['o'] for t in o['tr']}
        ok('All 7 AAA Lease trucks, whatever their lessor (Penske, Ryder, Company, AAA Lease LLC)', D['n']==7 and list(trucks)==['590184','585615','588187','585512','587198','643291','555742'], list(trucks))
        e590=trucks['590184']['e']
        ok('590184: Truck monthly payment (rental fixed part), Tolls, then repairs by date', [x[0] for x in e590]==['Truck monthly payment','Tolls','Tire replacement','PASSENGER SIDE DRIVE TIRE LOW IN AIR'] and [x[1] for x in e590]==[1789.6,1541.39,150,328.49], e590)
        ok('…Other column of the rental invoice is classified separately (tire → truck repairs), not as payment', e590[2][2]=='truck')
        ok('…its total adds up exactly: $3,809.48', trucks['590184']['t']==3809.48, trucks['590184']['t'])
        ok('555742 (AAA Lease LLC "Other" invoice, weekly rental) → Truck monthly payment $3,154.24, then WO 181 (truck repair), then WO 189 snow chains (other)', [x[:2] for x in trucks['555742']['e']]==[['Truck monthly payment',3154.24],['TRK BODY REPAIRS.',1500],['3 bags snow chains purchased',245.18]], trucks['555742']['e'])
        ok('587198: monthly payment $2,192.36 (fixed + mileage), WO 059, then trailer WO 401 (Truck # 587198 written on it); $0.00 WOs left out', [x[:3] for x in trucks['587198']['e']]==[['Truck monthly payment',2192.36,'lease'],['BODY REPAIR',1342.35,'truck'],['TRAILER LIGHTS REPAIR',210,'trailer']], trucks['587198']['e'])
        ok('588187: no expenses — still listed, $0.00, note says so', trucks['588187']['e']==[] and trucks['588187']['t']==0 and trucks['588187']['note']=='No expenses recorded for this period.')
        ok('585615: invoice toll and PrePass toll with the same amount — both counted until reviewed (Tolls $66.18)', trucks['585615']['e'][0][:2]==['Tolls',66.18], trucks['585615']['e'])
        ok('Notes are written from what is included', trucks['590184']['note']=='Included monthly payments, truck repairs and tolls.' and trucks['555742']['note']=='Included monthly payments, truck repairs, snow chains and tolls.'.replace(', snow chains and tolls',' and snow chains') , (trucks['590184']['note'],trucks['555742']['note']))
        print('REVIEW',D['rv'])
        ok('Review list: unknown responsible party (tire charge), possible toll duplicate, unassigned toll row, trailer WO without truck, statement uploaded twice', all(x in D['rv'] for x in ['exp','dup','tun','trli','tdupi']), D['rv'])
        print('TOTALS',[(o['n'],o['t']) for o in D['o']],D['t'])
        await pg.locator(W).screenshot(path=O+'1 Summary - All Trucks.png')
        # summary table vs data
        sumtxt=await ev(f"document.querySelector('{W} .aaa-st').innerText")
        ok('Summary table: owner groups, subtotals and grand total', "Dilmurod Aka's Trucks" in sumtxt and 'Subtotal — Shorustam' in sumtxt and 'Grand total' in sumtxt)
        strip=await ev(f"document.querySelector('{W} .aaa-strip').innerText.replace(/\\n/g,' ')")
        print('STRIP',strip)
        # detailed
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(600)
        al=await ev(f"(()=>{{const c=[...document.querySelectorAll('{W} .aaa-t td.aaa-is')],a=[...document.querySelectorAll('{W} .aaa-t td.aaa-am')];return c.length>5&&c.length===a.length&&c.every((x,i)=>Math.abs(x.getBoundingClientRect().top-a[i].getBoundingClientRect().top)<1)}})()")
        ok('Detailed: spreadsheet layout, each issue lines up with its amount', al and await ev(f"[...document.querySelectorAll('{W} .aaa-t thead th')].slice(0,9).map(x=>x.textContent).join('|')")=='Truck#|VIN#|Make|Model|Year|Issue|Amount|Note|Total amount')
        await pg.locator(W).screenshot(path=O+'2 Detailed - All Trucks.png')
        # double-clicks
        await pg.locator(W+' td.aaa-is:has-text("Truck monthly payment")').first.dblclick(); await pg.wait_for_timeout(400)
        lt=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-lease]')?.innerText||''")
        ok('Double-click Truck monthly payment → invoice breakdown (invoice P-1105, fixed $1,789.60)', 'P-1105' in lt and '1,789.60' in lt, lt[:200])
        await pg.screenshot(path=O+'3 Lease breakdown.png')
        await pg.locator('.mdi-child[data-mdi-key=aaa-lease] button:has-text("Open invoice")').first.click(); await pg.wait_for_timeout(1200)
        ok('…Open invoice opens the Invoices window in front, on that invoice; the breakdown steps aside', await ev("mdiActive")=='leaseinv' and await ev("LI.cur")=='iA' and await ev("mdiWindows.get('aaa-lease').minimized"), await ev("[mdiActive,LI.cur,mdiWindows.get('aaa-lease')&&mdiWindows.get('aaa-lease').minimized]"))
        await pg.screenshot(path=O+'3b Open invoice in front.png')
        await ev("mdiTryClose('leaseinv',true)"); await pg.wait_for_timeout(500)
        ok('…closing the invoice brings the payment breakdown back', await ev("mdiActive")=='aaa-lease' and not await ev("mdiWindows.get('aaa-lease').minimized"), await ev('mdiActive'))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        ok('ESC closes the payment breakdown only (report stays open)', not await ev("mdiWindows.has('aaa-lease')") and await ev("mdiWindows.has('aaarep')"))
        await ev("mdiFocus('aaarep')"); await pg.wait_for_timeout(300)
        await pg.locator(W+' td.aaa-is:has-text("Tolls")').first.dblclick(); await pg.wait_for_timeout(400)
        tt=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-toll]')?.innerText||''")
        ok('Double-click Tolls → toll transactions and their total ($1,541.39 incl. fees)', 'Plaza 1' in tt and 'PP-1130' in tt and '$1,541.39' in tt, tt[:300])
        await pg.screenshot(path=O+'4 Tolls breakdown.png'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        ok('ESC closes the Tolls breakdown', not await ev("mdiWindows.has('aaa-toll')") and await ev("mdiWindows.has('aaarep')"))
        await pg.locator(W+' td.aaa-tt').first.dblclick(); await pg.wait_for_timeout(400)
        tb=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-truck]')?.innerText||''")
        ok('Double-click a truck total → complete breakdown that adds up to the total', 'Total for truck 590184' in tb and '$3,809.48' in tb, tb[:200])
        await pg.screenshot(path=O+'5 Truck breakdown.png'); await ev("mdiTryClose('aaa-truck')"); await pg.wait_for_timeout(300)
        await pg.locator(W+' td.aaa-tn').first.dblclick(); await pg.wait_for_timeout(700)
        ok('Double-click a truck number → Truck Database record', await ev("[...mdiWindows.keys()].some(k=>/^unit-detail:Truck:590184/.test(k))"), await ev("[...mdiWindows.keys()].join(',')"))
        await ev("mdiFocus('aaarep')"); await pg.wait_for_timeout(200)
        await pg.locator(W+' td.aaa-is:has-text("BODY REPAIR")').first.dblclick(); await pg.wait_for_timeout(700)
        ok('Double-click a work order expense → the work order', await ev("[...mdiWindows.keys()].some(k=>/^wo-detail:/.test(k))"))
        await ev("mdiFocus('aaarep')")
        # owner filter / owner-only
        Do=await ev("aaaShape(aaaEngine('2026-11-01','2026-11-30','full'),{which:'all',mode:'owner',kind:'r'}).owners.map(o=>o.total)")
        ok('Owner Expenses Only: Dilmurod $6,419.53 (incl. trailer WO 401, resp. DILMUROD AKA), Shorustam $4,899.42', Do==[6419.53,4899.42], Do)
        await ev("TMSV42.set('tab','shorustam')"); await pg.wait_for_timeout(500)
        ok("Shorustam's Trucks: only 555742", await ev(f"document.querySelectorAll('{W} .aaa-sec').length")==1 and '590184' not in await ev(f"document.querySelector('{W} .aaa-body').innerText"))
        await pg.locator(W).screenshot(path=O+"6 Detailed - Shorustam.png")
        await ev("TMSV42.set('tab','all')")
        # preferences remembered (per user)
        await ev("TMSV42.preset('month')"); pref=await ev("JSON.parse(localStorage.getItem(aaaPK()))")
        ok('Choices are remembered per user', pref['view']=='detailed' and pref['preset']=='month', pref)
        await ev("TMSV42.preset('lastmonth')"); await pg.wait_for_timeout(400)
        # review: resolve the toll duplicate, classify the tire charge
        rv=await ev("aaaRepD.review.find(r=>r.t==='dup').id")
        await ev(f"TMSV42.dupDlg('{rv}')"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=O+'7 Possible duplicate window.png')
        await pg.locator('#aaaDlg button:has-text("Same expense — keep toll statement")').click(); await pg.wait_for_timeout(900)
        ok('Duplicate confirmed: Tolls for 585615 counted once ($33.09) and the decision is saved', await ev("aaaRepData('all').owners[0].trucks[1].entries[0].amount")==33.09 and await ev(f"(db.aaaRec||[]).some(r=>r.id==='{rv}'&&r.act==='dup')"))
        tire=await ev("aaaRepD.R.L.find(e=>e.issue==='Tire replacement').key")
        await ev(f"TMSV42.cls('{tire}')"); await pg.wait_for_timeout(200); await pg.select_option('#ax-cp','owner'); await pg.locator('#aaaDlg .pri').click(); await pg.wait_for_timeout(600)
        ok('Classification change (responsible: owner) saved without touching the invoice', await ev(f"aaaRepD.R.L.find(e=>e.key==='{tire}').party")=='owner' and await ev("db.leaseInv[0].lines[1].other")==150)
        ok('…both decisions are in the history', await ev("db.aaaAudit.length")>=2, await ev("db.aaaAudit.map(a=>a.t)"))
        # unassigned toll row → assign to a truck
        await ev("TMSV42.alloc('toll:PP-1130:1','585512')"); await pg.wait_for_timeout(500)
        ok('An unassigned toll row can be assigned to a truck (585512 gets Tolls $12.00)', await ev("aaaRepData('dilmurod').owners[0].trucks.find(t=>t.truck==='585512').entries.some(e=>e.issue==='Tolls'&&e.amount===12)"))
        await ev("TMSV42.alloc('toll:PP-1130:1','')")
        # trailer work order with truck written on it
        t587=await ev("aaaRepData('dilmurod').owners[0].trucks.find(t=>t.truck==='587198').entries.map(e=>[e.issue,e.amount,e.cat])")
        ok('Trailer WO without a truck (WO 402) is not given to any AAA truck', not any(e[0]=='TRAILER TIRE' for e in t587))
        # manual expenses: reference to a WO = same expense, counted once
        await ev("TMSV42.add()"); await pg.wait_for_timeout(300)
        await pg.select_option('#ax-truck','585512'); await pg.fill('#ax-date','2026-11-04'); await pg.select_option('#ax-cat','Truck repairs'); await pg.fill('#ax-amt','620'); await pg.fill('#ax-ref','WO 060')
        await pg.screenshot(path=O+'8 Add expense.png'); await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(300)
        m=await ev("document.querySelector('#aaaDlg .aaa-msg')?.textContent||''")
        if 'Save anyway' in m: await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(500)
        t585=await ev("aaaRepData('dilmurod').owners[0].trucks.find(t=>t.truck==='585512')")
        ok('Hand-added expense referring to WO 060 is recognised as the same expense: 585512 still $620.00', t585['total']==620 and len(t585['entries'])==1, (t585['total'],m[:90]))
        ok('…and is shown under review (counted once, information)', await ev("aaaRepD.review.some(r=>r.t==='auto')"))
        await ev("TMSV42.add()"); await pg.wait_for_timeout(300)
        await pg.select_option('#ax-truck','585512'); await pg.fill('#ax-date','2026-11-20'); await pg.select_option('#ax-cat','Hotel expenses'); await pg.fill('#ax-desc','Hotel due to the truck inoperable'); await pg.fill('#ax-amt','793'); await pg.fill('#ax-party','DILMUROD AKA'); await pg.fill('#ax-ref','HTL-889')
        await pg.set_input_files('#ax-file',files=[{'name':'hotel.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4 test'}])
        await pg.locator('#aaaDlg [data-save]').click(); await pg.wait_for_timeout(600)
        t585=await ev("aaaRepData('dilmurod').owners[0].trucks.find(t=>t.truck==='585512')")
        ok('Hand-added hotel expense: last (Other), with reference and file, total $1,413.00', [e['issue'] for e in t585['entries']]==['BODY REPAIR','Hotel due to the truck inoperable'] and t585['total']==1413 and await ev("db.aaaExp.find(x=>x.ref==='HTL-889').att.name")=='hotel.pdf', t585['entries'])
        ok('…note: "Included truck repairs and hotel expenses."', t585['note']=='Included truck repairs and hotel expenses.', t585['note'])
        ok('…the file is kept with the company files', await ev("(v16ReadUnitStore()['AAAExp:'+db.aaaExp.find(x=>x.ref==='HTL-889').id]||[]).length")==1)
        # manual note
        await ev("TMSV42.note('dilmurod','585512')"); await pg.wait_for_timeout(200); await pg.fill('#ax-tn','Hotel approved by Dilmurod'); await pg.locator('#aaaDlg .pri').click(); await pg.wait_for_timeout(500)
        ok('A note can be written by hand for this truck and month', await ev("aaaRepData('dilmurod').owners[0].trucks.find(t=>t.truck==='585512').note")=='Hotel approved by Dilmurod')
        ok('…other months are not affected', await ev("aaaShape(aaaEngine('2026-12-01','2026-12-31','full'),{which:'dilmurod',kind:'r'}).owners[0].trucks.find(t=>t.truck==='585512').note")=='No expenses recorded for this period.')
        # December: invoice repair vs WO (same amount) + credit + unclassified
        Dd=await ev("(()=>{const D=aaaShape(aaaEngine('2026-12-01','2026-12-31','full'),{which:'all',kind:'r'});return {t:D.owners[0].trucks.map(t=>[t.truck,t.entries.map(e=>[e.issue,e.amount,e.cat]),t.total]),rv:D.review.map(r=>r.t)}})()")
        dd={x[0]:x for x in Dd['t']}
        print('DEC',Dd)
        ok('December: credit for a rental invoice reduces the lease payment (587198 −$100.00)', dd['587198'][1][0][:2]==['Truck lease payment',-100] or dd['587198'][1][0][:2]==['Truck monthly payment',-100], dd['587198'])
        ok('…invoice "Brake repair" $400 and WO 400 $400 on 643291: possible duplicate under review', 'dup' in Dd['rv'] and dd['643291'][2]==800, dd['643291'])
        ok('…a charge it can not classify is flagged (588187 Misc charge XQ)', 'exp' in Dd['rv'] and ['Misc charge XQ',25,'other'] in dd['588187'][1])
        # historical ownership
        await ev("(()=>{const c=JSON.parse(JSON.stringify(aaaCfg()));const t=c.trucks.find(x=>x.truck==='590184');t.to='2026-11-30';c.trucks.push({truck:'590184',owner:'shorustam',from:'2026-12-01'});aaaSaveCfg(c);aaaBump();return 1})()")
        nov=await ev("aaaShape(aaaEngine('2026-11-01','2026-11-30','full'),{which:'all',kind:'r'}).owners.map(o=>o.trucks.map(t=>t.truck))")
        dec=await ev("aaaShape(aaaEngine('2026-12-01','2026-12-31','full'),{which:'all',kind:'r'}).owners.map(o=>o.trucks.map(t=>t.truck))")
        ok('Owner change from Dec 1: November keeps 590184 under Dilmurod, December shows it under Shorustam', '590184' in nov[0] and '590184' not in nov[1] and '590184' in dec[1] and '590184' not in dec[0], (nov,dec))
        await ev("(()=>{const c=JSON.parse(JSON.stringify(aaaCfg()));c.trucks=c.trucks.filter(x=>!(x.truck==='590184'&&x.owner==='shorustam'));delete c.trucks.find(x=>x.truck==='590184').to;aaaSaveCfg(c);aaaBump();return 1})()")
        # settings dialog
        await ev("TMSV42.settings()"); await pg.wait_for_timeout(300); await pg.screenshot(path=O+'9 Settings.png')
        ok('Report settings: owners, trucks with From/To, responsibility defaults', await ev("document.querySelectorAll('#aaaTw .aaa-trw').length")==7 and await ev("!!document.getElementById('ax-rl')"))
        await ev("document.getElementById('aaaDlg').remove()")
        # Invoice Reports: all 7 AAA trucks
        await ev("mdiOpen('invreports')"); await pg.wait_for_timeout(700)
        await ev("(()=>{LI.ir.from='2026-11-01';LI.ir.to='2026-11-30';LI.ir.preset='lastmonth';LI.ir.lessor='All';LI.ir.units=[];LI.ir.view='unit';LI.ir.aaa=true;LI.irRe();return 1})()"); await pg.wait_for_timeout(600)
        ir=await ev("LI.irLast.rows.map(r=>r.slice(0,3).concat([r[r.length-3]||'']))")
        print('IR',ir)
        units=[r[0] for r in ir][:-1] if ir and not str(ir[-1][0]).isdigit() else [r[0] for r in ir]
        ok('Invoice Reports + AAA Lease: all 7 trucks with their lessor; trucks without invoices show $0.00', len([u for u in units if u in dict((t[0],1) for t in TR)])==7, units)
        irt=await ev("document.querySelector('.mdi-child[data-mdi-key=invreports]').innerText")
        ok('…lessors: Ryder (585512), Company (643291) shown for zero rows, invoice total $7,319.29 unchanged', 'Ryder' in irt and 'Company' in irt and '7,319.29' in irt)
        await pg.locator('.mdi-child[data-mdi-key=invreports]').screenshot(path=O+'10 Invoice Reports AAA.png')
        await ev("mdiTryClose('invreports',true)")
        # Maintenance Reports AAA: maintenance only
        await ev("mdiOpen('maintreports')"); await pg.wait_for_timeout(600)
        await ev("(()=>{const s=v31State('maintreports');s.view='expense';s.from='2026-11-01';s.to='2026-11-30';s.preset='lastmonth';s.xaaa=true;s.xeq='Truck';v5Rerender('maintreports');return 1})()"); await pg.wait_for_timeout(500)
        md=await ev("(()=>{const D=aaaData(v31State('maintreports'),'all');return [D.owners.map(o=>o.gross),D.owners.flatMap(o=>o.trucks.flatMap(t=>t.entries.map(e=>e.src+':'+e.issue)))]})()")
        ok('Maintenance Reports AAA = maintenance only: gross Dilmurod $4,589.42 + hand-added hotel, Shorustam $1,745.18, no payments or tolls', md[0]==[5382.42,1745.18] and not any('Tolls' in x or 'payment' in x for x in md[1]), md)
        await ev("mdiTryClose('maintreports',true)")
        # exports
        await ev("mdiFocus('aaarep')"); await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(500)
        async def dl(js):
            async with pg.expect_download(timeout=60000) as d: await ev(js)
            v=await d.value; f=P+v.suggested_filename; await v.save_as(f); return f
        B="document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-ib')"
        f=await dl(f"TMSV42.run('pic','all','png',{B})")
        from PIL import Image
        im=Image.open(f).convert('RGB')
        ok('Copy picture: combined PNG, high resolution, white with #48132F band', os.path.basename(f)=='AAA Lease - All Trucks - November 2026.png' and im.size[0]>3500 and im.getpixel((im.size[0]//2,60))==(72,19,47) and im.getpixel((5,5))==(255,255,255), (os.path.basename(f),im.size,im.getpixel((im.size[0]//2,60))))
        for o in ['dilmurod','shorustam']:
            f=await dl(f"TMSV42.run('pic','{o}','jpg',{B})")
        ok('…each owner separately (JPG)', sorted(x for x in os.listdir(P) if x.endswith('.jpg'))==['AAA Lease - Dilmurod - November 2026.jpg','AAA Lease - Shorustam - November 2026.jpg'], os.listdir(P))
        f=await dl(f"TMSV42.run('pdf','all','pdf',{B},'det')")
        info=subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout; txt=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
        tot=await ev("aaaMoney(aaaRepData('all').total)")
        ok('PDF Detailed: A4 landscape, selectable text, owners on separate pages, totals match the screen', '841.89 x 595.28' in info and 'Truck monthly payment' in txt and tot in txt and 'Total — Shorustam' in txt and re.search(r'Pages:\s+2\b',info), (tot,info.split('Pages:')[1][:6]))
        f=await dl(f"TMSV42.run('pdf','all','pdf',{B},'sum')")
        txt2=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
        ok('PDF Summary: same totals and owner subtotals', os.path.basename(f)=='AAA Lease - All Trucks - November 2026 - Summary.pdf' and tot in txt2 and 'Subtotal — Dilmurod Aka' in txt2 and 'Lease Payment' in txt2, os.path.basename(f))
        f=await dl(f"TMSV42.run('xls','all','xlsx',{B})")
        import openpyxl
        wb=openpyxl.load_workbook(f); ws=wb.worksheets
        s1=ws[0]
        def num(x):
            try: return float(x)
            except: return None
        gs=[c.value for c in s1['G'] if isinstance(c.value,(int,float))]
        ok('Excel: two owner sheets, #48132F header, numbers + SUM formulas, merged truck cells', [w.title for w in ws]==["Dilmurod Aka's Trucks","Shorustam's Trucks"] and s1['A1'].fill.fgColor.rgb=='FF48132F' and str(s1['I3'].value).startswith('=SUM(G3:G') and any(str(m).startswith('A3:A') for m in s1.merged_cells.ranges), [w.title for w in ws])
        exp=await ev("aaaRepData('dilmurod').total")
        ok('…the amounts in the Dilmurod sheet add up to the screen total', abs(sum(gs)-exp)<0.005, (round(sum(gs),2),exp))
        # print preview
        await ev("TMSV42.preview()"); await pg.wait_for_timeout(1500)
        ok('Print preview window shows the PDF (Detailed by default) with Print and Download', await ev("!!document.querySelector('.mdi-child[data-mdi-key=aaa-preview] iframe.aaa-pv')") and await ev("document.getElementById('aaaPvF').value")=='det')
        await pg.screenshot(path=O+'11 Print preview.png'); await ev("mdiTryClose('aaa-preview')")
        # dark mode
        await ev("document.body.classList.add('v14-dark')"); await ev("TMSV42.set('view','summary')"); await pg.wait_for_timeout(500)
        await pg.locator(W).screenshot(path=O+'12 Summary - dark.png'); await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(500); await pg.locator(W).screenshot(path=O+'13 Detailed - dark.png')
        await ev("TMSV42.truckDlg('dilmurod','590184')"); await pg.wait_for_timeout(300); await pg.screenshot(path=O+'14 Truck breakdown - dark.png'); await ev("mdiTryClose('aaa-truck')")
        await ev("document.body.classList.remove('v14-dark')")
        # refresh + another company
        await ev("TMSV42.refresh(document.querySelector('.mdi-child[data-mdi-key=aaarep] [title=\"Refresh data\"]'))"); await pg.wait_for_timeout(800)
        ok('Refresh data recalculates', await ev(f"!!document.querySelector('{W} .aaa-t')"))
        await ev("(()=>{window.__co=activeCompany;activeCompany='straight2it';setRibbon('fleet');return 1})()"); await pg.wait_for_timeout(300)
        other=await ev("[...document.querySelectorAll('#expressRibbon .ribbon-item')].map(b=>b.textContent.replace(/\\s+/g,' ').trim()).join('|')")
        ok('Other companies: no AAA Lease Reports button, no AAA Lease in other reports', 'AAA Lease' not in other and not await ev("aaaMember('590184')"))
        await ev("(()=>{activeCompany=window.__co;setRibbon('fleet');return 1})()")
        bad=[e for e in errs if 'Failed to load' not in e and 'unload' not in e and 'ERR_' not in e]
        ok('No script errors', not bad, bad[:5])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
if __name__=='__main__': asyncio.run(main())
