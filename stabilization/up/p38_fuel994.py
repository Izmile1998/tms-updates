"""1.0.994 - Fuel host: the Fuel window takes its Report miles only from uploaded miles files.
The bridge no longer gives the Fuel window the saved odometer history or the Samsara mileage question, the Samsara
answer no longer reloads the Fuel window, and the new per-week miles lists (fuel:mdy<Monday>) follow the same
"keep the copy already in the cloud" rule as the other fuel lists. Nothing outside Fuel changes."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, " odoHist:()=>{try{return db.mileHist||{};}catch(e){return {};}},\n"
               " mileCalc:(a,s,e,m)=>PCSMILE.calc(a,s,e,m),\n"
               " mileFill:(u,r,p)=>{try{return window.PCSSAM&&PCSSAM.fill?PCSSAM.fill(u,r,p):r;}catch(e){return r;}},\n"
               " mileRev:()=>{try{return window.PCSSAM&&PCSSAM.rev?PCSSAM.rev():0;}catch(e){return 0;}},   /* the one mileage calculation, shared with Maintenance Reports > Mileage */\n", "")
    s = rep(s, "if(samShown())rr();try{if(mdiWindows.has('fuelpurchases')&&window.FA9&&FA9.cur)FA9.cur.reload(false);}catch(e){}};   /* the Fuel report shows the same miles */",
               "if(samShown())rr();};")
    s = rep(s, "/^fuel:(led|mil|wk)\\d|^fuel:frdrv$/", "/^fuel:(led|mil|wk|mdy)\\d|^fuel:frdrv$/")
    return s
