"""1.1.2 - Fuel sync and import safety (Stage C). The sync engine and its upload queue stay as they are.

1. Upload queue, crash-safe for Fuel: when the Fuel window changes a list, a small "not uploaded yet" note for that list
   (with the version the change was made from) is written to the local database in the same transaction as the list.
   It is removed once the database has confirmed the list. If the app is closed or killed before the upload queue itself
   reached the disk, the next sign-in finds the note and hands the list to the engine's own "restore waiting changes"
   step (cloudRestoreOutbox), which re-bases it on the current server copy and uploads it. Before, such a change was
   replaced by the server copy at sign-in.
2. Two people changing the same Fuel value: amounts and quantities (netC, retailC, discC, feeC, qtyK ...) were unknown to
   the engine's list of money fields. In a Fuel list such a value is now never replaced automatically: the saved value
   stays and the case is listed for review. Lists inside a Fuel record changed by both (quantity corrections of the same
   purchase, miles history) keep the entries of both, and the case is listed for review.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

CLOUD_FUEL_Q = r"""
/* V112: Fuel lists changed on this computer and not confirmed by the database yet (kept beside the lists, same transaction) */
function cloudFuelP(){try{const V=window.V964;return V&&V.ok&&V.part?V.part:null;}catch(e){return null;}}
function cloudFuelMark(name){const P=cloudFuelP();if(!P||!cloud.on||!cloud.company)return;const Q=LSP+cloud.company+'_fuelq';if(P.get(Q,name)!=null)return;
 const b=cloud.base[cloud.company+'/fuel:'+name];try{P.set(Q,name,JSON.stringify({b:b===undefined?null:b,t:v963Now(),u:cloud.me||''}));}catch(e){}}
function cloudFuelSweep(){const P=cloudFuelP();if(!P||!cloud.on||!cloud.company||cloud._flushing||cloud.applying)return 0;const K=LSP+cloud.company+'_fuel',Q=K+'q';let left=0;
 for(const n of P.names(Q)){const id=cloud.company+'/fuel:'+n;if(cloud.pending.has(id)||(cloud.inflight&&cloud.inflight.has(id)&&cloud._flushing)){left++;continue;}
  if(cloud.base[id]!==undefined&&cloud.base[id]===P.get(K,n))P.del(Q,n);else left++;}
 return left;}
/* at sign-in, before the local copy is replaced: lists with a note that are not in the upload queue are put into it */
function cloudFuelUnsent(company){const P=cloudFuelP();if(!P)return 0;const K=LSP+company+'_fuel',Q=K+'q',names=P.names(Q);if(!names.length)return 0;
 let o={};try{o=JSON.parse(localStorage.getItem(OUTBOX)||'{}')||{};}catch(e){o={};}let n=0;
 for(const nm of names){const id=company+'/fuel:'+nm;if(o[id])continue;const j=P.get(K,nm);if(j==null)continue;let m=null;try{m=JSON.parse(P.get(Q,nm));}catch(e){}
  if(!m||m.b===j)continue;let value;try{value=JSON.parse(j);}catch(e){continue;}
  o[id]={company,key:'fuel:'+nm,value,b:m.b==null?null:m.b,t:m.t||Date.now(),u:m.u||''};n++;}
 if(n){cloudRawSet.call(localStorage,OUTBOX,JSON.stringify(o));try{cloudSyncLog({key:'(fuel)',note:n+' fuel list(s) changed on this computer before it was closed were put back into the upload queue'});}catch(e){}}
 return n;}
