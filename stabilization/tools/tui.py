"""UI component inventory from computed styles of the running app (light and dark)."""
import asyncio, json
from apop import boot, openm, closeall
JS=r"""(()=>{const pick=(sel,max=400)=>[...document.querySelectorAll(sel)].filter(e=>e.offsetParent).slice(0,max);
 const sig=e=>{const c=getComputedStyle(e),r=e.getBoundingClientRect();return [c.fontFamily.split(',')[0].replace(/"/g,''),c.fontSize,c.fontWeight,c.color,c.backgroundColor,c.borderTopWidth+' '+c.borderTopStyle+' '+c.borderTopColor,c.borderRadius,c.paddingTop+' '+c.paddingRight,Math.round(r.height)+'px'].join(' | ')};
 const grp=(name,sel)=>{const m={};for(const e of pick(sel)){const s=sig(e);m[s]=(m[s]||0)+1}return [name,Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,12)]};
 return JSON.stringify(Object.fromEntries([
  grp('Buttons','.mdi-child button:not(.mdi-title-actions button)'),
  grp('Window title-bar buttons','.mdi-title-actions button'),
  grp('Text inputs','.mdi-child input[type=text],.mdi-child input[type=search],.mdi-child input:not([type])'),
  grp('Selects','.mdi-child select'),
  grp('Table header cells','.mdi-child th'),
  grp('Table body cells','.mdi-child td'),
  grp('Window title bars','.mdi-titlebar,.mdi-title'),
  grp('Ribbon items','.ribbon-item'),
  grp('Main tabs','.express-tab'),
  grp('Status bar','.v18-status,#statusBar,.status-bar,footer')
 ]))})()"""
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p); out={}
        for theme in ['light','dark']:
            await ev(f"(()=>{{v14ApplyTheme('{theme}');return 1}})()")
            await openm(pg,ev,'fleet','workorders',900,500,20,170); await openm(pg,ev,'fleet','leaseinv',900,500,940,170)
            await ev("(()=>{LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(600)
            await openm(pg,ev,'fleet','aaarep',900,380,20,680); await openm(pg,ev,'hr','drivers',900,380,940,680)
            out[theme]=json.loads(await ev(JS)); await closeall(pg,ev)
        json.dump(out,open('C:/Users/USER/Desktop/PCS/audit/ui_components.json','w'),indent=1); print('ok')
        await b.close()
asyncio.run(main())
