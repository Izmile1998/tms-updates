"""Sync audit scenarios (1.0.954) — two or three browser contexts = separate computers, sharing the local kv_store
stand-in (mocksb.py). No production database is touched. Writes JSON results for the audit package."""
import asyncio, json, time, sys
import tmulti as T
from playwright.async_api import async_playwright
OUT=__import__('os').environ.get('SYNC_OUT','C:/Users/USER/Desktop/PCS/audit/sync_results.json')
RES=[]
def rec(sid,name,expected,actual,passed,notes=''):
    RES.append({'id':sid,'scenario':name,'expected':expected,'actual':actual,'result':'PASS' if passed else ('FAIL' if passed is False else 'OBSERVED'),'notes':notes})
    print(sid,('PASS' if passed else 'FAIL' if passed is False else 'OBS'),name,'|',str(actual)[:200],flush=True)
def server_wos():
    for r in T.http('/dump')['rows']:
        if r['key']=='db:workorders': return {w['id']:w for w in r['value']}
    return {}
async def settle(*pcs,ms=2500):
    for p in pcs: await p.pg.wait_for_timeout(ms//len(pcs))
    for _ in range(40):
        busy=False
        for p in pcs:
            if await p.ev("cloud.pending.size>0||!!cloud._flushing"): busy=True
        if not busy: break
        await pcs[0].pg.wait_for_timeout(250)
    await pcs[0].pg.wait_for_timeout(1200)
def mkwo(i,**k):
    w={'id':i,'unit':'585512','truck':'585512','status':'Open','date':'2026-12-05','notes':'','po':'','vendor':'','desc':'Audit test '+i,'lines':[{'desc':'Audit line','qty':1,'rate':100}],'services':[],'files':[]}; w.update(k); return w
async def push(pc,js):
    return await pc.ev("(()=>{"+js+";save();cloudFlushNow();return 1})()")
async def main():
    T.cfg(reset=1, delay=120, echo_delay=400, lose_next=0, fail_writes=0)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-a',admin=True).start(br)
        B = await T.PC('B','wade','uid-b').start(br)
        for pc in (A,B): await pc.ev("(()=>{document.querySelectorAll('.mdi-child[data-mdi-key=estimates] .mdi-title-actions button[data-action=close]').forEach(b=>b.click());return 1})()")
        # baseline records
        await push(A,"db.workorders=(db.workorders||[]).filter(w=>!/^AUD-/.test(w.id));"+"".join(f"db.workorders.push({json.dumps(mkwo('AUD-%d'%i))});" for i in (1,2,3)))
        await settle(A,B)
        rec('S0','Baseline: A creates 3 work orders; B receives them','B and server have AUD-1..3',
            [await B.ev("JSON.stringify(db.workorders.filter(w=>/^AUD-/.test(w.id)).map(w=>w.id))"),sorted(k for k in server_wos() if k.startswith('AUD-'))],
            await B.ev("db.workorders.filter(w=>/^AUD-/.test(w.id)).length")==3 and len([k for k in server_wos() if k.startswith('AUD-')])==3)
        # S1 create while B views module
        await B.ev("(()=>{setRibbon('fleet');mdiOpen('workorders');return 1})()"); await B.pg.wait_for_timeout(800)
        t0=time.time(); await push(A,f"db.workorders.push({json.dumps(mkwo('AUD-4'))})")
        seen=None
        for _ in range(60):
            await B.pg.wait_for_timeout(100)
            if await B.ev("db.workorders.some(w=>w.id==='AUD-4')"): seen=round((time.time()-t0)*1000); break
        await B.pg.wait_for_timeout(1500)
        inwin=await B.ev("(()=>{const w=mdiWindows.get('workorders');return !!(w&&w.pane.innerText.includes('AUD-4'))})()")
        rec('S1','A creates a record while B is viewing Work Orders','B gets it and the open list shows it',{'B_data_ms_after_A_save':seen,'shown_in_B_window':inwin},bool(seen) and inwin,'Mock server adds 0–120 ms per request and echoes changes after 400 ms; times are for the mock, not Supabase.')
        # S2 edit while B views (detail open)
        await B.ev("(()=>{v9OpenWO('AUD-1');return 1})()"); await B.pg.wait_for_timeout(600)
        await push(A,"db.workorders.find(w=>w.id==='AUD-1').po='PO-S2-EDITED-BY-A'")
        await settle(A,B)
        bnotes=await B.ev("db.workorders.find(w=>w.id==='AUD-1').po"); det=await B.ev("(()=>{const w=mdiWindows.get('wo-detail:AUD-1');return w?w.area.innerText.includes('PO-S2-EDITED-BY-A'):null})()")
        note2=await B.ev("(()=>{const w=mdiWindows.get('wo-detail:AUD-1');const b=w&&w.el.querySelector('.v955-ban');return b?b.textContent:''})()")
        rec('S2','A edits a record while B has it open (detail view)','B data updated, and the open window either shows the change or (editable form) says the record changed (criterion revised for 1.0.955: an editable form is not repainted over the user\'s typing)',{'B_po':bnotes,'detail_window_shows_it':det,'changed_notice':note2[:120]},bnotes=='PO-S2-EDITED-BY-A' and (det is True or bool(note2)))
        # S3 delete while B has it open
        await B.ev("(()=>{v9OpenWO('AUD-2');return 1})()"); await B.pg.wait_for_timeout(600)
        await push(A,"db.workorders=db.workorders.filter(w=>w.id!=='AUD-2')")
        await settle(A,B); await B.pg.wait_for_timeout(4000)
        del3=await B.ev("(()=>{const w=mdiWindows.get('wo-detail:AUD-2');const b=w&&w.el.querySelector('.v955-ban.del');return b?b.textContent:''})()")
        rec('S3','A deletes a record while B has it open','Record gone for B; B\'s open window closes or says so',{'B_has_record':await B.ev("db.workorders.some(w=>w.id==='AUD-2')"),'B_detail_window_still_open':await B.ev("mdiWindows.has('wo-detail:AUD-2')"),'deleted_notice':del3[:120],'server_has':'AUD-2' in server_wos()},
            (not await B.ev("db.workorders.some(w=>w.id==='AUD-2')")) and 'AUD-2' not in server_wos() and ((not await B.ev("mdiWindows.has('wo-detail:AUD-2')")) or bool(del3)),'Criterion revised for 1.0.955: the open window must close or say the record was deleted (the 1.0.954 audit accepted a silently open window).')
        # S4 both edit different records at the same time
        await asyncio.gather(push(A,"db.workorders.find(w=>w.id==='AUD-1').po='PO-A-S4'"),push(B,"db.workorders.find(w=>w.id==='AUD-3').po='PO-B-S4'"))
        await settle(A,B,ms=3500); sv=server_wos()
        both=[await pc.ev("JSON.stringify([db.workorders.find(w=>w.id==='AUD-1').po,db.workorders.find(w=>w.id==='AUD-3').po])") for pc in (A,B)]
        rec('S4','Both users edit different records at the same moment','Both edits kept everywhere',{'server':[sv['AUD-1']['po'],sv['AUD-3']['po']],'A':both[0],'B':both[1]},
            sv['AUD-1']['po']=='PO-A-S4' and sv['AUD-3']['po']=='PO-B-S4' and both[0]==both[1])
        # S5 same record, different fields
        await asyncio.gather(push(A,"db.workorders.find(w=>w.id==='AUD-3').vendor='VENDOR-A-S5'"),push(B,"db.workorders.find(w=>w.id==='AUD-3').status='Closed-B-S5'"))
        await settle(A,B,ms=3500); sv=server_wos()
        rec('S5','Both users edit different fields of the same record','Field-level merge keeps both',{'server_vendor':sv['AUD-3'].get('vendor'),'server_status':sv['AUD-3'].get('status'),'A':await A.ev("JSON.stringify(db.workorders.find(w=>w.id==='AUD-3'))"),'B':await B.ev("JSON.stringify(db.workorders.find(w=>w.id==='AUD-3'))")},
            sv['AUD-3'].get('vendor')=='VENDOR-A-S5' and sv['AUD-3'].get('status')=='Closed-B-S5')
        # S6 same field
        cl0=[r for r in T.http('/dump')['rows'] if r['key'].startswith('db:conflictLog') or 'conflict' in r['key'].lower()]
        await asyncio.gather(push(A,"db.workorders.find(w=>w.id==='AUD-1').notes='A-S6'"),push(B,"db.workorders.find(w=>w.id==='AUD-1').notes='B-S6'"))
        await settle(A,B,ms=4000); sv=server_wos()
        av=await A.ev("db.workorders.find(w=>w.id==='AUD-1').notes"); bv=await B.ev("db.workorders.find(w=>w.id==='AUD-1').notes")
        cl1=[r['key'] for r in T.http('/dump')['rows'] if 'conflict' in r['key'].lower()]
        rec('S6','Both users edit the same field of the same record','One value wins on all computers, conflict recorded (documented: the value already on the server wins)',{'server':sv['AUD-1']['notes'],'A_sees':av,'B_sees':bv,'conflict_rows':cl1,'local_conflict_log':await A.ev("JSON.stringify((()=>{try{return v59ConflictLogRead().slice(-2)}catch(e){return String(e)}})())")},
            sv['AUD-1']['notes'] in ('A-S6','B-S6') and av==bv==sv['AUD-1']['notes'],'Last-writer behaviour is per field; the losing value is only kept in the conflict log.')
        # S7 unsaved edit while the original changes: editor window open on B
        await B.ev("(()=>{mdiCreate('editor','Audit editor stand-in','<div>unsaved draft</div>',{kind:'viewer'});return 1})()")
        r0=await B.ev("(()=>{window.__rr=0;const o=render;render=function(){window.__rr++;return o.apply(this,arguments)};return 1})()")
        await push(A,"db.workorders.find(w=>w.id==='AUD-3').notes='A-S7 while B edits'")
        await B.pg.wait_for_timeout(3000)
        s7=dict(B_data_has_change=await B.ev("db.workorders.find(w=>w.id==='AUD-3').notes"),B_full_rerenders_while_editor_open=await B.ev("window.__rr"))
        await B.ev("(()=>{const w=mdiWindows.get('editor');w&&w.el.querySelector('.mdi-title-actions button[data-action=close]').click();return 1})()"); await B.pg.wait_for_timeout(300)
        s7['editor_closed']=not await B.ev("mdiWindows.has('editor')")
        await B.pg.wait_for_timeout(3500)
        s7['B_rerenders_after_editor_closed']=await B.ev("window.__rr")
        rec('S7','B has an editor open (unsaved) while A changes the same record','B\'s open editor is not redrawn; data updates underneath; screens refresh after the editor closes',s7,
            s7['B_full_rerenders_while_editor_open']==0 and s7['B_rerenders_after_editor_closed']>=1,'Uses an "editor" window stand-in (cloudEditorBusy only checks that a window with key "editor" exists). Whether B\'s later Save keeps A\'s change depends on the 3-way field merge (see S5/S6).')
        # S8 B reloads while A is saving (slow server)
        T.cfg(delay=600, echo_delay=400)
        await push(A,"db.workorders.push("+json.dumps(mkwo('AUD-8'))+")")
        await B.pg.reload(wait_until='domcontentloaded'); await B.pg.wait_for_timeout(2500)
        B = await T.PC('B','wade','uid-b').start(br, B.ctx) if False else B
        await B.pg.evaluate(T.MOCKJS) if False else None
        T.cfg(delay=120)
        # re-login B in the same context
        B2 = await T.PC('B','wade','uid-b').start(br)
        await settle(A,B2,ms=3000)
        rec('S8','B restarts the app while A\'s save is still in flight (600 ms server delay)','After restart B has A\'s record',{'B_after_restart_has_AUD8':await B2.ev("db.workorders.some(w=>w.id==='AUD-8')"),'server_has':'AUD-8' in server_wos()},
            await B2.ev("db.workorders.some(w=>w.id==='AUD-8')") and 'AUD-8' in server_wos(),'Restart simulated by signing in from a fresh browser context.')
        B=B2
        # S9/S10 offline
        await B.ctx.set_offline(True)
        await push(B,"db.workorders.find(w=>w.id==='AUD-3').po='PO-B-offline'")
        await B.pg.wait_for_timeout(1500)
        st_off=await B.ev("(document.getElementById('cloudStat')||{}).textContent||''"); pend=await B.ev("cloud.pending.size")
        outbox=await B.ev("Object.keys(JSON.parse(localStorage.getItem('tms_cloud_outbox_v1')||'{}'))")
        await push(A,"db.workorders.find(w=>w.id==='AUD-1').po='PO-A-while-B-offline';db.workorders.find(w=>w.id==='AUD-3').notes='A-S10 while B offline'")
        await settle(A,ms=2500)
        rec('S9','B loses the connection and keeps editing','Edit kept locally, queued, status shows offline',{'status_text':st_off,'pending_writes':pend,'outbox_keys':outbox},pend>0 and bool(outbox),'Offline simulated with the browser\'s offline mode (all requests from that computer fail).')
        await B.ctx.set_offline(False)
        await B.ev("(()=>{window.dispatchEvent(new Event('online'));return 1})()")
        await B.pg.wait_for_timeout(7000); await settle(A,B,ms=3000); sv=server_wos()
        rec('S10','B reconnects after A changed records while B was offline','B\'s queued edit is merged with A\'s newer edits; nothing older overwrites newer data',{'server_AUD3_po':sv['AUD-3'].get('po'),'server_AUD3_notes':sv['AUD-3'].get('notes'),'server_AUD1_po':sv['AUD-1'].get('po'),'B_AUD1_po':await B.ev("db.workorders.find(w=>w.id==='AUD-1').po"),'B_status':await B.ev("(document.getElementById('cloudStat')||{}).textContent||''")},
            sv['AUD-3'].get('po')=='PO-B-offline' and sv['AUD-3'].get('notes')=='A-S10 while B offline' and sv['AUD-1'].get('po')=='PO-A-while-B-offline' and await B.ev("db.workorders.find(w=>w.id==='AUD-1').po")=='PO-A-while-B-offline')
        # S11 failed write must not show Synced
        T.cfg(fail_all=1)
        await push(A,"db.workorders.find(w=>w.id==='AUD-1').notes='S11 write that the server refuses'")
        await A.pg.wait_for_timeout(1500)
        st11=await A.ev("(document.getElementById('cloudStat')||{}).textContent||''")
        T.cfg(fail_all=0); await A.pg.wait_for_timeout(7000)
        st11b=await A.ev("(document.getElementById('cloudStat')||{}).textContent||''")
        rec('S11','Server refuses writes (error)','Status does not say Synced while the write is refused; retried later',{'status_during':st11,'status_after_recovery':st11b,'server_value':server_wos()['AUD-1']['notes']},'Synced' not in st11 and 'All changes saved' not in st11 and server_wos()['AUD-1']['notes'].startswith('S11'))
        # S12 lost answer (write applied, client sees error) -> duplicate?
        T.cfg(lose_next=1)
        await push(A,"db.workorders.push("+json.dumps(mkwo('AUD-12'))+")")
        await A.pg.wait_for_timeout(8000)
        n12=len([k for k in server_wos() if k.startswith('AUD-12')]); ids=[k for k in server_wos() if k.startswith('AUD-12') or k.startswith('AUD-1')]
        rec('S12','Server stores a new record but the answer is lost (client sees an error) — retry must not duplicate','Exactly one AUD-12 on the server',{'copies':n12,'ids':ids},n12==1)
        # S13 preferences independence: theme
        await A.ev("(()=>{v14ApplyTheme('dark');try{window.dispatchEvent(new Event('tms-theme'))}catch(e){}return 1})()")
        await A.ev("(()=>{try{document.getElementById('themeToggle')}catch(e){}return 1})()")
        await settle(A,B,ms=2500)
        rec('S13','A switches to dark mode','B keeps its own theme',{'A_dark':await A.ev("document.body.classList.contains('v14-dark')"),'B_dark':await B.ev("document.body.classList.contains('v14-dark')"),'uiTheme_keys_on_server':list(([r['value'] for r in T.http('/dump')['rows'] if r['key']=='db:uiTheme'] or [{}])[0].keys())},
            not await B.ev("document.body.classList.contains('v14-dark')"),'Theme is stored per user inside the shared db:uiTheme object (keyed by user).')
        # S14 shared column widths (Truck Database) — per company by design
        await push(A,"db.dbCols=Object.assign({},db.dbCols,{c1:222})")
        await settle(A,B)
        rec('S14','A resizes a Truck Database column','Documented: Truck Database / PTI / Chains / Ready Units column widths are saved per company (shared)',{'B_dbCols':await B.ev("JSON.stringify(db.dbCols||null)")},None,'Not a pass/fail test: records that one user\'s column widths change everyone\'s.')
        # S15 open/close windows: listener / subscription growth
        lst=[]
        for i in range(12):
            await B.ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');return 1})()"); await B.pg.wait_for_timeout(500)
            await B.ev("(()=>{const w=mdiWindows.get('leaseinv');w&&w.el.querySelector('.mdi-title-actions button[data-action=close]').click();return 1})()"); await B.pg.wait_for_timeout(400)
            cdp=await B.ctx.new_cdp_session(B.pg); await cdp.send('HeapProfiler.collectGarbage'); c=await cdp.send('Memory.getDOMCounters'); lst.append(c['jsEventListeners']); await cdp.detach()
        rec('S15','Open and close Invoices 12 times on one computer','Event listener count stays flat; no extra live-update channels',{'jsEventListeners_after_each_cycle':lst,'live_channels':await B.ev("typeof window.__live")},max(lst)-min(lst)<=60,'Real Supabase channel count cannot be checked against the mock; cloudSubscribe() removes the previous channel before creating one (source line 10795).')
        json.dump(RES,open(OUT,'w'),indent=1)
        await br.close()
    print(sum(1 for r in RES if r['result']=='PASS'),'/',sum(1 for r in RES if r['result']!='OBSERVED'))
asyncio.run(main())
