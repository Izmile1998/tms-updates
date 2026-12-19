"""1.1.13 - Invoices > New Dispute: pressing the dispute flag again no longer opens another New Dispute window for
the same charge. The window that is already open comes to the front. If a dispute was already saved for that charge
(same invoice, unit and amount), that dispute is opened instead of a second one being started. No storage change."""
def patch(s):
    assert s.count('V1113') == 0
    a = "else d=LI.mkD(null,null);dwOpen({isNew:1,d,pair});},"
    assert s.count(a) == 1
    b = ("else d=LI.mkD(null,null);"
         "/* V1113 */{const src=String(invId||'')+'|'+String(unit||'');"
         "for(const k of Object.keys(LI.dw)){const D=LI.dw[k];if(k.indexOf('ldisp:')===0&&D&&D.isNew&&D.src===src&&mdiWindows.has(k)){mdiFocus(k);return;}}"
         "if(invId&&d.unit){const ex=DSP().find(x=>x.invId===invId&&String(x.unit)===String(d.unit)&&(x.amount==null||d.amount==null||Math.abs(Number(x.amount)-Number(d.amount))<0.005));if(ex){LI.dlgD(ex.id);return;}}"
         "dwOpen({isNew:1,d,pair,src});}},")
    return s.replace(a, b)
