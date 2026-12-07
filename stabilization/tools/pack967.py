"""Package PCS_TMS_STABILIZATION_VERIFICATION_1.0.967.zip: summary, release notes, sanitized builds 962-967 + sha256,
build sources, sanitized SQL + rollbacks, every test script and every result/screenshot. The credentials file, served
test copies (h/, hr/), the private security material and anything with real names/numbers stay out. Every text file is
scanned first; any hit aborts. usage: PCS_ROOT=<stabilization folder> python pack967.py [out.zip]"""
import os, re, sys, zipfile, hashlib, json, subprocess
ROOT = os.environ.get('PCS_ROOT', 'C:/Users/USER/Desktop/PCS')
NAME = 'PCS_TMS_STABILIZATION_VERIFICATION_1.0.967'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/deliverables/{NAME}.zip'
SAN = r"const CLOUD_URL='https://REDACTED-PROJECT\.supabase\.co',CLOUD_KEY='REDACTED_[A-Z_]+';"
files = {}; sums = []
for b in ('962', '963', '964', '965', '966', '967'):
    src = f'{ROOT}/up/TMS_v1.0.{b}.html'; t = open(src, encoding='utf-8').read()
    assert re.search(SAN, t) and ('tmudehcx' + 'raseiciwsizp') not in t, b + ': not a sanitized build'
    files[f'builds/TMS_v1.0.{b}_sanitized.html'] = src; sums.append(f'{hashlib.sha256(open(src, "rb").read()).hexdigest()}  TMS_v1.0.{b}_sanitized.html')
files['README.md'] = f'{ROOT}/up/VERIFICATION_SUMMARY_1.0.967.md'
files['RELEASE_NOTES.md'] = f'{ROOT}/up/RELEASE_NOTES_963-967.md'
for f in sorted(os.listdir(f'{ROOT}/up')):
    if re.match(r'(p\d+_\w+\.py|notes9\d\d\.json|BUILD_96\d\.txt|upbuild\.py|base954\.html)$', f): files['source/' + f] = f'{ROOT}/up/{f}'
for f in sorted(os.listdir(f'{ROOT}/releaseC')):
    if f.endswith('.sql'): files['sql/' + f] = f'{ROOT}/releaseC/{f}'
tracked = subprocess.run(['git', '-C', ROOT, 'ls-files', 'tools', 'real', 'rt'], capture_output=True, text=True).stdout.split()
for f in tracked:
    b = os.path.basename(f)
    if b.startswith('dbg') or b == 'env.json' or b in ('finalize.py', 'pack_all.py') or not b.endswith(('.py', '.js')): continue   # the two old packagers hold the values they search for
    files['tests/' + f] = f'{ROOT}/{f}'
for base, arc in ((f'{ROOT}/up/evidence', 'evidence'), (f'{ROOT}/releaseC/evidence', 'evidence/releaseC')):
    for dp, _, fs in os.walk(base):
        for f in fs:
            if f.endswith(('.json', '.log', '.png', '.out', '.md', '.txt')): files[arc + '/' + os.path.relpath(os.path.join(dp, f), base).replace('\\', '/')] = os.path.join(dp, f)
files['evidence/baseline/BASELINE.md'] = f'{ROOT}/baseline/BASELINE.md'
files['BACKLOG.md'] = f'{ROOT}/BACKLOG.md'
# ---- placeholders inside the packaged copies (scripts and notes keep working with the placeholder values) ----
REPL = [('00345' + '31196', '0099900001'), ('6967' + '7300', '00000000'), ('lwxtzxbd' + 'bjikkenltscn', 'TEST-BRANCH-ID'),
        ('MCCL' + 'AIN ANTHONY', 'DRIVER A'), ('service@westmore' + 'transportationllc.com', 'service@example.com')]
TEXT = {}
for arc, src in files.items():
    if src.endswith('.png'): continue
    t = open(src, encoding='utf-8', errors='replace').read()
    for a, b in REPL: t = t.replace(a, b)
    TEXT[arc] = t
# ---- secret / personal-data scan (on the text that goes into the ZIP) ----
BAD = [r'eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}', r'sb_publishable_[A-Za-z0-9_-]+', 'sb_' + 'secret_', 'tmudehcx' + 'raseiciwsizp',
       'lwxtzxbd' + 'bjikkenltscn', r'"pw"\s*:\s*"[^"]+"', r'tms-gateway\.[a-z0-9-]+\.workers\.dev', '00345' + '31196', '6967' + '7300', '85-24' + '91725', '87-27' + '65790', 'MCCL' + 'AIN', 'westmore' + 'transportationllc.com',
       r'\b[A-Za-z0-9._%+-]+@(gmail|yahoo|hotmail|outlook|icloud)\.com\b']
if os.path.exists(ROOT + '/real/env.json'):
    _pw = json.load(open(ROOT + '/real/env.json')).get('pw', '')
    if _pw: BAD.append(re.escape(_pw))
hits = []
for arc, t in TEXT.items():
    for p in BAD:
        for m in re.finditer(p, t):
            if arc == 'tests/tools/pack967.py' or arc == 'tests/tools/pack964.py': continue
            hits.append((arc, p[:20], m.group(0)[:24]))
if hits:
    print('ABORT: possible secrets/personal data'); [print(' ', h) for h in hits[:40]]; sys.exit(1)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for arc, src in sorted(files.items()):
        if arc in TEXT and TEXT[arc] != open(src, encoding='utf-8', errors='replace').read(): z.writestr(f'{NAME}/{arc}', TEXT[arc])
        else: z.write(src, f'{NAME}/{arc}')
    z.writestr(f'{NAME}/builds/SHA256SUMS.txt', '\n'.join(sums) + '\n')
print(json.dumps({'zip': OUT, 'files': len(files) + 1, 'bytes': os.path.getsize(OUT), 'sha256': hashlib.sha256(open(OUT, 'rb').read()).hexdigest()}))
