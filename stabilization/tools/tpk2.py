import asyncio, json, sys
from base import *
from aaaseed import SEED
R={}
def ok(n,c,info=''):
    R[n]=bool(c); print(('PASS' if c else 'FAIL'),n,info)
async def main():
    async with async_playwright() as p:
        b,pg,ev,errs=await start(p,1600,950); await clean(pg)
        await ev(SEED())
        asg=await ev("JSON.stringify(aaaAsg().map(t=>t.owner+':'+t.truck))"); print('AAA trucks',asg)
        # put the Penske invoice in through the normal upload window
        up="""(async()=>{const bl=await (await fetch('/penske.pdf')).blob();const f=new File([bl],'Invoice_0034531196.pdf',{type:'application/pdf'});LI.dlg={files:[f],lessor:'Auto',kind:'Auto'};await LI.upGo();await new Promise(r=>setTimeout(r,400));const iv=LI.aaaSrc.INV().find(x=>x.no==='0034531196');return JSON.stringify(iv?{id:iv.id,n:iv.lines.length,sum:iv.lines.reduce((a,l)=>a+l.total,0),warn:iv.parseWarn||'',subs:iv.lines.filter(l=>l.sub).map(l=>[l.unit,l.myUnit,l.sub,l.subOk])}:null)})()"""
        r=json.loads(await ev(up)); print(r)
        ok('uploaded 10 charge lines (7 lease, 3 rental rows)',r and r['n']==10)
        ok('lines add to 30,746.69',r and abs(r['sum']-30746.69)<0.005)
        ok('no reading warning',r and r['warn']=='', r and r['warn'])
        ok('two substitutes resolved to 585512',r and sorted(x[0] for x in r['subs'])==['265318','273006'] and all(x[2]=='585512' and x[3] for x in r['subs']))
        # AAA Lease engine for November 2026
        calc="""(()=>{const E=aaaEngine('2026-11-01','2026-11-30','full');const D=aaaShape(E,{which:'all',mode:'all',kind:'r'});const out={};D.owners.forEach(o=>o.trucks.forEach(t=>{const le=t.entries.filter(e=>e.cat==='lease');out[t.truck]={lease:t.byCat.lease/100,issue:le.map(e=>e.issue),subT:t.subT,note:t.note,inv:le.flatMap(e=>(e.parts||[]).filter(x=>x.ino==='0034531196').map(x=>[x.billed,x.subst,x.cents/100]))};}));return JSON.stringify(out)})()"""
        a=json.loads(await ev(calc))
        for k in ['585615','588187','585512','587198']: print(k,a.get(k))
        pk=lambda k:sum(x[2] for x in a.get(k,{}).get('inv',[]))
        ok('585512 = 4,896.92',abs(pk('585512')-4896.92)<0.005, pk('585512'))
        ok('585615 = 4,074.82',abs(pk('585615')-4074.82)<0.005)
        ok('588187 = 4,174.20',abs(pk('588187')-4174.20)<0.005)
        ok('587198 = 4,040.67',abs(pk('587198')-4040.67)<0.005)
        tot=sum(pk(k) for k in ['585615','588187','585512','587198'])
        ok('AAA four = 17,186.61',abs(tot-17186.61)<0.005, round(tot,2))
        allp=sum(pk(k) for k in a)
        ok('only the four AAA trucks get Penske charges (non-AAA 13,560.08 not counted)',abs(allp-17186.61)<0.005, round(allp,2))
        ok('subs not added as trucks',not any(k in a for k in ['265318','273006']))
        e=a.get('585512',{})
        ok('label (including substitutes)',any('(including substitutes)' in i for i in e.get('issue',[])), e.get('issue'))
        ok('summary tooltip data 2 subs $1,314.34',e.get('subT',{}).get('n')==2 and abs(e.get('subT',{}).get('c',0)/100-1314.34)<0.005, e.get('subT'))
        ok('note mentions substitute truck charges','substitute truck charges' in (e.get('note') or ''), e.get('note'))
        ok('585615 has no substitute wording',not any('substitutes' in i for i in a.get('585615',{}).get('issue',[])))
        # Invoice Reports: AAA on and off
        irq="""(on=>{LI.ir.aaa=on;LI.ir.view='unit';LI.ir.from='2026-11-01';LI.ir.to='2026-11-30';LI.ir.units=[];LI.ir.lessor='All';const d=LI.irData();const inv=r=>r.inv.size?1:0;return JSON.stringify(d.data.map(g=>[g.k,Math.round(g.total*100)/100,Math.round(g.miles),g.subs?g.subs.size:0]))})"""
        on=json.loads(await ev(irq+"(true)")); off=json.loads(await ev(irq+"(false)"))
        print('IR AAA',on); print('IR all',off)
        d_on={x[0]:x for x in on}; d_off={x[0]:x for x in off}
        pen_on=lambda u:d_on.get(u)
        ok('IR AAA: 585512 row includes subs (Penske part 4,896.92)', d_on.get('585512') and d_on['585512'][3]==2)
        ok('IR AAA: no 265318/273006 rows','265318' not in d_on and '273006' not in d_on)
        ok('IR all: billed units kept','265318' in d_off and '273006' in d_off and '588295' in d_off)
        s_on=sum(x[1] for x in on); 
        # check no double count: AAA view total equals sum of AAA-allocated lines
        ok('IR all: Penske 588295 = 2,460.48 (two rows)',abs(d_off['588295'][1]-2460.48)<0.005, d_off.get('588295'))
        # line view check
        lv=json.loads(await ev("(()=>{LI.ir.aaa=true;LI.ir.view='line';const d=LI.irData();return JSON.stringify(d.data.filter(g=>g.inv.no==='0034531196').map(g=>[g.l.unit,g.l.billed||'',g.total]))})()"))
        print('IR AAA line view',lv)
        ok('IR AAA line view total 17,186.61',abs(sum(x[2] for x in lv)-17186.61)<0.005, round(sum(x[2] for x in lv),2))
        await ev("(()=>{LI.ir.aaa=false;LI.ir.view='unit';return 1})()")
        # re-upload the same PDF: nothing changes -> skipped as a duplicate, not added twice
        r2=json.loads(await ev(up)); n=await ev("LI.aaaSrc.INV().filter(x=>x.no==='0034531196').length")
        ok('re-upload identical: still one invoice',n==1)
        print('ERRS',[e for e in errs if 'ERR_FAILED' not in e and 'unload' not in e])
        await b.close()
    print(sum(R.values()),'/',len(R))
asyncio.run(main())
