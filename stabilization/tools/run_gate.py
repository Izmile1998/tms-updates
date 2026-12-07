"""Windows port of run_gate.sh (+ t963 + t964): run the regression suites one after another against the test copy.
usage: python run_gate.py <label> [url]"""
import os, subprocess, sys, time, json
ROOT = 'C:/Users/USER/Desktop/PCS'; T = ROOT + '/tools'
label = sys.argv[1]; url = sys.argv[2] if len(sys.argv) > 2 else 'http://localhost:8765/index.html'
L = f'{ROOT}/up/evidence/logs_{label}'; os.makedirs(L, exist_ok=True)
subprocess.run([sys.executable, T + '/srv.py'], check=False)
env = dict(os.environ, TMS_URL=url, PYTHONIOENCODING='utf-8',
           SYNC_OUT=f'{ROOT}/up/evidence/sync_S0-S15_{label}.json', SYNC_OUT2=f'{ROOT}/up/evidence/sync_S16-S17_{label}.json')
RUNS = [('tsafety', ['tsafety.py', label], 1800), ('tsyncaudit', ['tsyncaudit.py'], 900), ('tsyncaudit2', ['tsyncaudit2.py'], 600),
        ('tinv', ['tinv.py', url, '400', '800'], 600), ('trepro2', ['trepro2.py'], 600), ('tsave2', ['tsave2.py'], 600),
        ('tmulti_estimates', ['tmulti.py'], 900), ('t963', ['t963.py', label], 1200), ('t964', ['t964.py', label], 1500)]
summary = {}
for name, args, to in RUNS:
    t0 = time.time()
    with open(f'{L}/{name}.log', 'w', encoding='utf-8', newline='') as f:
        try: rc = subprocess.run([sys.executable, '-u'] + args, cwd=T, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=to).returncode
        except subprocess.TimeoutExpired: rc = 'TIMEOUT'
    txt = open(f'{L}/{name}.log', encoding='utf-8', errors='replace').read()
    p = sum(1 for l in txt.split('\n') if ' PASS' in l[:40] or l.startswith('PASS'))
    fl = [l[:200] for l in txt.split('\n') if ' FAIL' in l[:40] or l.startswith('FAIL')]
    summary[name] = {'rc': rc, 'pass_lines': p, 'fail_lines': fl, 'secs': round(time.time() - t0)}
    print(name, json.dumps(summary[name])[:400], flush=True)
json.dump(summary, open(f'{L}/summary.json', 'w'), indent=1)
open(f'{L}/done', 'w').write('GATEDONE')
