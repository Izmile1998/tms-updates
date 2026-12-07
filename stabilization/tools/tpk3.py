import asyncio, json
from base import *
from aaaseed import SEED
R={}
def ok(n,c,info=''):
    R[n]=bool(c); print(('PASS' if c else 'FAIL'),n,info)
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED())
        # an invoice saved by the old reader (before 1.0.946): 7 lines, 273006 / 588295 missing, 265318 with the wrong fixed charge
        mk="""(async()=>{const buf=await (await fetch('/penske.pdf')).arrayBuffer();const inv=liParse(await LI.read(buf),'Auto');
          const keep=['196295','585512','265318','585615','587198','588187','476455'];
          inv.lines=inv.lines.filter(l=>keep.includes(l.unit)).map(l=>{const x=Object.assign({},l);['myUnit','sub','subOk','page','sect','per','uom','cont','cls'].forEach(k=>delete x[k]);return x;});
          const s=inv.lines.find(l=>l.unit==='265318');s.fixed=488.96;s.ra='16709109';s.driver='DRIVER A';
          inv.lines.find(l=>l.unit==='476455').total=6241.55;delete inv.parsed;delete inv.sumTotal;
          inv.id='liOLD1';inv.file='Penske Invoice 0034531196.pdf';inv.uploaded='2026-11-28T10:00:00.000Z';inv.myNote='kept';
          inv.lines.find(l=>l.unit==='585615').stOv='bad';inv.lines.find(l=>l.unit==='196295').dispId='ldX';
          LI.aaaSrc.INV().unshift(inv);save();return inv.lines.length})()"""
        n0=await ev(mk); print('old lines',n0)
        up="""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,900));const sh=document.getElementById('v11ConfirmShade');return JSON.stringify({open:!sh.hidden,title:sh.querySelector('#v11ConfirmTitle').textContent,text:sh.querySelector('#v11ConfirmText').textContent})})()"""
        d=json.loads(await ev(up)); print(d['title']); print(d['text'])
        ok('preview shown before changing anything',d['open'] and 'update' in d['title'].lower())
        same=await ev("JSON.stringify(LI.aaaSrc.INV().filter(x=>x.no==='0034531196').map(x=>x.lines.length))")
        ok('nothing changed while asking',same=='[7]',same)
        ok('preview lists the substitutes','Sub-585512' in d['text'])
        ok('preview lists 273006 and 588295','273006' in d['text'] and '588295' in d['text'])
        await pg.click('#v11ConfirmYes'); await pg.wait_for_timeout(500)
        r=json.loads(await ev("""JSON.stringify(LI.aaaSrc.INV().filter(x=>x.no==='0034531196').map(x=>({id:x.id,n:x.lines.length,file:x.file,up:x.uploaded,note:x.myNote,reread:!!x.reread,sum:Math.round(x.lines.reduce((a,l)=>a+l.total,0)*100)/100,st:(x.lines.find(l=>l.unit==='585615')||{}).stOv,disp:(x.lines.find(l=>l.unit==='196295')||{}).dispId,s265:x.lines.find(l=>l.unit==='265318')})))"""))
        print(r)
        ok('one invoice (no duplicate)',len(r)==1)
        x=r[0]
        ok('same invoice id, file and upload date kept',x['id']=='liOLD1' and x['file']=='Penske Invoice 0034531196.pdf' and x['up']=='2026-11-28T10:00:00.000Z')
        ok('extra invoice info kept',x['note']=='kept')
        ok('now 10 lines adding to 30,746.69',x['n']==10 and abs(x['sum']-30746.69)<0.005)
        ok('status set by hand kept (585615 Issue)',x['st']=='bad')
        ok('dispute link kept (196295)',x['disp']=='ldX')
        ok('265318 fixed corrected to 0 and its own RA/driver',x['s265']['fixed']==0 and x['s265']['ra']=='16677148' and x['s265']['driver']=='SUB SUB')
        # AAA after update
        v=await ev("(()=>{const D=aaaShape(aaaEngine('2026-11-01','2026-11-30','full'),{which:'all',mode:'all',kind:'r'});let c=0;D.owners.forEach(o=>o.trucks.forEach(t=>{if(t.truck==='585512')c=t.byCat.lease;}));return c/100})()")
        ok('AAA 585512 after re-reading = 4,896.92',abs(v-4896.92)<0.005,v)
        # uploading again now: identical -> skipped, no prompt
        d2=json.loads(await ev(up)); ok('second re-upload: no prompt, still one invoice',not d2['open'] and await ev("LI.aaaSrc.INV().filter(x=>x.no==='0034531196').length")==1)
        # decline path
        await ev(mk.replace("liOLD1","liOLD2").replace("LI.aaaSrc.INV().unshift(inv)","(db.leaseInv=LI.aaaSrc.INV().filter(x=>x.no!=='0034531196')).unshift(inv)"))
        await ev("(()=>{const n=document.getElementById('v13Notice');if(n){const b=n.querySelector('button');if(b)b.click();}return 1})()");await pg.wait_for_timeout(200);d3=json.loads(await ev(up)); await pg.click('#v11ConfirmNo'); await pg.wait_for_timeout(300)
        n=await ev("JSON.stringify(LI.aaaSrc.INV().filter(x=>x.no==='0034531196').map(x=>[x.id,x.lines.length]))")
        ok('declining keeps the saved invoice as it was',d3['open'] and n=='[["liOLD2",7]]',n)
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
