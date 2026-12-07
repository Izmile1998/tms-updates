"""Floating dialogs opened from Management (Delete Documents, Permit Portals): screenshot them, light and dark."""
import asyncio, json
from apop import boot, shot, note
import apop
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        for theme in ['light','dark']:
            await ev(f"(()=>{{v14ApplyTheme('{theme}');setRibbon('management');return 1}})()"); await pg.wait_for_timeout(500)
            for label in ['Delete Documents','Permit Portals']:
                t0=await ev("performance.now()")
                await ev(f"""(()=>{{const it=[...document.querySelectorAll('.ribbon-item')].find(x=>x.offsetParent&&x.innerText.replace(/\\s+/g,' ').trim()==='{label}');it&&it.click();return !!it}})()""")
                await pg.wait_for_timeout(3500)
                info=json.loads(await ev("JSON.stringify([...document.querySelectorAll('.dd-ov')].filter(o=>!o.hidden&&o.offsetWidth).map(o=>({id:o.id,cls:o.className,text:o.innerText.slice(0,200)})))"))
                folder='02_All_Modules/Management/'+label.replace(' ','_') if theme=='light' else '05_Dark_Mode/Management'
                await shot(pg,folder,f"MANAGEMENT_{label.replace(' ','_')}_{theme.title()}_Populated_Normal.png",'MANAGEMENT',label,label+' (floating dialog)','Open',theme=theme.title(),desc=json.dumps(info)[:200])
                note('Module',label+' '+theme,'Captured' if info else 'No dialog',json.dumps(info)[:400])
                await pg.keyboard.press('Escape'); await pg.wait_for_timeout(600)
                note('Interaction',label+' Esc','Tested','dialog still open after Esc: '+str(bool(json.loads(await ev("JSON.stringify([...document.querySelectorAll('.dd-ov')].filter(o=>!o.hidden&&o.offsetWidth).length)")))))
                await ev("(()=>{document.querySelectorAll('.dd-ov').forEach(o=>o.remove());return 1})()")
        json.dump({'notes':apop.NOTES,'errors':errs[-20:]},open('C:/Users/USER/Desktop/PCS/audit/extra2_log.json','w'),indent=1)
        await b.close()
asyncio.run(main())
