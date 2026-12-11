"""1.0.989 - Fuel tables sort themselves. The app's shared click-to-sort for plain tables no longer also acts on them
(it added a second sort mark and could reorder the rows against the arrow Fuel shows). Same for the Chains window."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, "if(t.classList.contains('li-t-hist')||t.closest('.aaa-w,.aaa-cw,.aaa-win,.aaa-wrap'))return;",
            "if(t.classList.contains('li-t-hist')||t.closest('.aaa-w,.aaa-cw,.aaa-win,.aaa-wrap'))return;\n if(t.closest('.fa9')&&t.querySelector('thead th[data-sort]'))return;   /* 1.0.989: Fuel sorts these itself */\n if(t.querySelector('thead th.v92-sth'))return;   /* 1.0.989: Chains has its own sort and mark */")
    # the shared sorter still serves the small Fuel tables that have no sort of their own: same single arrow there
    s = rep(s, "if(b)b.textContent=so?(s.sort.dir==='desc'?' \\u25BC':' \\u25B2'):'';",
            "if(b)b.textContent=so?(t.closest('.fa9')?(s.sort.dir==='desc'?'\\u2193':'\\u2191'):(s.sort.dir==='desc'?' \\u25BC':' \\u25B2')):'';")
    return s
