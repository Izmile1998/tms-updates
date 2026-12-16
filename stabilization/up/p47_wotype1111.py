"""1.1.11 - Work Order: Unit Type can be changed on a saved, not completed work order (Truck <-> Trailer, with a
confirmation; Unit No is emptied and its list shows the new type); the reason Save is off is shown in the window;
Complete refuses while the window has unsaved changes (it used to complete the saved copy and drop them).
No storage or database change."""
import os
D = os.path.dirname(os.path.abspath(__file__))
CSS = """.v1111-hint{margin:6px 4px 2px;padding:6px 8px;border:1px solid #d9a441;border-radius:3px;background:#fff7e0;color:#6b4a00;font:11px/1.35 Tahoma,Arial,sans-serif}
body.v14-dark .v1111-hint{background:#33290f;border-color:#8a6a1f;color:#ffdc8a}
"""
def patch(s):
    assert s.count('V1111') == 0 and s.count('v1111-') == 0
    js = open(os.path.join(D, 'v1111_wotype.js'), encoding='utf8').read()
    assert '</script' not in js
    a = '<style id="v117css">'
    assert s.count(a) == 1
    s = s.replace(a, '<style id="v1111css">\n' + CSS + '</style>\n' + a)
    i = s.index('/* ---------- V927 / V937: Estimates window'); j = s.index('</script>', i); k = s.rindex('})();', i, j)
    return s[:k] + js + '\n' + s[k:]
