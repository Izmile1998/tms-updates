"""Test copy of an already-sanitized build: the build plus the one test hook line (same as mktest.py after sanitize.py)."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', newline='').read().replace('\r\n', '\n')
assert 'tmudehcx' + 'raseiciwsizp' not in s, 'production address present'
i = s.index('/* ---------- V927 / V937: Estimates window'); j = s.index('</script>', i); k = s.rindex('})();', i, j)
s = s[:k] + 'window.__ev=c=>eval(c);\n' + s[k:]
open(dst, 'w', encoding='utf-8', newline='').write(s); print('test copy', dst, len(s))
