import asyncio, json, os, re
from base import *
from aaaseed import SEED
O='C:/Users/USER/Desktop/PCS/work/shots943/'; os.makedirs(O,exist_ok=True)
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''),flush=True)
W='.mdi-child[data-mdi-key=aaarep]'
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED())
        # a weekly-rent AAA Lease LLC invoice like the real one (Miscellaneous / Fee lines) and a CA Clean Truck Check charge
        await ev("""(()=>{const L=l=>Object.assign({unit:'555742',type:'Fee',to:'',days:0,begin:0,end:0,miles:0,rate:0,fixed:0,variable:0,adjust:0,tax:0,driver:'',ra:'',memo:'',orig:'',nc:1},l);
          db.leaseInv=db.leaseInv.filter(i=>i.id!=='iC');
          db.leaseInv.push({id:'iW1',lessor:'AAA Lease LLC',no:'717864',date:'2026-11-02',kind:'Miscellaneous',lines:[L({desc:'Weekly Rent Charge WEEK OF 11/02-11/08',from:'2026-11-02',other:950,total:950}),L({desc:'True Mileage Charge 6,000 x 0.13',from:'2026-11-02',other:788.71,total:788.71})]});
          db.leaseInv.push({id:'iW2',lessor:'AAA Lease LLC',no:'721753',date:'2026-11-23',kind:'Miscellaneous',lines:[L({desc:'Weekly Rent Charge WEEK OF 11/16-11/22',from:'2026-11-22',other:950,total:950}),L({desc:'True Mileage Charge 3,581 x 0.13 (Mileage out 503,254, in 506,835)',from:'2026-11-22',other:465.53,total:465.53})]});
          db.leaseInv.push({id:'iK',lessor:'Penske',no:'0034444247',date:'2026-11-11',kind:'Miscellaneous',lines:[L({unit:'585615',type:'Miscellaneous',desc:'CA CLEAN TRUCK CHECK 2026 COMPLIANCE',from:'2026-11-11',other:33.09,total:33.09})]});
          db.leaseInv.push({id:'iP',lessor:'Penske',no:'P-1205',date:'2026-12-05',kind:'Contract & Rental',lines:[{unit:'585512',miles:0,rate:0,fixed:1800,variable:0,other:0,adjust:0,tax:0,total:1800,from:'2026-11-01',to:'2026-11-30'}]});
          db.tollInv[0].det.D1.unshift(['10/30/2026 3:18:21 PM','PTC','A99 - A99 S','5H',7.44,'EZPASS','']);db.tollInv[0].rows[0].toll=1507.44;db.tollInv[0].rows[0].total=1548.83;
          save();return 1})()""")
        await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
        await ev("(()=>{mdiSetRect(mdiWindows.get('aaarep'),{left:0,top:0,width:1580,height:770});return 1})()")
        D=await ev("(()=>{const D=aaaRepData('all');return {t:D.total,toll:D.byCat.toll,tr:Object.fromEntries(D.owners.flatMap(o=>o.trucks.map(t=>[t.truck,{l:t.lease,lease:t.byCat.lease}])))}})()")
        print('LEASE',json.dumps(D['tr']))
        ok('555742: weekly rent covering 2 of 4 weeks → "some billing periods may be missing" warning', D['tr']['555742']['l'] and D['tr']['555742']['l']['c']=='part', D['tr']['555742']['l'])
        ok('585512: no lease invoice dated in November, but one dated 12/05 bills November → hint, not a confirmed $0.00', D['tr']['585512']['l'] and D['tr']['585512']['l']['c']=='else' and 'P-1205' in D['tr']['585512']['l']['tip'], D['tr']['585512']['l'])
        ok('588187: no lease invoice recorded → "not a confirmed $0.00"', D['tr']['588187']['l']['c']=='none' and 'not a confirmed $0.00' in D['tr']['588187']['l']['tip'])
        ok('590184 (full monthly rental): no warning', D['tr']['590184']['l'] is None or D['tr']['590184']['l']['c']=='cls', D['tr']['590184']['l'])
        await pg.locator(W).screenshot(path=O+'1 Summary with lease warnings.png')
        # payment breakdown columns
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(500)
        k=await ev("[...aaaRepD.idx.values()].find(e=>e.src==='comb'&&e.cat==='lease'&&e.truck==='555742').key")
        await ev(f"TMSV42.leaseDlg('{k}')"); await pg.wait_for_timeout(500)
        lt=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-lease]').innerText")
        ok('Payment breakdown: original type (Miscellaneous · Fee), billing period from the description, counted as Weekly rent / Mileage charge', 'Miscellaneous · Fee' in lt and '11/16/2026 – 11/22/2026' in lt and 'Weekly rent' in lt and 'Mileage charge' in lt and ' –\t' not in lt, lt[:400])
        await pg.locator('.mdi-child[data-mdi-key=aaa-lease]').screenshot(path=O+'2 Payment breakdown.png')
        await ev("mdiTryClose('aaa-lease')"); await pg.wait_for_timeout(300)
        # review grouped by expense, compliance fees
        rv=await ev("aaaRepD.review.filter(r=>r.t==='exp').map(r=>[r.e.issue,r.e.sub,r.issues.map(i=>i.t)])")
        cc=[r for r in rv if 'CLEAN TRUCK' in r[0]]
        ok('CA Clean Truck Check: listed once, recognised as compliance / regulatory fees (Other), only the responsible party to confirm', len(cc)==1 and cc[0][1]=='compliance and regulatory fees' and cc[0][2]==['rp'], cc)
        st=await ev(f"document.querySelector('{W} .aaa-status .aaa-rv').textContent")
        ok('Status bar says which items are counted and which are not', 'counted (' in st and 'not counted (' in st, st)
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(400)
        await pg.locator(W).screenshot(path=O+'3 Review in the report.png')
        ok('No Expense details button any more; the review count in the status bar goes to the flagged expense and opens its window', not await ev(f"!!document.querySelector('{W} [title*=Expense]')"))
        await pg.locator(W+' .aaa-status .aaa-rv').click(); await pg.wait_for_timeout(700)
        ok('…next flagged expense is selected and its window is open', await ev("mdiWindows.has('aaa-dlg')") and await ev(f"document.querySelectorAll('{W} td.aaa-pick').length")>0, await ev("[...mdiWindows.keys()].join(',')"))
        await ev("mdiTryClose('aaa-dlg',true)"); await pg.wait_for_timeout(300)
        # stacking: Open from the duplicate window → in front; ESC closes only it; the duplicate window comes back
        dk=await ev("aaaRepD.review.find(r=>r.t==='dup').id"); await ev(f"TMSV42.dupDlg('{dk}')"); await pg.wait_for_timeout(500)
        await pg.locator('#aaaDlg button:has-text("Open")').last.click(); await pg.wait_for_timeout(1200)
        ok('Open from a review window: the invoice is in front, the review window steps aside', await ev("mdiActive")=='leaseinv' and await ev("mdiWindows.get('aaa-dlg').minimized"), await ev("[mdiActive,[...mdiWindows.keys()].join(',')]"))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(600)
        ok('ESC closes only the invoice; the review window comes back; the report stays', not await ev("mdiWindows.has('leaseinv')") and await ev("mdiActive")=='aaa-dlg' and await ev("mdiWindows.has('aaarep')"), await ev("[...mdiWindows.keys()].join(',')+' active '+mdiActive"))
        await ev("mdiTryClose('aaa-dlg',true)"); await pg.wait_for_timeout(300)
        # classify dialog: ESC with typed changes asks first
        key=await ev("aaaRepD.review.find(r=>r.t==='exp'&&/CLEAN/.test(r.e.issue)).key")
        await ev(f"TMSV42.cls('{key}')"); await pg.wait_for_timeout(300)
        await pg.select_option('#ax-cp','other'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        asked=await ev("!!document.querySelector('#aaaDlg')&&[...document.querySelectorAll('.mdi-confirm-shade,#v11ConfirmShade')].some(x=>x.getClientRects().length)")
        await pg.screenshot(path=O+'4 ESC asks before throwing changes away.png')
        ok('ESC on a dialog with changes asks first (dialog still open)', asked, await ev("document.body.innerText.slice(-300)"))
        await ev("(()=>{const b=[...document.querySelectorAll('.mdi-confirm-shade button,#v11ConfirmShade button')].find(x=>/discard|yes|close|ok/i.test(x.textContent));b&&b.click();return 1})()"); await pg.wait_for_timeout(400)
        ok('…after confirming, the dialog closes and the report is still there', not await ev("!!document.querySelector('#aaaDlg')") and await ev("mdiWindows.has('aaarep')"))
        await ev(f"TMSV42.cls('{key}')"); await pg.wait_for_timeout(300)
        print('DBG',await ev("[mdiActive,document.activeElement&&(document.activeElement.id||document.activeElement.className),!!document.querySelector('.v45-pop'),typeof v125OverlayOpen==='function'&&v125OverlayOpen(),[...document.querySelectorAll('.mdi-confirm-shade,#v11ConfirmShade')].map(x=>x.className+':'+getComputedStyle(x).display)]"))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        print('DBG2',await ev("[mdiActive,!!document.querySelector('#aaaDlg')]"))
        ok('ESC on an untouched dialog closes it at once', not await ev("mdiWindows.has('aaa-dlg')") and await ev("mdiWindows.has('aaarep')"))
        await ev(f"TMSV42.cls('{key}')"); await pg.wait_for_timeout(300); await pg.select_option('#ax-cp','other'); await pg.locator('#aaaDlg .pri').click(); await pg.wait_for_timeout(900)
        ok('Classify sets only the responsible party; the expense leaves the review list and its flag disappears from the report', not await ev("aaaRepD.review.some(r=>r.t==='exp'&&/CLEAN/.test(r.e.issue))") and not await ev("!!document.querySelector('.mdi-child[data-mdi-key=aaarep] td.aaa-is[data-key=\""+key+"\"] .aaa-tags.fix')"))
        await ev("mdiFocus('aaarep')"); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        ok('ESC on the AAA Lease Reports window itself does not close it', await ev("mdiWindows.has('aaarep')"))
        # selection + scroll kept through a relevant change
        s0=await ev(f"(()=>{{const b=document.querySelector('{W} .aaa-body');b.scrollTop=180;return b.scrollTop}})()"); await pg.locator(W+' tr[data-t="dilmurod:587198"] td.aaa-is').first.click(); await pg.wait_for_timeout(200)
        await ev("(()=>{db.aaaExp=(db.aaaExp||[]);db.aaaExp.push({id:'x9',truck:'643291',date:'2026-11-09',cat:'Parking',desc:'Parking',amount:10,party:'DILMUROD AKA'});save();return 1})()"); await pg.wait_for_timeout(1200)
        kept=await ev(f"[document.querySelector('{W} .aaa-body').scrollTop,document.querySelectorAll('{W} .aaa-pick').length>0,document.querySelector('{W} .aaa-strip').innerText.includes('Other')]")
        ok('A change arrives: scroll position and the selected truck stay', s0>0 and kept[0]==s0 and kept[1], (s0,kept))
        # toll date basis
        st0=await ev("aaaRepData('all').byCat.toll")
        await ev("(()=>{const c=JSON.parse(JSON.stringify(aaaCfg()));c.rules=Object.assign({},c.rules,{tollBasis:'transaction'});aaaSaveCfg(c);aaaBump();return 1})()"); await pg.wait_for_timeout(600)
        st1=await ev("aaaRepData('all').byCat.toll")
        ok('Toll Date Basis = Transaction date: the 10/30 transaction ($7.44) drops out of November', st0-st1==744, (st0,st1))
        await ev("TMSV42.tollDlg([...aaaRepD.idx.values()].find(e=>e.src==='comb'&&e.cat==='toll'&&e.truck==='590184').key)"); await pg.wait_for_timeout(500)
        tt=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-toll]').innerText")
        ok('…the Tolls breakdown says which basis is used and that 1 transaction is outside the period', 'Transaction date' in tt and '1 transaction' in tt, tt[:300])
        ok('…the status bar shows it', 'Tolls by transaction date' in await ev(f"document.querySelector('{W} .aaa-status').innerText"))
        await pg.locator('.mdi-child[data-mdi-key=aaa-toll]').screenshot(path=O+'5 Tolls - transaction date.png')
        await ev("(()=>{const c=JSON.parse(JSON.stringify(aaaCfg()));c.rules.tollBasis='statement';aaaSaveCfg(c);aaaBump();return 1})()"); await pg.wait_for_timeout(600)
        tt=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-toll]').innerText")
        ok('Back to Statement date: totals as before; an open breakdown is not replaced, it offers the newer information', await ev("aaaRepData('all').byCat.toll")==st0 and 'Newer information is available' in tt)
        await pg.locator('.mdi-child[data-mdi-key=aaa-toll] .aaa-new button').click(); await pg.wait_for_timeout(400)
        tt=await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-toll]').innerText")
        ok('…"Show it": statement basis, the 10/30 transaction marked "before the period"', 'Statement date' in tt and 'before the period' in tt)
        await pg.locator('.mdi-child[data-mdi-key=aaa-toll]').screenshot(path=O+'6 Tolls - statement date.png')
        # sticky header + Close always visible with hundreds of rows
        await ev("(()=>{const d=db.tollInv[0].det.D1;for(let i=0;i<300;i++)d.push(['2026-11-1'+(i%9)+' 10:00','NTTA','P'+i,'5',0,'','']);save();aaaBump();return 1})()"); await pg.wait_for_timeout(500)
        await ev("TMSV42.kid('aaa-toll')"); await pg.wait_for_timeout(400)
        await ev("document.querySelector('.mdi-child[data-mdi-key=aaa-toll] .aaa-cwb').scrollTop=5000"); await pg.wait_for_timeout(200)
        vis=await ev("(()=>{const w=document.querySelector('.mdi-child[data-mdi-key=aaa-toll]'),r=w.getBoundingClientRect(),c=w.querySelector('.aaa-cwf button').getBoundingClientRect(),h=w.querySelector('thead th').getBoundingClientRect(),b=w.querySelector('.aaa-cwb').getBoundingClientRect();return [c.bottom<=r.bottom&&c.top>=r.top,h.top>=b.top-1&&h.bottom<=b.top+40]})()")
        ok('300+ transactions: column headings stay at the top and Close stays visible', vis==[True,True], vis)
        await pg.locator('.mdi-child[data-mdi-key=aaa-toll]').screenshot(path=O+'7 Tolls - long list scrolled.png')
        await ev("mdiTryClose('aaa-toll')")
        # dark mode screenshots of the new windows
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(300); await pg.locator(W).screenshot(path=O+'8 Dark - report with review list.png')
        await ev("document.body.classList.remove('v14-dark')")
        await pg.locator(W).screenshot(path=O+'9 Detailed - amounts aligned.png')
        bad=[e for e in errs if 'Failed to load' not in e and 'unload' not in e and 'ERR_' not in e]
        ok('No script errors', not bad, bad[:5])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
asyncio.run(main())
