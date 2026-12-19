"""1.1.15 - Invoices > Dispute email: opening the email always starts from this dispute. A saved email from another
dispute is no longer copied in automatically (use My emails > Use). The charge name is the dispute's own Charge
Description when the user typed one (not the pre-filled audit reason); otherwise the invoice line text as before."""
def patch(s):
    assert s.count('V1115') == 0
    a = "(l&&(l.desc||l.otherNote))||d.desc||'this charge'"
    assert s.count(a) == 2
    s = s.replace(a, "dmCharge(d,l)")
    a = "const DMM=()=>Array.isArray(db.dispMail)"
    assert s.count(a) == 1
    s = s.replace(a, "/* V1115 */function dmCharge(d,l){const t=String(d.desc||'').trim();if(t){let auto=false;"
        "if(l){const c=x=>String(dTC(String(x||'').slice(0,160))).trim().toLowerCase(),tl=t.toLowerCase();"
        "auto=!!((l.why&&c(l.why)===tl)||(l.notes||[]).some(n=>c(n.t)===tl));}if(!auto)return t;}"
        "return (l&&(l.desc||l.otherNote))||t||'this charge';}\n" + a)
    a = "if(m&&m.body)return {subject:dmFill(m.subj,v)||std.subject,body:dmFill(m.body,v),src:'mem',name:m.name||''};"
    assert s.count(a) == 1
    s = s.replace(a, "")
    a = "else if(src==='mem')show('info','Based on your saved email \"'+srcName+'\".',btn('dm-std','','Use standard'));else hide();};"
    assert s.count(a) == 1
    s = s.replace(a, "else if(DMM().length){const n=DMM().length;show('info','Standard email for this dispute. Your '+n+' saved email'+(n===1?' is':'s are')+' under My emails.',btn('dm-pick','','Use a saved email'));}else hide();};")
    a = "if(q('dm-std'))q('dm-std').onclick=std;}"
    assert s.count(a) == 1
    s = s.replace(a, "if(q('dm-std'))q('dm-std').onclick=std;if(q('dm-pick'))q('dm-pick').onclick=e=>{e.stopPropagation();popPaint();pop.classList.add('on');};}")
    # after adding / removing a memory the info strip count must refresh
    a = "save();cloudFlushNow();memLbl();popPaint();});"
    assert s.count(a) == 1
    s = s.replace(a, "save();cloudFlushNow();memLbl();popPaint();if(strip.classList.contains('info'))rest();});")
    return s
