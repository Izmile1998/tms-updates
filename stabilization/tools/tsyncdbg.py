import asyncio, json, time
import tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=120, echo_delay=400, lose_next=0, fail_all=0)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-a',admin=True).start(br); B = await T.PC('B','wade','uid-b').start(br)
        wo={'id':'AUD-1','unit':'585512','status':'Open','po':'','lines':[{'qty':1,'rate':1}],'services':[],'files':[]}
        await A.ev("(()=>{db.workorders.push("+json.dumps(wo)+");save();cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(3000)
        await B.ev("(()=>{window.__log=[];const o=cloudRefreshUi;window.cloudRefreshUi=function(){window.__log.push('refresh uiData='+cloud.uiData+' busy='+cloudEditorBusy());return o.apply(this,arguments)};const o2=cloudOnChange;window.cloudOnChange=function(p){window.__log.push('change '+(p.new&&p.new.key)+' pending='+cloud.pending.has('westmore/'+(p.new&&p.new.key)));return o2.apply(this,arguments)};const o3=v9RefreshDetail;window.v9RefreshDetail=function(id){window.__log.push('refreshDetail '+id);return o3.apply(this,arguments)};v9OpenWO('AUD-1');return 1})()")
        await B.pg.wait_for_timeout(800)
        await A.ev("(()=>{db.workorders.find(w=>w.id==='AUD-1').po='PO-X';save();cloudFlushNow();return 1})()"); await A.pg.wait_for_timeout(4000)
        print(await B.ev("JSON.stringify(window.__log)"))
        print(await B.ev("JSON.stringify([db.workorders.find(w=>w.id==='AUD-1').po, mdiWindows.get('wo-detail:AUD-1').area.innerText.slice(0,200), cloud.pending.size, [...cloud.pending.keys()]])"))
        await br.close()
asyncio.run(main())
