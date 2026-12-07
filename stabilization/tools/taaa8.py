import asyncio, json, os
from base import *
from aaaseed import SEED
O='C:/Users/USER/Desktop/PCS/work/shots945/'; os.makedirs(O,exist_ok=True)
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''),flush=True)
W='.mdi-child[data-mdi-key=aaarep]'
STRUCT="""(()=>{const b=document.querySelector('.mdi-child[data-mdi-key=aaarep] .aaa-body');const secs=[...b.querySelectorAll('.aaa-sec')];
 return secs.map(s=>{const rows=[...s.querySelectorAll('tbody>tr[data-t]')];const seq=rows.map(r=>r.dataset.t);const groups=[];seq.forEach(t=>{if(groups[groups.length-1]!==t)groups.push(t);});
  const heads=[...s.querySelectorAll('thead th')].length,ok=rows.every(r=>{const lead=r.querySelector('td[rowspan]');return true;});
  return {trucks:groups.map(g=>g.split(':')[1]),contiguous:groups.length===new Set(seq).size,rows:rows.length,heads,cut:[...s.querySelectorAll('td')].filter(td=>td.scrollWidth>td.clientWidth+1).length,w:Math.round(s.querySelector('table').getBoundingClientRect().width),cw:Math.round(s.getBoundingClientRect().width)};});})()"""
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1920,1080); await clean(pg)
        await ev(SEED()); await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
        await ev("mdiMaximize('aaarep')"); await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(600)
        s0=await ev(STRUCT)
        ok('No coloured owner band on screen, no expense filter list', not await ev(f"!!document.querySelector('{W} .aaa-body .aaa-sh')") and not await ev(f"!!document.querySelector('{W} .aaa-tb select')"))
        ok('The app’s general sort no longer attaches to these tables', not await ev(f"!!document.querySelector('{W} .v23-th')"))
        await pg.locator(W+' th.aaa-sth:has-text("Total amount")').first.click(); await pg.wait_for_timeout(400)
        s1=await ev(STRUCT)
        tot=await ev("aaaRepD.owners[0].trucks.map(t=>[t.truck,t.cents])")
        asc=[t for t,c in sorted(tot,key=lambda x:x[1])]
        ok('Click Total amount: trucks sorted low → high, every truck stays together, nothing squeezed', s1[0]['trucks']==asc and all(x['contiguous'] and x['cut']==0 for x in s1) and s1[0]['rows']==s0[0]['rows'] and s1[0]['w']<=s1[0]['cw'], (s1[0]['trucks'],asc))
        await pg.locator(W).screenshot(path=O+'1 Sorted by total.png')
        await pg.locator(W+' th.aaa-sth:has-text("Total amount")').first.click(); await pg.wait_for_timeout(400); s2=await ev(STRUCT)
        ok('Click again: high → low', s2[0]['trucks']==asc[::-1], s2[0]['trucks'])
        await pg.locator(W+' th.aaa-sth:has-text("Total amount")').first.click(); await pg.wait_for_timeout(400); s3=await ev(STRUCT)
        ok('Third click: back to the normal order', s3[0]['trucks']==s0[0]['trucks'])
        for h in ['Truck#','VIN#','Make','Model','Year','Note']:
            await pg.locator(W+f' th.aaa-sth:text-is("{h}")').first.click(); await pg.wait_for_timeout(250)
            x=await ev(STRUCT)
            if not all(y['contiguous'] and y['cut']==0 for y in x): ok(f'Sort by {h} keeps the table intact', False, x); break
        else: ok('Sorting by Truck#, VIN#, Make, Model, Year and Note keeps every truck together and nothing squeezed', True)
        await ev("TMSV42.sort('det','truck');TMSV42.sort('det','truck');TMSV42.sort('det','truck')"); await pg.wait_for_timeout(300)
        # columns
        await pg.locator(W+' #aaaEye .v33e-ic').click(); await pg.wait_for_timeout(300)
        await pg.screenshot(path=O+'2 Column chooser.png')
        await pg.locator('body>.aaa-eyem label:has-text("VIN#") input').uncheck(); await pg.locator('body>.aaa-eyem label:has-text("Year") input').uncheck(); await pg.wait_for_timeout(400)
        h=await ev(f"[...document.querySelector('{W} .aaa-sec thead tr').children].map(t=>t.textContent.trim())")
        x=await ev(STRUCT)
        ok('Eye: VIN# and Year hidden, the table still lines up (heading/row/footer cells match)', 'VIN#' not in h and 'Year' not in h and all(y['contiguous'] and y['cut']==0 for y in x) and await ev(f"[...document.querySelectorAll('{W} .aaa-sec')].every(s=>{{const n=s.querySelectorAll('thead th').length,f=[...s.querySelectorAll('tfoot td')].reduce((a,t)=>a+(+t.colSpan||1),0);return n===f}})"), h)
        ok('…the menu stays open while choosing', await ev("!!document.querySelector('body>.aaa-eyem')"))
        await pg.locator(W).screenshot(path=O+'3 VIN and Year hidden.png')
        await pg.locator('body>.aaa-eyem button.rs').click(); await pg.wait_for_timeout(300)
        ok('Reset shows them again', 'VIN#' in await ev(f"document.querySelector('{W} .aaa-sec thead').innerText"))
        await pg.mouse.click(400,600); await pg.wait_for_timeout(200)
        # period and filters
        ok('Period bar is closed by default; the period shows next to the clock', not await ev(f"!!document.querySelector('{W} .aaa-pb')") and await ev(f"document.querySelector('{W} .aaa-pon').textContent")=='Last month')
        await pg.locator(W+' .aaa-i.clk').click(); await pg.wait_for_timeout(400)
        ok('Clock opens the period bar (chips, From / To, $0.00 work orders) below', await ev(f"!!document.querySelector('{W} .aaa-pb .v33-chips')") and await ev(f"document.querySelectorAll('{W} .aaa-pb input').length")>=3 and await ev(f"document.querySelector('{W} .aaa-i.clk').classList.contains('hon')"))
        await pg.locator(W).screenshot(path=O+'4 Period and filters open.png')
        await pg.locator(W+' .aaa-pb .v33-chip:has-text("This month")').click(); await pg.wait_for_timeout(500)
        ok('Choosing a period keeps the bar open and changes the report', await ev(f"!!document.querySelector('{W} .aaa-pb')") and 'December 2026' in await ev(f"document.querySelector('{W} .aaa-cap').innerText"))
        await ev("TMSV42.preset('lastmonth')"); await pg.locator(W+' .aaa-i.clk').click(); await pg.wait_for_timeout(300)
        # icons
        I=await ev(f"[...document.querySelectorAll('{W} .aaa-ibs .v33e-ic')].map(b=>{{const r=b.getBoundingClientRect(),s=b.querySelector('svg').getBoundingClientRect();return [b.title,Math.round(r.width),Math.round(r.height),Math.round(s.width),Math.round(s.height)]}})")
        ok('Toolbar icons: all the same size (28 px buttons, 20 px icons)', len(I)>=9 and all(x[1:]==[28,28,20,20] for x in I), I)
        await pg.locator(W+' .aaa-tb').screenshot(path=O+'5 Toolbar.png')
        # selection: an expense selects its truck too
        await pg.locator(W+' td.aaa-is[data-key="wo:059"]').click(); await pg.wait_for_timeout(350)
        sel=await ev(f"[[...document.querySelectorAll('{W} tr.aaa-pick')].map(r=>r.dataset.t).filter((v,i,a)=>a.indexOf(v)===i),document.querySelectorAll('{W} td.aaa-pick').length]")
        ok('Clicking an expense selects its whole truck too (and the expense itself darker)', sel[0]==['dilmurod:587198'] and sel[1]==2, sel)
        await pg.locator(W).screenshot(path=O+'6 Expense selected with its truck.png')
        await pg.locator(W+' td.aaa-is[data-key="wo:059"]').click(); await pg.wait_for_timeout(400)
        ok('…clicking it again clears it', await ev(f"document.querySelectorAll('{W} .aaa-pick').length")==0)
        # alignment
        al=await ev(f"(()=>{{const c=document.querySelector('{W} .aaa-sec td.aaa-nt'),t=document.querySelector('{W} .aaa-sec td:nth-child(3)'),h=document.querySelector('{W} .aaa-sec th');const g=x=>getComputedStyle(x);return [g(c).textAlign,g(c).verticalAlign,g(t).textAlign,g(t).verticalAlign,g(h).textAlign,g(h).verticalAlign]}})()")
        ok('Text centred left-right and top-bottom', al==['center','middle','center','middle','center','middle'], al)
        # summary sorting & hiding
        await ev("TMSV42.set('view','summary')"); await pg.wait_for_timeout(400)
        await pg.locator(W+' th.aaa-sth:has-text("Tolls")').first.click(); await pg.wait_for_timeout(300)
        st=await ev(f"[...document.querySelectorAll('{W} .aaa-st tbody tr[data-t]')].map(r=>r.dataset.t)")
        tl=await ev("aaaRepD.owners.map(o=>o.trucks.slice().sort((a,b)=>a.byCat.toll-b.byCat.toll).map(t=>o.id+':'+t.truck)).flat()")
        ok('Summary: sort by Tolls inside each owner group; the owner rows have no coloured highlight', st==tl and await ev(f"getComputedStyle(document.querySelector('{W} tr.aaa-og td')).backgroundColor")=='rgba(0, 0, 0, 0)', (st,tl))
        await pg.locator(W).screenshot(path=O+'7 Summary sorted by tolls.png')
        await ev("document.body.classList.add('v14-dark')"); await pg.wait_for_timeout(200); await pg.locator(W).screenshot(path=O+'8 Summary dark.png')
        await ev("TMSV42.set('view','detailed')"); await pg.wait_for_timeout(400); await pg.locator(W).screenshot(path=O+'9 Detailed dark.png'); await ev("document.body.classList.remove('v14-dark')")
        # exports still in the original layout
        bad=[e for e in errs if 'Failed to load' not in e and 'unload' not in e and 'ERR_' not in e]
        ok('No script errors', not bad, bad[:5])
        print('SUMMARY',sum(R.values()),'/',len(R)); await b.close()
asyncio.run(main())
