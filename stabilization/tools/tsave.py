import asyncio,json
from base import *
W='.mdi-child[data-mdi-key=estimates]'; H=W+' .est-host'
R={}
def ok(n,c,x=''):
    R[n]=bool(c); print(('PASS ' if c else 'FAIL ')+n+(' — '+str(x) if x!='' else ''))
CLOUD=r"""(()=>{cloud.on=true;cloud.sb=cloud.sb||{};cloud.company=cloud.company||activeCompany;window.__net='up';window.__flushes=0;
  cloudFlush=async()=>{window.__flushes++;if(window.__net!=='up'){for(const [id] of cloud.pending)cloud.fails[id]=(cloud.fails[id]||0)+1;return;}
   await new Promise(r=>setTimeout(r,250));for(const [id,it] of [...cloud.pending]){cloud.base[id]=JSON.stringify(it.value);delete cloud.fails[id];cloud.pending.delete(id);}};
  setInterval(()=>{if(cloud.pending.size)cloudFlush();},1000);return [cloud.on,typeof cloudFlush]})()"""
cur="(()=>{const S=EST.ed.getState();return S.estimates.find(x=>x.id===S.current)})()"
async def typeTitle(pg,txt):
    await ev_g("(()=>{const d=document.querySelector('.est-host details[data-p=com]');d.open=true;return 1})()")
    el=pg.locator(H+' [data-k=comments]'); await el.click(); await pg.keyboard.press('Control+End'); await pg.keyboard.type(txt)
