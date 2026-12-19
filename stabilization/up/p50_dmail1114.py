"""1.1.14 - Invoices > Dispute email: "Save for this dispute", "Add to memory" and a "My emails" list.
Edited or pasted text can be kept on the dispute, or saved as a reusable example (stored in db.dispMail with the
dispute's own details swapped for placeholders). New drafts and the AI button follow the saved examples."""
import os
def patch(s):
    assert s.count('V1114') == 0
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v1114_dmail.js'), encoding='utf8').read()
    a = 'function dwMailDraft(key){'
    assert s.count(a) == 1
    s = s.replace(a, 'function dwMailDraft0(key){')
    i = s.index('function dwMail(key){'); j = s.index('/* V147/V149', i)
    assert s.count('function dwMail(key){') == 1 and j - i < 2500
    s = s[:i] + js + s[j:]
    a = "function dwMailLine(d,iv){if(!iv)return null;const A=audit(iv);return A.lines.find(x=>x.rk===d.unit)||A.lines.find(x=>String(x.unit)===String(d.unit))||null;}"
    assert s.count(a) == 1
    s = s.replace(a, "function dwMailLine(d,iv){if(!iv)return null;const A=audit(iv);return A.lines.find(x=>x.rk===d.unit)||/* V1114b */(d.amount!=null&&A.lines.find(x=>String(x.unit)===String(d.unit)&&x.total!=null&&Math.abs(Number(x.total)-Number(d.amount))<0.005))||A.lines.find(x=>String(x.unit)===String(d.unit))||null;}")
    a = "q:'Write or improve this dispute email.',"
    assert s.count(a) == 1
    s = s.replace(a, "q:dmAIQ(),examples:dmAIEx(),")
    a = ("const r=await v63Fetch('/ai/ask/'+encodeURIComponent(co),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});\n"
         "  let j={};try{j=await r.json();}catch(e){}\n  if(!r.ok||!j.data){const why=String(j.why||j.error||('Error '+r.status));throw new Error(/ANTHROPIC_KEY/")
    assert s.count(a) == 1, s.count(a)
    b = a.replace("const r=await", "let r=await").replace("  if(!r.ok||!j.data){const why",
        "  if((!r.ok||!j.data)&&payload.examples&&payload.examples.length){payload.q='Write or improve this dispute email.';delete payload.examples;"
        "r=await v63Fetch('/ai/ask/'+encodeURIComponent(co),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});j={};try{j=await r.json();}catch(e){}}\n"
        "  if(!r.ok||!j.data){const why")
    return s.replace(a, b)
