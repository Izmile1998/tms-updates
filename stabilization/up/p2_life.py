"""Stage 2 (1.0.956): window clean-up (AAA Lease Reports, Estimates) and Chains with records that have no chain data."""
from p1_sync import rep
def patch(s):
    # AAA Lease Reports: the page-level mouse-up listener belongs to its window and is removed when the window closes
    s = rep(s, " document.addEventListener('mouseup',()=>{if(drag&&drag.moved)b._dragged=Date.now();drag=null;});\n b.addEventListener('click',e=>{if(e.target.closest('button,a,select,input,label,textarea'))return;if(e.detail>1){clearTimeout(pend);return;}",
        " v956Own(w.el,document,'mouseup',()=>{if(drag&&drag.moved)b._dragged=Date.now();drag=null;});\n b.addEventListener('click',e=>{if(e.target.closest('button,a,select,input,label,textarea'))return;if(e.detail>1){clearTimeout(pend);return;}")
    # Chains: a truck without chain data is shown as "no chains" instead of stopping the window with an error
    a = s.index('function v92ChView(){'); b = s.index('\nfunction ', a + 10)
    head_end = s.index('\n', a)
    seg = s[head_end:b]
    n0 = seg.count('.chain.')
    seg = seg.replace('const c=t.chain,', 'const c=t.chain||{},')
    for v in 'tab':
        seg = seg.replace(v + '.chain.', '(' + v + '.chain||{}).')
    assert n0 >= 8 and '.chain.' not in seg.replace('||{}).', ''), n0
    s = s[:head_end] + seg + s[b:]
    # Estimates editor: the page-level listeners each editor sets up are remembered and removed when that editor is replaced or its window closes
    a = s.index('  function mount(root, { state, adapter = {} }) {\n'); b = s.index('  g.EstimateEditor = { mount };', a)
    body = s[a:b]
    n = body.count('document.addEventListener(')
    assert n == 9, n
    body = body.replace('document.addEventListener(', '__doc.addEventListener(')
    body = body.replace('  function mount(root, { state, adapter = {} }) {\n', '  function mount(root, { state, adapter = {} }) {\n    const __docL = []; const __doc = { addEventListener: (t, f, o) => { document.addEventListener(t, f, o); __docL.push([t, f, o]); } };\n', 1)
    old = "remoteChanged, current: () => (cur() || {}).id || '' };"
    assert body.count(old) == 1
    body = body.replace(old, "remoteChanged, current: () => (cur() || {}).id || '', destroy: () => { for (const [t, f, o] of __docL.splice(0)) document.removeEventListener(t, f, o); } };")
    s = s[:a] + body + s[b:]
    js = open('C:/Users/USER/Desktop/PCS/up/v956life.js', encoding='utf-8').read()
    from p1_inject import anchor
    k = anchor(s)
    return s[:k] + js + '\n' + s[k:]
