"""Client-side database cost measurements: row sizes in the test data, merge time vs collection size, queries per save."""
import asyncio, json
from apop import boot
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b,pg,ev,errs=await boot(p)
        sizes=json.loads(await ev("""(()=>{const o={};const S=LSP+activeCompany;for(const sfx of ['','_trucks','_listdata','_fuel','_equipment_media_v16']){const raw=localStorage.getItem(S+sfx);if(!raw)continue;for(const it of cloudSplit(S+sfx,raw))o[it.key]=JSON.stringify(it.value).length;}return JSON.stringify(o)})()"""))
        res={'test_data_row_sizes_bytes':dict(sorted(sizes.items(),key=lambda x:-x[1])[:25]),'test_data_rows':len(sizes),'test_data_total_bytes':sum(sizes.values())}
        m=[]
        for n in [100,1000,5000]:
            r=json.loads(await ev(f"""(()=>{{const mk=i=>({{id:'W'+i,unit:String(400000+i%300),status:'Open',po:'',notes:'note '+i,vendor:'V',lines:[{{code:'L',description:'x',qty:1,rate:50}}],services:[],files:[]}});
              const base=[];for(let i=0;i<{n};i++)base.push(mk(i));const local=JSON.parse(JSON.stringify(base));local[5].po='LOCAL';const remote=JSON.parse(JSON.stringify(base));remote[7].notes='REMOTE';remote.push(mk({n}+1));
              const t=[];let out;for(let k=0;k<5;k++){{const t0=performance.now();out=cloudMerge(base,local,remote,'db:workorders');t.push(performance.now()-t0);}}
              const t1=performance.now();const s=JSON.stringify(out);const ts=performance.now()-t1;
              return JSON.stringify({{n:{n},merge_ms:t.map(x=>Math.round(x*10)/10),stringify_ms:Math.round(ts*10)/10,row_bytes:s.length,ok:out.length==={n}+1&&out[5].po==='LOCAL'&&out[7].notes==='REMOTE'}})}})()"""))
            m.append(r); print(r,flush=True)
        res['merge_vs_collection_size']=m
        json.dump(res,open('C:/Users/USER/Desktop/PCS/audit/dbperf.json','w'),indent=1); print(json.dumps(res)[:1500])
        await b.close()
asyncio.run(main())
