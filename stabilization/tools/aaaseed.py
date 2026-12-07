import json
from taaa4 import WO,TR,INV,TOLL
def SEED():
    return f"""(()=>{{const W={json.dumps(WO)},T={json.dumps(TR)};db.workorders=W.map(([id,u,t,rp,is,d])=>({{id,unit:u,unitType:'Truck',status:'Completed',opened:d,completedDate:d,vendor:'Shop',problem:'Issue: '+is,responsibleParty:rp,lines:[{{d:'work',qty:1,rate:t,serviceDate:d}}]}}));
          db.workorders.push({{id:'401',unit:'T-77',unitType:'Trailer',status:'Completed',opened:'2026-11-20',completedDate:'2026-11-20',vendor:'Shop',problem:'Truck #: 587198\\nIssue: TRAILER LIGHTS REPAIR',responsibleParty:'DILMUROD AKA',lines:[{{qty:1,rate:210,serviceDate:'2026-11-20'}}]}});
          db.workorders.push({{id:'402',unit:'T-88',unitType:'Trailer',status:'Completed',opened:'2026-11-21',completedDate:'2026-11-21',vendor:'Shop',problem:'Issue: TRAILER TIRE',responsibleParty:'COMPANY',lines:[{{qty:1,rate:300,serviceDate:'2026-11-21'}}]}});
          T.forEach(([t,v,mk,md,y,ls])=>{{const x=trucksData.find(z=>String(z.truck)===t);if(x)Object.assign(x,{{vin:v,make:mk,model:md,year:y}});else trucksData.push({{truck:t,vin:v,make:mk,model:md,year:y,status:'Active'}});db.fleet=db.fleet||[];const f=db.fleet.find(z=>z.id===t);if(f)f.leasing=ls;else db.fleet.push({{id:t,leasing:ls,drv:[]}});}});
          const fixL=l=>{{if(l.from_!==undefined){{l.from=l.from_;delete l.from_;}}if(l.frm){{l.from=l.frm;delete l.frm;}}return l;}};
          db.leaseInv={json.dumps(INV)}.map(i=>Object.assign(i,{{lines:i.lines.map(fixL)}}));db.tollInv={json.dumps(TOLL)};db.aaaExp=[];db.aaaRec=[];db.aaaAudit=[];delete db.aaaLease;save();return 1}})()"""