ev_g=None
async def main():
    global ev_g
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1500,900); ev_g=ev
        await openEst(pg,ev); await seed(pg,ev)
        print('cloud stub',await ev(CLOUD))
        # 1 close right after typing
        await typeTitle(pg,' A1'); await ev("mdiTryClose('estimates',true)"); await pg.wait_for_timeout(150)
        ok('Close right after typing: change is saved', await ev("db.estList.some(e=>String(e.comments||'').endsWith(' A1'))"))
        await pg.wait_for_timeout(1500)
        ok('…and uploaded (cloud queue empty)', await ev("![...cloud.pending.values()].some(it=>/est/.test(it.key))"))
        await ev("mdiOpen('estimates')"); await pg.wait_for_timeout(900)
        # 2 switch estimates before autosave
        await typeTitle(pg,' B2'); idA=await ev("EST.ed.getState().current")
        await pg.locator(H+' .top [data-g=back]').click(); await pg.wait_for_timeout(150)
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(150); await pg.locator(H+' .svr[data-open]').filter(has_text='24301').click(); await pg.wait_for_timeout(1600)
        ok('Switch estimates before autosave: first estimate still saved', await ev(f"db.estList.find(e=>e.id==='{idA}').comments.endsWith(' B2')"))
        # 4 offline: status must not say Saved
        await ev("window.__net='down'")
        await typeTitle(pg,' C3'); await pg.wait_for_timeout(2600)
        st=await ev("document.querySelector('.est-host .sbs').textContent")
        ok('Offline: does not say Saved, says not uploaded', st!='Saved' and 'Not uploaded' in st or 'Upload failed' in st, st)
        print('   modal:',await ev("document.querySelector('.est-host .modal').className+' | '+document.querySelector('.est-host .mTxt').textContent"),'| dirty',await ev("EST.ed.isDirty()"),'| cur comments',await ev("(()=>{const S=EST.ed.getState();return S.estimates.find(x=>x.id===S.current).comments})()"))
        ok('Offline: change kept on this computer', await ev("db.estList.some(e=>String(e.comments||'').endsWith(' C3'))"))
        await ev("window.__net='up'"); await pg.wait_for_timeout(3500)
        st=await ev("document.querySelector('.est-host .sbs').textContent")
        ok('Back online: uploads, then says Saved', st=='Saved', st)
        # 8 save failure (no room on this computer)
        await ev("(()=>{window.__realSet=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(/estmaker-draft/.test(k))return window.__realSet.call(this,k,v);if(String(k).indexOf('tms')>=0||String(k).length>0)throw new Error('QuotaExceededError');};window.alert=()=>{};return 1})()")
        await typeTitle(pg,' D4'); await pg.wait_for_timeout(1500)
        st=await ev("document.querySelector('.est-host .sbs').textContent")
        ok('Save failure: clear error, never Saved', st.startswith('Could not save'), st)
        await ev("(()=>{Storage.prototype.setItem=window.__realSet;return 1})()"); await pg.wait_for_timeout(3500)
        st=await ev("document.querySelector('.est-host .sbs').textContent")
        ok('…retries and saves once possible', st=='Saved' and await ev("db.estList.some(e=>String(e.comments||'').endsWith(' D4'))"), st)
        # 3 refresh during autosave: type then reload immediately
        await typeTitle(pg,' E5'); await pg.wait_for_timeout(50)
        await pg.reload(wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
        await ev("""(()=>{document.getElementById('loginCompany').value='westmore';document.getElementById('loginUser').value='izzy';document.getElementById('loginPassword').value='x';cloudOldLogin({preventDefault(){}});return signedIn})()""")
        await pg.wait_for_timeout(600); await clean(pg); await ev("mdiOpen('estimates')"); await pg.wait_for_timeout(1200)
        ok('Refresh right after typing: change is there after reopening', await ev("(()=>{const S=EST.ed.getState();return S.estimates.some(e=>String(e.comments||'').endsWith(' E5'))})()"))
        print('cloud stub',await ev(CLOUD))
        # 5 two computers editing the same estimate
        await ev("(()=>{if(EST.ed.mode()!=='edit'){const S=EST.ed.getState();EST.ui.mode='edit';estMount(true);}return 1})()"); await pg.wait_for_timeout(800)
        cid=await ev("EST.ed.getState().current"); n0=await ev("EST.ed.getState().estimates.length")
        await typeTitle(pg,' MINE')
        await ev(f"(()=>{{const e=db.estList.find(x=>x.id==='{cid}');const r=JSON.parse(JSON.stringify(e));r.comments='changed on the other computer';db.estList=db.estList.map(x=>x.id==='{cid}'?r:x);db.estWs=Object.assign({{}},db.estWs,{{by:'wade'}});return 1}})()")
        await pg.wait_for_selector(H+' .modal.on',timeout=5000)
        ok('Two computers: asks which version to keep', 'also changed on another computer' in await ev("document.querySelector('.est-host .mTxt').textContent"))
        await pg.locator(H+' .modal.on [data-i="0"]').click(); await pg.wait_for_timeout(1500)
        res=await ev(f"(()=>{{const S=EST.ed.getState();const o=db.estList.find(x=>x.id==='{cid}');return {{n:S.estimates.length,orig:o&&o.comments,copy:db.estList.filter(x=>String(x.comments||'').endsWith(' MINE')).length}}}})()")
        ok('Keep both: theirs kept, mine saved as a copy, nothing overwritten', res['n']==n0+1 and res['orig']=='changed on the other computer' and res['copy']==1, res)
        # 6 reset and reopen
        await ev("(()=>{if(EST.ed.mode()!=='edit'){EST.ui.mode='edit';estMount(true);}return 1})()"); await pg.wait_for_timeout(600)
        await pg.locator(H+' .top [data-g=reset]').click(); await pg.wait_for_timeout(200); await pg.locator(H+' .modal.on .pri').click(); await pg.wait_for_timeout(300)
        rid=await ev("EST.ed.getState().current"); await ev("mdiTryClose('estimates',true)"); await pg.wait_for_timeout(200); await ev("mdiOpen('estimates')"); await pg.wait_for_timeout(1000)
        ok('Reset then reopen: the reset version is what reopens', await ev(f"(()=>{{const e=EST.ed.getState().estimates.find(x=>x.id==='{rid}');return !!e&&!String(e.comments||'').includes('MINE')&&!String(e.comments||'').includes(' A1')}})()"))
        # 7 permissions: regular user, view only
        await ev("(()=>{window.__adm=v9IsAdm;v9IsAdm=()=>false;EST.ui.mode='preview';estMount(true);return 1})()"); await pg.wait_for_timeout(600)
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(200)
        ok('Regular user: no delete buttons', await ev("document.querySelectorAll('.est-host .svr [data-del]').length")==0)
        await ev("(()=>{v9IsAdm=window.__adm;window.__vm=v110Mode;v110Mode=k=>k==='estimates'?'view':window.__vm(k);EST.ui.mode='preview';estMount(true);try{v110Sync()}catch(e){};return 1})()"); await pg.wait_for_timeout(700)
        vis=await ev("['.top .use','.top .addinv'].map(s=>{const e=document.querySelector('.est-host '+s);return !!e&&!!e.getClientRects().length})")
        ok('View only: no Use This Invoice / Add invoice type', vis==[False,False], vis)
        await pg.locator(H+' .svb').click(); await pg.wait_for_timeout(200); await pg.locator(H+' .svr[data-open]').first.click(); await pg.wait_for_timeout(700)
        ok('View only: can open a saved estimate', await ev("EST.ed.mode()")=='edit')
        before=await ev("JSON.stringify(EST.ed.getState().estimates)")
        try:
            await pg.locator(H+' .ed .itc').first.click(timeout=1500)
        except Exception as e: pass
        await pg.keyboard.type('zzz'); await pg.wait_for_timeout(1200)
        ok('View only: nothing can be changed', await ev("JSON.stringify(EST.ed.getState().estimates)")==before and not await ev("EST.ed.isDirty()"))
        async with pg.expect_download(timeout=60000) as d:
            await pg.locator(H+' .top .pdfb').click()
        ok('View only: can download the PDF', (await d.value) is not None)
        await ev("(()=>{v110Mode=window.__vm;try{v110Sync()}catch(e){};return 1})()")
        # duplicate guard
        await ev("(()=>{EST.ui.mode='preview';estMount(true);return 1})()"); await pg.wait_for_timeout(500)
        n1=await ev("EST.ed.getState().estimates.length")
        await ev("(()=>{const b=document.querySelector('.est-host .top .use');b.click();return 1})()"); await ev("(()=>{const b=document.querySelector('.est-host .top .use');if(b)b.click();return 1})()")
        await pg.wait_for_timeout(500)
        ok('Double-click on Use This Invoice makes one estimate', await ev("EST.ed.getState().estimates.length")==n1+1)
        print([e for e in errs if 'Failed to load' not in e and 'unload' not in e and 'Quota' not in e][:6])
        print('SUMMARY',sum(R.values()),'/',len(R))
        await b.close()
if __name__=="__main__": asyncio.run(main())
