import asyncio,json
import tmulti as T
from playwright.async_api import async_playwright
async def main():
    T.cfg(reset=1,delay=0,echo_delay=0,lose_next=0,fail_all=0)
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
        A=await T.PC('A','izzy','uid-a',admin=True).start(br)
        await A.ev("(()=>{db.workorders.push({id:'SAF-0',unit:'585512',truck:'585512',unitType:'Truck',status:'Open',opened:'2026-12-05',notes:'orig',vendor:'V0',po:'',problem:'p',lines:[{code:'L1',description:'x',qty:1,rate:100}],services:[],files:[]});save();cloudFlushNow();setRibbon('fleet');mdiOpen('workorders');v9OpenWO('SAF-0');return 1})()")
        await A.pg.wait_for_timeout(2500)
        print(await A.ev("JSON.stringify({form:!!document.querySelector('#departmentForm.wo-form'),names:[...document.querySelectorAll('#departmentForm [name]')].map(e=>e.name+':'+e.type+':'+(e.offsetParent?'v':'h')),save:[...document.querySelectorAll('#departmentForm button')].map(b=>b.className+'|'+(b.title||b.innerText.trim())).slice(0,14),ed:(mdiWindows.get('editor')||{}).hostKey})"))
        await br.close()
asyncio.run(main())
