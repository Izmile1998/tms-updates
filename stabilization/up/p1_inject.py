"""Stage 1 (1.0.955): adds the V955 data-safety code at the end of the app's main script (inside its scope,
where the sync functions live) and its styles."""
def anchor(s):
    i = s.index('/* ---------- V927 / V937: Estimates window')
    j = s.index('</script>', i)
    return s.rindex('})();', i, j)
def patch(s):
    js = open('C:/Users/USER/Desktop/PCS/up/v955sync.js', encoding='utf-8').read()
    css = open('C:/Users/USER/Desktop/PCS/up/v955.css', encoding='utf-8').read()
    assert '</script' not in js.lower()
    k = anchor(s)
    s = s[:k] + js + '\n' + s[k:]
    i = s.index('<script type="application/json" id="tmsNotes">')
    return s[:i] + '<style id="v955css">' + css + '</style>\n' + s[i:]
