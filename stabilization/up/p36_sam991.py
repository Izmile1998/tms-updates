"""1.0.991 - Samsara mileage fill: no flicker while "today" is re-read.
For a period that includes today, the end reading is asked from Samsara again every 10 minutes. Until that answer
arrived, a truck whose miles depend on it showed as "no miles" for a second or two (Fuel: the "fuelled, no miles"
count went 1 -> 2 -> 1; Maintenance Reports > Mileage: N/A then a number). Now the last answer of the same day stays
in use until the new one arrives. Read-only: nothing is saved, no extra Samsara calls, no change to saved readings."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, "SAM.odo[x.at]=L;if(x.d<today())samPut(",
            "SAM.odo[x.at]=L;if(x.d>=today())SAM.odoT={d:today(),co:SAM.co,L};if(x.d<today())samPut(")
    s = rep(s, "function samOdoMap(d){const L=SAM.odo[samAt(d)];if(!L)return null;",
            "function samOdoMap(d){let L=SAM.odo[samAt(d)];if(!L&&SAM.odoT&&SAM.odoT.co===SAM.co&&d>=today()&&SAM.odoT.d===today())L=SAM.odoT.L;if(!L)return null;")
    s = rep(s, "if(w.length)samOdoLoad(w);return o;}", "if(w.length)samOdoLoad(w);try{if(o&&o.mi==null&&w.some(d=>SAM.busy['o:'+samAt(d)]))o.samWait=true;}catch(e){}return o;}")
    return s
