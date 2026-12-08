"""Before/after list: python3 report971.py b969 b971 -> findings971.json + FINDINGS_971.md (no names, no screenshots)."""
import json, sys, collections, re
D = '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit971'
B, A = sys.argv[1:3]
MODES = ('classic-light', 'classic-dark', 'mc-light', 'mc-dark')
def key(f): return (f['kind'], re.sub(r'\.(active)\b', '', f['sel']), f.get('text', '')[:40])
def win(w): return re.sub(r' \(from .*\)$', '', w)
rows = collections.OrderedDict()
for m in MODES:
    bf = json.load(open(f'{D}/{B}/{m}.json'))['findings']
    af = json.load(open(f'{D}/{A}/{m}.json'))['findings']
    am = {}
    for f in af: am.setdefault((win(f['where']),) + key(f), f)
    for f in bf:
        k = (win(f['where']),) + key(f)
        r = rows.setdefault(k[:1] + (f['kind'], f.get('text', '')[:40], f.get('extra', '') or ''), {'modes': {}, 'sel': f['sel']})
        a = am.pop(k, None)
        r['modes'][m] = {'before': f.get('ratio') or (f.get('pixel') or {}).get('ratio'), 'fg': f.get('fg'), 'bg': f.get('bg'),
                         'after': None if a is None else (a.get('ratio') or (a.get('pixel') or {}).get('ratio') or 'still'),
                         'shot_before': f.get('shot'), 'shot_after': (a or {}).get('shot')}
    for k, a in am.items():   # new findings after (regressions)
        r = rows.setdefault(k[:1] + (a['kind'], a.get('text', '')[:40], 'NEW in ' + A), {'modes': {}, 'sel': a['sel']})
        r['modes'][m] = {'before': None, 'after': a.get('ratio') or 'new', 'fg': a.get('fg'), 'bg': a.get('bg'), 'shot_after': a.get('shot')}
out = [{'window': k[0], 'kind': k[1], 'what': k[2], 'note': k[3], 'sel': v['sel'], 'modes': v['modes']} for k, v in rows.items()]
json.dump(out, open(f'{D}/{A}/findings971.json', 'w'), indent=1)
fixed = sum(1 for r in out for m in r['modes'].values() if m['before'] is not None and m['after'] is None)
left = [(r, mm, m) for r in out for mm, m in r['modes'].items() if m['after'] is not None]
print('items', len(out), 'fixed (item x mode)', fixed, 'remaining/new', len(left))
for r, mm, m in left: print(' ', mm, r['window'][:30], '|', r['kind'], '|', r['what'][:30], '|', m.get('before'), '->', m['after'], r['note'][:30])
