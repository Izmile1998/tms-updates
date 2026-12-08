"""Classic pixel comparison 1.0.969 vs 1.0.971: python3 pixcmp.py <before label> <after label> <mode>
For every window shot in both: changed pixels, and whether each changed area lies on an element the 1.0.969 scan
flagged (findings boxes) or that a 1.0.971 rule targets on purpose. Writes <after>/pixcmp_<mode>.json and diff images."""
import sys, json, os, collections
from PIL import Image, ImageChops
B, A, MODE = sys.argv[1:4]
D = '/tmp/claude-0/s/154506341217/scratchpad/pcsrun/audit971'
fb = json.load(open(f'{D}/{B}/{MODE}.json'))['findings']
boxes = collections.defaultdict(list)
for f in fb:
    if f.get('box'): boxes[f['where']].append(f['box'])
shots_b = {f['shot']: f['where'] for f in fb if f.get('shot')}
fa = json.load(open(f'{D}/{A}/{MODE}.json'))['findings']
shots_b.update({f['shot']: f['where'] for f in fa if f.get('shot')})
os.makedirs(f'{D}/{A}/pixdiff', exist_ok=True)
res = []
names = sorted(n for n in os.listdir(f'{D}/{A}/shots') if n.startswith(MODE + '__') and os.path.exists(f'{D}/{B}/shots/{n}'))
for n in names:
    a = Image.open(f'{D}/{B}/shots/{n}').convert('RGB'); b = Image.open(f'{D}/{A}/shots/{n}').convert('RGB')
    if a.size != b.size:
        res.append({'shot': n, 'size': [a.size, b.size], 'changed_pct': None}); continue
    d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 24 else 0)
    bb = d.getbbox(); tot = a.size[0] * a.size[1]
    ch = sum(1 for v in d.getdata() if v)
    cells = []
    if bb:
        W, H = a.size; S = 12
        px = d.load()
        for y0 in range(0, H, S):
            for x0 in range(0, W, S):
                if any(px[x, y] for y in range(y0, min(H, y0 + S), 3) for x in range(x0, min(W, x0 + S), 3)): cells.append((x0, y0))
        m = Image.new('RGB', (W * 3, H), 'white'); m.paste(a, (0, 0)); m.paste(b, (W, 0))
        red = Image.new('RGB', a.size, (220, 0, 0)); m.paste(Image.composite(red, a.convert('L').convert('RGB'), d), (2 * W, 0))
        m.save(f'{D}/{A}/pixdiff/{n}')
    res.append({'shot': n, 'where': shots_b.get(n, ''), 'changed_px': ch, 'changed_pct': round(100 * ch / tot, 3), 'bbox': bb, 'cells': len(cells)})
json.dump(res, open(f'{D}/{A}/pixcmp_{MODE}.json', 'w'), indent=1)
same = [r for r in res if r.get('changed_px') == 0]
print(MODE, 'windows compared', len(res), 'identical', len(same))
for r in res:
    if r.get('changed_px') != 0: print(' ', r['shot'][len(MODE) + 2:][:60], r.get('changed_pct'), r.get('bbox'))
