import asyncio, tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1, delay=200, echo_delay=800)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True, args=['--no-sandbox'])
        A = await T.PC('A','izzy','uid-izzy',admin=True).start(br)
        await A.pg.wait_for_timeout(4000)
        a=await A.ev("[(v5Aux.vendorslist||[]).length,!!(cloud&&cloud.sb),String(activeCompany)]"); print('A after sign-in:',a)
        await A.ev("(()=>{v5Aux.vendorslist=v5Aux.vendorslist.filter(v=>v.name!=='Transteck');v5AuxSave();return 1})()")
        await A.pg.wait_for_timeout(4000)
        B = await T.PC('B','wade','uid-wade').start(br); await B.pg.wait_for_timeout(5000)
        b0=await B.ev("(()=>{const o=JSON.parse(localStorage.getItem(STORE+'_listdata')||'null');return [o?Object.keys(o):null,o&&o.vendorslist?o.vendorslist.length:-1,STORE]})()");print("B storage",b0);await B.ev("setRibbon('lists');mdiOpen('vendorslist')");await B.pg.wait_for_timeout(800);t=await B.ev("document.querySelector('.mdi-child[data-mdi-key=vendorslist]').innerText");print("B window shows Nacarato:","Nacarato" in t,"Transteck:","Transteck" in t);b=await B.ev("[(v5Aux.vendorslist||[]).length,(v5Aux.vendorslist||[]).some(v=>v.name==='Transteck'),new Set(v5Aux.vendorslist.map(v=>v.name)).size]"); print('B (second computer):',b)
        await A.pg.wait_for_timeout(3000)
        a2=await A.ev("[(v5Aux.vendorslist||[]).length,(v5Aux.vendorslist||[]).some(v=>v.name==='Transteck')]"); print('A later:',a2)
        print('PASS' if a[0]==68 and b==[67,False,67] and a2==[67,False] else 'FAIL')
        await br.close()
asyncio.run(main())
