"""ZIP the whole PCS work folder without credentials or personal data.
- left out: real/env.json, any other env/secret files, tools/sanitize.py (holds the real values it replaces)
- full app builds (*.html with the seed data) go in as sanitized copies (sanitize.py: keys, emails, phones, names)
- every other text file is scanned; keys/tokens/passwords found are replaced by REDACTED_* markers
usage: python pack_all.py <out.zip>"""
import os, re, subprocess, sys, tempfile, zipfile, hashlib, json
ROOT = 'C:/Users/USER/Desktop/PCS'; OUT = sys.argv[1]
EXCL_FILES = {'real/env.json', 'tools/sanitize.py'}
EXCL_NAMES = re.compile(r'(^\.env|\.env$|^env\.json$|secret|credential|\.pem$|\.key$)', re.I)
TEXT = ('.py', '.js', '.json', '.md', '.txt', '.sh', '.log', '.out', '.html', '.css', '.mjs', '.cjs', '.ts', '.yml', '.yaml', '.map')
PW = json.load(open(ROOT + '/real/env.json')).get('pw', '')
RED = [(re.compile(r'eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}'), 'REDACTED_JWT'),
       (re.compile(r'sb_publishable_[A-Za-z0-9_-]+'), 'REDACTED_SUPABASE_PUBLISHABLE_KEY'),
       (re.compile(r'sb_secret_[A-Za-z0-9_-]+'), 'REDACTED_SUPABASE_SECRET_KEY'),
       (re.compile(r'https://tms-gateway\.[a-z0-9-]+\.workers\.dev'), 'https://REDACTED-FILE-GATEWAY.workers.dev')]
if PW: RED.append((re.compile(re.escape(PW)), 'REDACTED_TEST_PASSWORD'))
tmp = tempfile.mkdtemp(); report = {'excluded': [], 'sanitized_builds': [], 'redacted': {}, 'files': 0}
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in ('__pycache__',)]
        for fn in fns:
            src = os.path.join(dp, fn); rel = os.path.relpath(src, ROOT).replace('\\', '/')
            if rel in EXCL_FILES or EXCL_NAMES.search(fn): report['excluded'].append(rel); continue
            arc = 'PCS/' + rel
            if re.search(r'\.html?(\.prev|\.bak|\.orig)?$', fn, re.I) and os.path.getsize(src) > 1_000_000:  # builds and their backups
                t = open(src, encoding='utf-8', errors='replace').read()
                if 'const V82_SEED=' in t:  # full app build: sanitize
                    d = os.path.join(tmp, 'san_' + str(len(report['sanitized_builds'])) + '.html')
                    r = subprocess.run([sys.executable, ROOT + '/tools/sanitize.py', src, d], capture_output=True, text=True)
                    if r.returncode: report['excluded'].append(rel + ' (could not be sanitized)'); continue
                    t = open(d, encoding='utf-8').read(); report['sanitized_builds'].append(rel)
                n = 0
                for rx, rp in RED: t, k = rx.subn(rp, t); n += k
                if n: report['redacted'][rel] = n
                z.writestr(arc, t.encode('utf-8')); report['files'] += 1; continue
            if fn.lower().endswith(TEXT) and os.path.getsize(src) < 50_000_000:
                t = open(src, encoding='utf-8', errors='replace').read(); n = 0
                for rx, rp in RED: t, k = rx.subn(rp, t); n += k
                if n:
                    report['redacted'][rel] = n; z.writestr(arc, t.encode('utf-8')); report['files'] += 1; continue
            z.write(src, arc); report['files'] += 1
bad = []
with zipfile.ZipFile(OUT) as z:  # final check over everything written
    for i in z.infolist():
        if i.filename.lower().endswith(TEXT):
            t = z.read(i).decode('utf-8', 'replace')
            if any(rx.search(t) for rx, _ in RED) or re.search(r'"pw"\s*:\s*"[^"]+"', t): bad.append(i.filename)
    report['still_suspicious'] = bad
report.update(zip=OUT, bytes=os.path.getsize(OUT), sha256=hashlib.sha256(open(OUT, 'rb').read()).hexdigest())
print(json.dumps(report, indent=1))
