import asyncio
from base import *
from aaaseed import SEED
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED()); await ev("setRibbon('fleet');mdiOpen('aaarep')"); await pg.wait_for_timeout(1500)
        k=await ev("aaaRepD.R.L.find(e=>e.src==='inv').key")
        await ev(f"TMSV42.cls('{k}')"); await pg.wait_for_timeout(300)
        await pg.select_option('#ax-cp','other'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400)
        print('confirm?',await ev("[...document.querySelectorAll('.mdi-confirm-shade,#v11ConfirmShade')].map(x=>x.id+':'+x.className+':'+x.innerText.slice(0,80))"))
        await ev("(()=>{const b=[...document.querySelectorAll('.mdi-confirm-shade button,#v11ConfirmShade button')].find(x=>/discard|yes|close|ok/i.test(x.textContent));b&&b.click();return 1})()"); await pg.wait_for_timeout(400)
        print('after', await ev("[mdiActive,!!document.querySelector('#aaaDlg'),[...document.querySelectorAll('.mdi-confirm-shade,#v11ConfirmShade')].map(x=>x.className+':'+getComputedStyle(x).display)]"))
        await ev(f"TMSV42.cls('{k}')"); await pg.wait_for_timeout(300)
        print(await ev("[mdiActive,!!document.querySelector('.v45-pop'),document.activeElement&&document.activeElement.id,typeof v125OverlayOpen==='function'&&v125OverlayOpen()]"))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        print(await ev("[mdiActive,!!document.querySelector('#aaaDlg'),!!document.querySelector('.v45-pop')]"))
        await b.close()
asyncio.run(main())
