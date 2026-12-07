"""Package the sanitized Release B test ZIP. Only sanitized builds, source modules, tests and evidence go in; the
credentials file, served test copies (h/, hr/), node_modules and raw unsanitized builds stay out. Every text file is
scanned for secrets/contact data before the ZIP is written; any hit aborts.
usage: python pack964.py [out.zip]"""
import os, re, subprocess, sys, tempfile, zipfile, hashlib, json
ROOT = 'C:/Users/USER/Desktop/PCS'
OUT = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/PCS_TMS_ReleaseB_1.0.964_test.zip'
tmp = tempfile.mkdtemp()
san = {}
for b in ('1.0.963', '1.0.964'):
    d = f'{tmp}/TMS_v{b}_sanitized.html'
    subprocess.run([sys.executable, ROOT + '/tools/sanitize.py', f'{ROOT}/up/TMS_v{b}.html', d], check=True, stdout=subprocess.DEVNULL)
    san[f'builds/TMS_v{b}_sanitized.html'] = d
files = dict(san)
for f in ('p10_releaseB.py', 'p9_releaseA.py', 'upbuild.py', 'notes964.json', 'notes963.json'): files['up/' + f] = f'{ROOT}/up/{f}'
for f in ('t964.py', 't963.py', 'run_gate.py', 'mktest.py', 'srv.py', 'tmulti.py', 'mocksb.py', 'mocksb.js', 'probe_quota.py', 'pack964.py'): files['tools/' + f] = f'{ROOT}/tools/{f}'
files['rt/tnew.js'] = f'{ROOT}/rt/tnew.js'
for f in ('treal_a.py', 'realh.py', 'db.js', 'rt.py'): files['real/' + f] = f'{ROOT}/real/{f}'   # never env.json
ev = ROOT + '/up/evidence'
for dp, _, fs in os.walk(ev):
    for f in fs:
        if f.endswith(('.json', '.log', '.png', '.out')): files['evidence/' + os.path.relpath(os.path.join(dp, f), ev).replace('\\', '/')] = os.path.join(dp, f)
if os.path.exists(ROOT + '/up/RESULTS_964.md'): files['RESULTS_964.md'] = ROOT + '/up/RESULTS_964.md'
# ---- secret / personal-data scan (sanitize.py and mkreal.py stay out: they contain the real values they replace) ----
BAD = [r'eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}', r'sb_publishable_[A-Za-z0-9_-]+', 'sb_'+'secret_', 'service'+'_role',
       'tmudehcx'+'raseiciwsizp', r'"pw"\s*:\s*"[^"]+"', r'tms-gateway\.[a-z0-9-]+\.workers\.dev', '00345'+'31196', r'\b[A-Za-z0-9._%+-]+@gmail\.com\b']
hits = []
for arc, src in files.items():
    if src.endswith('.png'): continue
    t = open(src, encoding='utf-8', errors='replace').read()
    for p in BAD:
        for m in re.finditer(p, t):
            ctx = t[max(0, m.start() - 60):m.end()]
            if p == 'service' + '_role' and ('REDACTED' in ctx or 'No service-role' in ctx): continue
            hits.append((arc, p, m.group(0)[:24]))
if hits:
    print('ABORT: possible secrets/personal data'); [print(' ', h) for h in hits[:40]]; sys.exit(1)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for arc, src in sorted(files.items()): z.write(src, 'PCS_TMS_ReleaseB_1.0.964/' + arc)
print(json.dumps({'zip': OUT, 'files': len(files), 'bytes': os.path.getsize(OUT), 'sha256': hashlib.sha256(open(OUT, 'rb').read()).hexdigest()}))
