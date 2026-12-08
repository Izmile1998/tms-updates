"""Make the production copy of a tested build WITHOUT touching live/:
  production lines (connection settings, carrier directory, sample invoice, ...) come from the current live/index.html
  wherever the tested build holds the sanitized version of the same line; the one-time fleet starter list V92_SEED is
  shipped EMPTY (production already has its fleet data, so it is never used there; the live copy carried real driver
  names, phones, VINs and plates in it).
usage: python3 mklive.py <live/index.html (current production)> <sanitized base TMS_v1.0.962.html> <tested build> <out.html> [names.txt]
The output is checked: no sanitizing placeholder left in a restored line, no V92_SEED data, none of the names listed in
names.txt (one per line, kept outside the repository) anywhere in the file."""
import difflib, json, re, sys
live_p, base_p, new_p, out_p = sys.argv[1:5]
names = [l.strip().upper() for l in open(sys.argv[5], encoding='utf-8')] if len(sys.argv) > 5 else []
live = open(live_p, encoding='utf-8').read().split('\n'); base = open(base_p, encoding='utf-8').read().split('\n')
new = open(new_p, encoding='utf-8').read()
assert len(live) == len(base), 'live and sanitized base are not the same build'
SEED = re.compile(r'^(\s*const V92_SEED=)(\{.*\});\s*$')
pairs = []
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, live, base, autojunk=False).get_opcodes():
    if tag == 'equal': continue
    assert tag == 'replace' and i2 - i1 == j2 - j1, ('unexpected change', tag, i1, j1)
    for a, b in zip(live[i1:i2], base[j1:j2]):
        if SEED.match(a): continue          # the starter list is not restored
        if 'id="tmsNotes"' in a: continue   # the release notes stay the sanitized ones of the tested build
        pairs.append((b, a))
out = new.split('\n'); idx = {}
for n, l in enumerate(out): idx.setdefault(l, []).append(n)
done = 0; missing = []
for b, a in pairs:
    hit = idx.get(b, [])
    if len(hit) != 1: missing.append((len(hit), b[:120])); continue
    out[hit[0]] = a; done += 1
# the starter list: same keys, no data
k = [n for n, l in enumerate(out) if SEED.match(l)]; assert len(k) == 1, 'V92_SEED line'
m = SEED.match(out[k[0]]); seed = json.loads(m.group(2))
out[k[0]] = m.group(1) + json.dumps({key: ([] if isinstance(v, list) else {}) for key, v in seed.items()}) + ';'
res = '\n'.join(out)
assert "CLOUD_URL='https://REDACTED" not in res and 'REDACTED_' not in res.split('CLOUD_KEY=')[1][:40], 'connection settings not restored'
bad = [nm for nm in names if nm and nm in res.upper()]
open(out_p, 'w', encoding='utf-8', newline='').write(res)
print(json.dumps({'restored_lines': done, 'of': len(pairs), 'not_found': missing[:10], 'seed_keys': list(seed), 'names_found': len(bad)}))
sys.exit(1 if (missing or bad) else 0)
