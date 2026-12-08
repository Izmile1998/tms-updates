"""Generate 1.0.971 contrast CSS from the before-scan findings.
python3 gen971.py <scan dir> -> prints CSS; writes plan json (rule -> findings) next to it."""
import json, sys, re, colorsys, collections
D = sys.argv[1]
def h2r(h): h = h.lstrip('#'); return [int(h[i:i+2], 16) for i in (0, 2, 4)]
def r2h(c): return '#' + ''.join('%02x' % max(0, min(255, round(v))) for v in c)
def lin(v): v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
def L(c): return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])
def CR(a, b): x, y = L(a), L(b); return (max(x, y) + .05) / (min(x, y) + .05)
def shift(c, t):  # t<0 darker (towards black), t>0 lighter, keeping hue (HLS lightness)
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in c])
    l = max(0, min(1, l + t)); return [v * 255 for v in colorsys.hls_to_rgb(h, l, s)]
def fix_fg(fg, bgs, need):
    dark = L(fg) > sum(L(b) for b in bgs) / len(bgs)   # text lighter than its background -> lighten it further (keep polarity)
    for i in range(1, 101):
        c = shift(fg, (i / 100) * (1 if dark else -1))
        if min(CR(c, b) for b in bgs) >= need + 0.15: return r2h(c)
    return None
def fix_bg(bgs, fg, need, img):   # text cannot move further: move the background (all gradient stops) away from it
    up = L(fg) < sum(L(b) for b in bgs) / len(bgs)
    stops = [h2r('#%02x%02x%02x' % tuple(int(float(x)) for x in m.split(',')[:3])) for m in re.findall(r'rgba?\(([^)]+)\)', img or '')]
    for i in range(1, 101):
        t = (i / 100) * (1 if up else -1)
        if stops:
            ns = [shift(c, t) for c in stops]
            if min(CR(fg, c) for c in ns) >= need + 0.15:
                k = iter(ns); return re.sub(r'rgba?\([^)]+\)', lambda m: r2h(next(k)), img)
        else:
            c = shift(bgs[0], t)
            if CR(fg, c) >= need + 0.15: return r2h(c)
    return None
def path_sel(sel):
    parts = [p.strip() for p in sel.split('>')]
    out = []
    for p in reversed(parts):
        p = re.sub(r'\.(active|hover|focus|a971\w*)\b', '', p)
        out.insert(0, p)
        if len(out) >= 2 and re.search(r'[.#]', p): break
    return ' > '.join(out)
def classy(s): return bool(re.search(r'[.#]', s or ''))
rules = collections.OrderedDict(); plan = collections.defaultdict(list); skipped = []
for mode in ('classic-light', 'mc-light', 'classic-dark', 'mc-dark'):
    look, theme = mode.split('-')
    for f in json.load(open(f'{D}/{mode}.json'))['findings']:
        if f['kind'] not in ('text', 'close', 'icon') or 'fgRaw' not in f: continue
        if re.search(r'Sync details|g2-chip|g2-time|v9-editor-actions|mdi-title-actions|v89-cc|v89-ed|v89-role|v92-st|v80-out|v91on|pp-box|trn-tile|rb-ico|v91-hd|v91-ht|v82-clean|trn-pills', f['where'] + ' ' + f['sel']): continue   # written by hand in p16
        if 'Dashboard Simulator' in f['where']: skipped.append((mode, f['where'], f['text'], 'simulated off warning lamp (by design)')); continue
        sel = f['css'] if classy(f.get('css')) else path_sel(f['sel'])
        NARROW = {'div.dd-h': '.pp-box > div.dd-h', 'button.dd-cn': '.pp-box button.dd-cn'}   # same class is used by other pop-ups
        if not classy(sel): skipped.append((mode, f['where'], f['text'], 'no usable selector ' + sel)); continue
        bgs = [h2r(b) for b in f['bgs']]; fg = h2r(f['fg']); need = f['need']
        sel = NARROW.get(sel, sel); key = (theme, look, sel)
        c = fix_fg(fg, bgs, need)
        if c: prop, val = 'color', c
        else:
            bs = f.get('bgCss') or ''
            bs = NARROW.get(bs, bs)
            if not classy(bs): skipped.append((mode, f['where'], f['text'], 'bg needs change, no selector')); continue
            c = fix_bg(bgs, fg, need, f.get('bgImg')); key = (theme, look, bs); prop, val = 'background', c
            if not c: skipped.append((mode, f['where'], f['text'], 'no fix found')); continue
        old = rules.get(key)
        if old and old[0] == prop:   # several findings on one rule: keep the one with most contrast vs everything
            if prop == 'color' and L(h2r(val)) * (1 if theme == 'light' else -1) > L(h2r(old[1])) * (1 if theme == 'light' else -1): val = old[1]
        rules[key] = (prop, val); plan[f'{theme}|{look}|{key[2]}'].append([f['where'], f['text'][:40], f['fg'], f['bg'], f['ratio'], val])
# merge looks when equal
out = []; done = set()
for (theme, look, sel), (prop, val) in rules.items():
    if (theme, sel) in done: continue
    other = rules.get((theme, 'mc' if look == 'classic' else 'classic', sel))
    tp = 'body.v14-dark' if theme == 'dark' else 'body:not(.v14-dark)'
    hp = 'html.v971'
    if other == (prop, val) or other is None and False:
        out.append(f'{hp} {tp} {sel}{{{prop}:{val}!important}}'); done.add((theme, sel)); continue
    lp = 'html.v971.v967-mc' if look == 'mc' else 'html.v971:not(.v967-mc)'
    out.append(f'{lp} {tp} {sel}{{{prop}:{val}!important}}')
open(f'{D}/gen971_plan.json', 'w').write(json.dumps({'plan': plan, 'skipped': skipped}, indent=1))
print('\n'.join(out))
print(len(out), 'rules;', len(skipped), 'skipped', file=sys.stderr)