/* after sign-in: every Fuel list that waits for upload gets its note again */
function cloudFuelRemark(){const P=cloudFuelP();if(!P||!cloud.company)return;for(const [id,it] of cloud.pending){if(it&&!it.isLock&&it.company===cloud.company&&String(it.key||'').indexOf('fuel:')===0)cloudFuelMark(String(it.key).slice(5));}}
setInterval(()=>{try{cloudFuelSweep();}catch(e){}},4000);
"""

def patch(s):
    # the note container is kept by the storage layer like the Fuel data (one record per list)
    s = rep(s, "isPart=k=>/^classic_tms_demo_v2_.+_fuel$/.test(k);", "isPart=k=>/^classic_tms_demo_v2_.+_fuelq?$/.test(k);")
    s = rep(s, "\nfunction cloudNote(lsKey,raw){\n", CLOUD_FUEL_Q + "function cloudNote(lsKey,raw){\n")
    # sign-in
    s = rep(s, "kup_'+company,txt);}catch{}}\n cloud.applying=true;\n try{for(const k of (window.v964Keys?v964Keys():Object.keys(localStorage)))if((k.indexOf(LSP+compan",
               "kup_'+company,txt);}catch{}}\n try{cloudFuelUnsent(company);}catch(e){console.warn(e);}\n cloud.applying=true;\n try{for(const k of (window.v964Keys?v964Keys():Object.keys(localStorage)))if((k.indexOf(LSP+compan")
    s = rep(s, "\n cloudRestoreOutbox();\n try{setTimeout(v963ResCheckAll,3000);}catch(e){}\n}\n",
               "\n cloudRestoreOutbox();\n try{cloudFuelRemark();}catch(e){}\n try{setTimeout(v963ResCheckAll,3000);}catch(e){}\n}\n")
    # the Fuel window: note first, then the list (both wait for the same write to the local database)
    s = rep(s, "const j=JSON.stringify(o[n]);if(P.set(K,n,j))its.push([n,o[n],j]);}",
               "const j=JSON.stringify(o[n]);if(P.get(K,n)!==j){try{cloudFuelMark(n);}catch(e){}}if(P.set(K,n,j))its.push([n,o[n],j]);}")
    s = rep(s, "     if(age>300&&srv()){res('server');return;}", "     if(age>300&&srv()){try{cloudFuelSweep();}catch(e){}res('server');return;}")
    # the durable check also covers the note
    s = rep(s, "const P=fa9P(),pend=()=>P?P.pending(K):V.dirty.has(K),clean0=!!P&&!pend();",
               "const P=fa9P(),pend=()=>P?(P.pending(K)||P.pending(K+'q')):V.dirty.has(K),clean0=!!P&&!pend();")
    s = rep(s, "       else if(P&&V.writeErr&&!V.writing&&age>1000&&P.held(K))loc=true;}",
               "       else if(P&&V.writeErr&&!V.writing&&age>1000&&(P.held(K)||!P.pending(K))&&(P.held(K+'q')||!P.pending(K+'q'))&&(P.pending(K)||P.pending(K+'q')))loc=true;}")
    # two people, the same Fuel value
    s = rep(s, "const V963_FIN=/^(total|amount|amt|rate|price|cost|tax|other|sub|subtotal|parts|labor|fees?|qty|credit|debit|balance|paid|due|charge|rental|deposit|net|gross)$/i;",
               "const V963_FIN=/^(total|amount|amt|rate|price|cost|tax|other|sub|subtotal|parts|labor|fees?|qty|credit|debit|balance|paid|due|charge|rental|deposit|net|gross|netC|retailC|discC|feeC|qtyK|pTotalC|ppgRaw|dppgRaw)$/i;\n"
               "const V112_FUELFIN=/^(netC|retailC|discC|feeC|qtyK|pTotalC|ppgRaw|dppgRaw|miles)$/;")
    s = rep(s, " if(V963_MILE.test(leaf)||k0==='mileHist'){const ln=v963Num(l),rn=v963Num(r);",
               " if(/^fuel:/.test(String(key||''))){\n"
               "  /* V112: a list inside a Fuel record changed by both (corrections of one purchase, miles history): the entries of both are kept */\n"
               "  if(Array.isArray(l)&&Array.isArray(r)){const out=r.slice();for(const x of l)if(!out.some(y=>v102DeepEqual(x,y)))out.push(x);rec('kept-saved-fuel-both',true);return out;}\n"
               "  /* V112: an amount, a quantity or miles changed by both: the saved value stays, the case is listed for review */\n"
               "  if(V112_FUELFIN.test(leaf)||path.some(p=>V112_FUELFIN.test(String(p)))){rec('kept-saved-fuel-amount',true);return r;}\n"
               " }\n"
               " if(V963_MILE.test(leaf)||k0==='mileHist'){const ln=v963Num(l),rn=v963Num(r);")
    # the same note / correction / condition created on two computers before either had the other's: combined, not renumbered
    s = rep(s, "if(/^fuel:(led|mil|wk|mdy)\\d|^fuel:frdrv$/.test(String(key||'')))continue; /* V976: keep the copy already in the cloud */ renumberOurs(k,v);continue;}",
               "if(/^fuel:(led|mil|wk|mdy)\\d|^fuel:frdrv$/.test(String(key||'')))continue; /* V976: keep the copy already in the cloud */ "
               "if(/^fuel:(fnotes|fmarks)$/.test(String(key||''))){res.set(k,v963Pick(undefined,v,rv,[String(k)],key));continue;} /* V112 */ renumberOurs(k,v);continue;}")
    return s
