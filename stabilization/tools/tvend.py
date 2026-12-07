import asyncio, json
from base import *
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950)
        await pg.wait_for_timeout(2500)
        st=json.loads(await ev("JSON.stringify({co:activeCompany,sb:!!(cloud&&cloud.sb),n:(v5Aux.vendorslist||[]).length,names:(v5Aux.vendorslist||[]).map(v=>v.name),flag:v5Aux.v947vend||null})"))
        print(st['co'],'cloud' if st['sb'] else 'local',st['n'],st['flag'])
        nm=st['names']
        ok('68 dealers in Vendors',all(x in nm for x in ['Peach State Truck Centers','Nacarato Truck Centers','Floyd’s Truck Center','Truck Centers, Inc.','R.R. Charlebois']) and nm.count('Tom Nehl Truck Company')==1, len(nm))
        ok('only names, nothing made up',await ev("(v5Aux.vendorslist||[]).filter(v=>V947_VEND.includes(v.name)).every(v=>!v.address&&!v.phone&&!v.city&&!v.st&&!v.contact)"))
        # delete one, run again: not brought back; no duplicates
        await ev("(()=>{v5Aux.vendorslist=v5Aux.vendorslist.filter(v=>v.name!=='Transteck');v5AuxSave();v947Vend();return 1})()")
        n2=json.loads(await ev("JSON.stringify((v5Aux.vendorslist||[]).map(v=>v.name))"))
        ok('deleted vendor is not brought back, nothing doubled','Transteck' not in n2 and len(n2)==len(set(n2)), len(n2))
        # a fresh list with one dealer already typed differently: not doubled
        await ev("(()=>{v5Aux.vendorslist=[{name:'PEACH STATE TRUCK CENTERS',phone:'555'}];delete v5Aux.v947vend;v5AuxSave();v947Vend();return 1})()")
        n3=json.loads(await ev("JSON.stringify((v5Aux.vendorslist||[]).map(v=>v.name))"))
        ok('an existing name (other case) is kept and not added twice',len(n3)==68 and n3[0]=='PEACH STATE TRUCK CENTERS' and 'Peach State Truck Centers' not in n3,len(n3))
        # opens in the Vendors window
        await ev("setRibbon('lists');mdiOpen('vendorslist')"); await pg.wait_for_timeout(800)
        t=await ev("document.querySelector('.mdi-child[data-mdi-key=vendorslist]').innerText")
        ok('shown in Lists → Vendors','Nacarato Truck Centers' in t)
        await pg.locator('.mdi-child[data-mdi-key=vendorslist]').screenshot(path='C:/Users/USER/Desktop/PCS/work/vendors947.png')
        # another company is not touched
        r=await ev("(()=>{const a=activeCompany;activeCompany='straight2it';const before=JSON.stringify(v5Aux.vendorslist);v5Aux.vendorslist=[];delete v5Aux.v947vend;const s=STORE;v947Vend();const n=v5Aux.vendorslist.length;activeCompany=a;return n})()")
        ok('other companies not changed',r==0,r)
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
