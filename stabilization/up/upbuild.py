"""Build a candidate from the live 1.0.954 file: python3 upbuild.py <build> <stage modules...>"""
import sys, json, re, hashlib, importlib
sys.path.insert(0, 'C:/Users/USER/Desktop/PCS/up')
B = sys.argv[1]; stages = sys.argv[2:]
V = lambda b: [int(x) for x in b.split('.')]   # compare builds part by part: 1.1.0 > 1.0.999
assert len(V(B)) == 3 and V(B)[2] <= 999, 'build numbers: after 1.0.999 comes 1.1.0 (never 1.0.1000)'
s = open('C:/Users/USER/Desktop/PCS/up/base954.html', encoding='utf-8').read()
assert s.count("const APP_BUILD='1.0.954';") == 1
s = s.replace("const APP_BUILD='1.0.954';", "const APP_BUILD='" + B + "';")
for st in stages:
    s = importlib.import_module(st).patch(s)
m = re.search(r'(<script type="application/json" id="tmsNotes">)(.*?)(</script>)', s, re.S)
notes = json.loads(m.group(2))
for nf in sorted(__import__('glob').glob('C:/Users/USER/Desktop/PCS/up/notes[0-9]*.json')):
    nj = json.load(open(nf, encoding='utf-8'))
    if V(nj['b']) <= V(B): notes = [n for n in notes if n.get('b') != nj['b']]; notes.insert(0, nj)
notes.sort(key=lambda n: [int(x) for x in n['b'].split('.')], reverse=True)
s = s[:m.start(2)] + json.dumps(notes, ensure_ascii=False) + s[m.end(2):]
out = 'C:/Users/USER/Desktop/PCS/up/TMS_v' + B + '.html'
import os, shutil
if os.path.exists(out) and open(out, 'rb').read() != s.encode('utf-8'):
    shutil.copy2(out, out + '.prev')  # never lose a tested build silently
open(out, 'w', encoding='utf-8', newline='').write(s)  # newline='': keep LF on Windows
print('built', B, len(s), hashlib.sha256(s.encode()).hexdigest())
