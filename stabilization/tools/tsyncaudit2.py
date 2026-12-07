"""Sync audit part 2: work order locks and saving an open editor after someone else changed the record."""
import asyncio, json, time
import tmulti as T
from playwright.async_api import async_playwright
OUT=__import__('os').environ.get('SYNC_OUT2','C:/Users/USER/Desktop/PCS/audit/sync_results2.json'); RES=[]
def rec(sid,name,expected,actual,passed,notes=''):
    RES.append({'id':sid,'scenario':name,'expected':expected,'actual':actual,'result':'PASS' if passed else ('FAIL' if passed is False else 'OBSERVED'),'notes':notes})
    print(sid,('PASS' if passed else 'FAIL' if passed is False else 'OBS'),name,'|',str(actual)[:300],flush=True)
def server_wos():
    for r in T.http('/dump')['rows']:
        if r['key']=='db:workorders': return {w['id']:w for w in r['value']}
    return {}
def mkwo(i,**k):
    w={'id':i,'unit':'585512','truck':'585512','status':'Open','date':'2026-12-05','opened':'2026-12-05','notes':'','po':'','vendor':'','lines':[{'code':'L1','description':'Audit line','qty':1,'rate':100}],'services':[],'files':[]}; w.update(k); return w
async def push(pc,js): return await pc.ev("(()=>{"+js+";save();cloudFlushNow();return 1})()")
async def main():
    T.cfg(reset=1, delay=120, echo_delay=400, lose_next=0, fail_all=0)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-a',admin=True).start(br); B = await T.PC('B','wade','uid-b').start(br)
        await push(A,"db.workorders=(db.workorders||[]).filter(w=>!/^AUD-/.test(w.id));db.workorders.push("+json.dumps(mkwo('AUD-21'))+");db.workorders.push("+json.dumps(mkwo('AUD-22'))+")")
        await A.pg.wait_for_timeout(3000)
        # S16 lock
        await A.ev("(()=>{setRibbon('fleet');mdiOpen('workorders');v9OpenWO('AUD-21');return 1})()"); await A.pg.wait_for_timeout(2500)
        await B.ev("(()=>{window.__nt=[];const o=v13Notice;v13Notice=function(m,t){window.__nt.push(t+': '+m);return o.apply(this,arguments)};setRibbon('fleet');mdiOpen('workorders');v9OpenWO('AUD-21');return 1})()"); await B.pg.wait_for_timeout(2500)
        await B.pg.screenshot(path='C:/Users/USER/Desktop/PCS/audit/PKG/11_Database_and_Synchronization/08_Multi_User_Tests/S16_B_opens_work_order_locked_by_A.png')
        nt=await B.ev("JSON.stringify(window.__nt)"); locks=[r['key'] for r in T.http('/dump')['rows'] if r['key'].startswith('lock:')]
        rec('S16','A has work order AUD-21 open; B opens the same work order','B is told it is in use and gets it read-only (record lock in kv_store lock:<id>)',{'B_notices':nt,'lock_rows_on_server':locks},'In Use' in nt or 'Read-Only' in nt)
        await A.ev("(()=>{[...mdiWindows.keys()].filter(k=>/^wo-detail:|^editor/.test(k)).forEach(k=>{try{mdiTryClose(k,true)}catch(e){}});return 1})()"); await A.pg.wait_for_timeout(2500)
        await B.ev("(()=>{[...mdiWindows.keys()].filter(k=>/^wo-detail:|^editor/.test(k)).forEach(k=>{try{mdiTryClose(k,true)}catch(e){}});return 1})()"); await B.pg.wait_for_timeout(2500)
        # S17 B has the work order open (editable), A changes the PO through a path that does not take the lock, B presses Save without touching the PO
        await B.ev("(()=>{v9OpenWO('AUD-22');return 1})()"); await B.pg.wait_for_timeout(2500)
        await push(A,"db.workorders.find(w=>w.id==='AUD-22').po='PO-A-S17'")
        await A.pg.wait_for_timeout(3000)
        info=await B.ev("""(()=>{const f=document.querySelector('.mdi-child[data-mdi-key^="wo-detail:AUD-22"] form, form.wo-form');const po=f&&f.querySelector('[name=po]');return JSON.stringify({form:!!f,po_field:po?po.value:null,db_po:db.workorders.find(w=>w.id==='AUD-22').po,buttons:[...document.querySelectorAll('.mdi-child[data-mdi-key^="wo-detail:AUD-22"] button')].map(b=>b.innerText.trim()).filter(Boolean).slice(0,12)})})()""")
        await B.pg.screenshot(path='C:/Users/USER/Desktop/PCS/audit/PKG/11_Database_and_Synchronization/08_Multi_User_Tests/S17_B_open_editor_after_A_change.png')
        clicked=await B.ev("""(()=>{const b=[...document.querySelectorAll('.mdi-child[data-mdi-key^="wo-detail:AUD-22"] button')].find(b=>/^save/i.test(b.innerText.trim()));if(b){b.click();return b.innerText.trim();}return ''})()""")
        await B.pg.wait_for_timeout(4000)
        sv=server_wos().get('AUD-22',{})
        rec('S17','B has a work order open; A changes its PO (path without the lock); B presses Save without touching the PO','A\'s PO is kept',{'before_save':json.loads(info),'save_button':clicked,'server_po_after_B_save':sv.get('po')},None if not clicked else sv.get('po')=='PO-A-S17','If no Save button was found the result is recorded as observed only.')
        json.dump(RES,open(OUT,'w'),indent=1)
        await br.close()
asyncio.run(main())
