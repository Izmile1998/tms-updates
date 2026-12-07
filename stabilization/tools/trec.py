"""Short screen recordings of real interactions (Playwright video), converted to MP4 + GIF."""
import asyncio, json, os, subprocess, shutil
from apop import SEED, MK, clean
from base import ANON, SCRUB
import apop
OUT='C:/Users/USER/Desktop/PCS/audit/PKG/Recordings'; TMP='C:/Users/USER/Desktop/PCS/audit/rec_tmp'
async def session(p,name,actions):
    shutil.rmtree(TMP,ignore_errors=True); os.makedirs(TMP)
    b=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-sandbox'])
    ctx=await b.new_context(viewport={'width':1440,'height':860},record_video_dir=TMP,record_video_size={'width':1440,'height':860})
    pg=await ctx.new_page()
    async def rt(route):
        u=route.request.url
        if u.startswith('http://localhost'): return await route.continue_()
        if 'pdf.js/3.11.174/pdf.min.js' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/pdfjs-dist/build/pdf.min.js',content_type='application/javascript')
        if 'pdf.js/3.11.174/pdf.worker.min.js' in u: return await route.fulfill(path='C:/Users/USER/Desktop/PCS/libs/node_modules/pdfjs-dist/build/pdf.worker.min.js',content_type='application/javascript')
        await route.abort()
    await pg.route('**/*',rt)
    await pg.goto(__import__('os').environ.get('TMS_URL','http://localhost:8765/index.html'),wait_until='domcontentloaded'); await pg.wait_for_timeout(1500)
    ev=lambda c:pg.evaluate("c=>window.__ev(c)",c)
    await ev("""(()=>{document.getElementById('loginCompany').value='westmore';document.getElementById('loginUser').value='izzy';document.getElementById('loginPassword').value='x';cloudOldLogin({preventDefault(){}});return 1})()""")
    await pg.wait_for_timeout(600); await clean(pg); await ev(SEED()); await ev(MK); await ev(ANON)
    await ev("(()=>{[...mdiWindows.values()].forEach(w=>{try{w.el.querySelector('.mdi-title-actions button[data-action=close]').click()}catch(e){}});return 1})()")
    await pg.wait_for_timeout(500)
    await actions(pg,ev)
    v=pg.video; await ctx.close(); src=await v.path(); await b.close()
    mp4=f'{OUT}/{name}.mp4'; gif=f'{OUT}/{name}.gif'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',mp4])
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-vf','fps=8,scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse','-loop','0',gif])
    print(name,os.path.getsize(mp4),os.path.getsize(gif),flush=True)
async def tabs(pg,ev):
    for t in ['lists','accounting','fleet','safety','hr','training','live','management','fleet']:
        await pg.click(f".express-tab[data-tab={t}]",timeout=3000) if await pg.locator(f".express-tab[data-tab={t}]").count() else await ev(f"setRibbon('{t}')")
        await pg.wait_for_timeout(700)
async def invoices(pg,ev):
    await ev("(()=>{setRibbon('fleet');mdiOpen('leaseinv');return 1})()"); await pg.wait_for_timeout(800)
    await ev("(()=>{const x=mdiWindows.get('leaseinv');mdiSetRect(x,{left:80,top:170,width:1100,height:560});LI.lessor='Ryder';LI.openI('liRYD1');return 1})()"); await pg.wait_for_timeout(1000)
    r=json.loads(await ev("(()=>{const r=mdiWindows.get('leaseinv').el.querySelector('table.li-tb tbody tr:nth-child(3)').getBoundingClientRect();return JSON.stringify([r.x+120,r.y+r.height/2])})()"))
    await pg.mouse.click(*r); await pg.wait_for_timeout(500)
    await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(400); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(600)
    if await pg.locator('.mdi-child[data-mdi-key=leaseinv] .li-ibtn').count():
        await pg.click('.mdi-child[data-mdi-key=leaseinv] .li-ibtn'); await pg.wait_for_timeout(900)
    tb=json.loads(await ev("(()=>{const b=mdiWindows.get('leaseinv').el.querySelector('.mdi-titlebar,.mdi-title').getBoundingClientRect();return JSON.stringify([b.x+300,b.y+b.height/2])})()"))
    await pg.mouse.move(*tb); await pg.mouse.down()
    for i in range(30): await pg.mouse.move(tb[0]+i*6,tb[1]+i*3); await pg.wait_for_timeout(25)
    await pg.mouse.up(); await pg.wait_for_timeout(600)
    g=json.loads(await ev("(()=>{const r=mdiWindows.get('leaseinv').el.getBoundingClientRect();return JSON.stringify([r.right-4,r.bottom-4])})()"))
    await pg.mouse.move(*g); await pg.mouse.down()
    for i in range(40): await pg.mouse.move(g[0]-i*9,g[1]-i*4); await pg.wait_for_timeout(25)
    await pg.mouse.up(); await pg.wait_for_timeout(900)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(1200)
async def aaa(pg,ev):
    await ev("(()=>{setRibbon('fleet');mdiOpen('aaarep');return 1})()"); await pg.wait_for_timeout(900)
    await ev("(()=>{const x=mdiWindows.get('aaarep');mdiSetRect(x,{left:40,top:160,width:1360,height:640});return 1})()"); await pg.wait_for_timeout(800)
    await ev("(()=>{TMSV42.set('view','detailed');return 1})()"); await pg.wait_for_timeout(1300)
    await ev("(()=>{TMSV42.set('view','summary');return 1})()"); await pg.wait_for_timeout(900)
    await ev("(()=>{v14ApplyTheme('dark');return 1})()"); await pg.wait_for_timeout(1300)
    await ev("(()=>{v14ApplyTheme('light');return 1})()"); await pg.wait_for_timeout(900)
async def main():
    from playwright.async_api import async_playwright
    os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as p:
        await session(p,'REC_01_Main_Tabs_Switching',tabs)
        await session(p,'REC_02_Invoices_Select_Dropdown_Drag_Resize_Esc',invoices)
        await session(p,'REC_03_AAA_Lease_Reports_Views_and_Dark_Mode',aaa)
asyncio.run(main())
