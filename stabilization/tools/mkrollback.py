"""Make the rollback copy: the production 1.0.962 code (live/index.html as it is today) published under a HIGHER build
number, because computers only move to a newer build (live/version.json). The app is the 962 app; only its build
number, its release notes (sanitized notes of 962 plus one line saying it is the 962 version again) and the empty
fleet starter list differ. usage: python3 mkrollback.py <live/index.html> <sanitized TMS_v1.0.962.html> <build e.g. 1.0.970> <out.html>"""
import json, re, sys
live_p, base_p, B, out_p = sys.argv[1:5]
t = open(live_p, encoding='utf-8').read(); base = open(base_p, encoding='utf-8').read()
assert t.count("const APP_BUILD='1.0.962';") == 1
t = t.replace("const APP_BUILD='1.0.962';", f"const APP_BUILD='{B}';")
NOTE = re.compile(r'(<script type="application/json" id="tmsNotes">)(\[.*?\])(</script>)', re.S)
notes = json.loads(NOTE.search(base).group(2))
notes.insert(0, {'b': B, 'd': 'Dec 8', 'h': 'Back to the 1.0.962 version', 'noimg': 1,
                 'i': [{'t': 'fix', 'x': 'This is the 1.0.962 app again (the newer version was taken back). Your data is kept.'}]})
assert len(NOTE.findall(t)) == 1
t = NOTE.sub(lambda m: m.group(1) + json.dumps(notes, ensure_ascii=False) + m.group(3), t)
SEED = re.compile(r'^(\s*const V92_SEED=)(\{.*\});\s*$', re.M)
m = SEED.search(t); s = json.loads(m.group(2))
t = t[:m.start(2)] + json.dumps({k: ([] if isinstance(v, list) else {}) for k, v in s.items()}) + t[m.end(2):]
open(out_p, 'w', encoding='utf-8', newline='').write(t)
print(json.dumps({'build': B, 'notes': len(notes), 'bytes': len(t.encode())}))
