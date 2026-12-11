"""1.0.979 - Fuel toolbar and printing, Maintenance Reports icon size, on top of 1.0.978.

Fuel module (fuel976.js / .css / .html, put into the page by p26):
* toolbar buttons cannot be text-selected; "?" is a real icon of the same size as its neighbours; Add and Import are
  icons only; the tabs look like the Maintenance Reports tabs;
* a "Period and filters" button hides or shows the period row (remembered per user), with a small label of the period
  in use while it is hidden; an "Ask AI" button opens the shared AI panel;
* Print: the menu opens under the Print button with its two choices in a fixed order, and each choice goes straight
  to the print preview. The spreadsheet layout no longer previews as an empty page.

This step:
* Maintenance Reports toolbar icons get the same size as the Fuel ones;
* registers the Fuel window with Ask AI and gives it two read-only data sets (the report on screen, the purchases).
"""
import json


def rep(s, a, b, n=1):
    assert s.count(a) == n, ('anchor count', s.count(a), a[:90])
    return s.replace(a, b)


CSS = """
/* V979: Maintenance Reports toolbar icons as big as the Fuel ones */
body .mdi-child .v33tabs .v33tl .v33e-ic{width:36px!important;height:32px!important;padding:3px!important}
body .mdi-child .v33tabs .v33tl .v33e-ic svg,body .mdi-child .v33tabs .v33tl .v33e-ic .pcs-icon{width:24px!important;height:24px!important}
.v33tabs{min-height:36px}
"""

JS = r"""
/* ===== V979: Ask AI can read what the Fuel window shows (read-only data sets; it cannot change fuel records) ===== */
(function(){const X=(window.AIW_X=window.AIW_X||{ds:[]});X.ds=X.ds||[];
 const C=()=>{try{return window.FA9&&FA9.cur&&FA9.cur.ready?FA9.cur:null;}catch(e){return null;}};
 const r2=v=>v==null||isNaN(v)?'':Math.round(v*100)/100,usd=c=>c==null||isNaN(c)?'':c/100;
 X.ds.push(function(D,add){
  add('fuel_report',()=>{const c=C();if(!c)return [];const p=c.S.p,d=c.derive(p);
    return d.rows.map(r=>({period_start:p.start,period_end:p.end,unit:r.unit,driver:r.driver||'',miles:r.mi==null?'N/A':r2(r.mi),diesel_gallons:r2(r.g),diesel_cost:usd(r.costC),cost_per_mile:r2(r.cpm),mpg:r2(r.mpg),condition:r.status,audit_findings:(r.findings||[]).map(f=>f.text).join('; ')}));},
   'Fuel window, Report tab: one row per truck for the period currently shown in the Fuel window (miles, diesel gallons, billed diesel cost, cost per mile, MPG, condition, audit findings). Empty when the Fuel window is not open. Read-only.');
  add('fuel_purchases',()=>{const c=C();if(!c)return [];
    return c.PURCHASES.filter(x=>!x.void).map(x=>({date:x.date||'',time:x.time||'',unit:x.unitRaw||'',driver:x.driver||'',product:x.product||'',gallons:x.qtyK==null?'':x.qtyK/1000,retail:usd(x.retailC),discount:usd(x.discC),billed:usd(x.netC),vendor:x.vendor||'',city:x.city||'',state:x.state||'',provider:x.provider||'',transaction:x.txn||''}));},
   'Fuel purchases saved in the Fuel window (one row per product line: date, truck, product, gallons, retail, discount, billed amount, station). Empty when the Fuel window is not open. Read-only.');
 });
 const FA={open:false,q:'',err:''};let n=0;
 const go=()=>{try{if(window.AIW&&AIW._reg){AIW._reg('fuel',{group:'fuel',title:'Fuel',tab:'Fuel window',cf:{A:()=>FA,ask:async()=>{},clear:()=>{},res:A=>({text:'',err:A.err,on:false})}});return;}}catch(e){}if(++n<40)setTimeout(go,500);};go();
})();
"""


def patch(s):
    assert 'v979-clk' in s and 'menuAt' in s and 'drawPbar' in s, 'Fuel module 979 not in the page'
    a = "/* V976 Mileage reports: styles */\n(function(){const st=document.createElement('style');st.id='v977mCss';"
    s = rep(s, a, JS + "(function(){const st=document.createElement('style');st.id='v979Css';st.textContent=" + json.dumps(CSS) + ";document.head.append(st);})();\n" + a)
    return s
