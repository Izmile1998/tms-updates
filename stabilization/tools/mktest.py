"""Windows port of up/mktest.sh: make the sanitized test copy of a build with the one test hook line.
usage: python mktest.py <build.html> [dir=C:/Users/USER/Desktop/PCS/h]"""
import os, subprocess, sys, tempfile
ROOT = 'C:/Users/USER/Desktop/PCS'
src = sys.argv[1]; D = sys.argv[2] if len(sys.argv) > 2 else ROOT + '/h'; NAME = sys.argv[3] if len(sys.argv) > 3 else 'index.html'
os.makedirs(D, exist_ok=True)
tmp = os.path.join(tempfile.gettempdir(), 'cand_s_%d.html' % os.getpid())
subprocess.run([sys.executable, ROOT + '/tools/sanitize.py', src, tmp], check=True, stdout=subprocess.DEVNULL)
s = open(tmp, encoding='utf-8', newline='').read().replace('\r\n', '\n')
i = s.index('/* ---------- V927 / V937: Estimates window'); j = s.index('</script>', i); k = s.rindex('})();', i, j)
s = s[:k] + 'window.__ev=c=>eval(c);\n' + s[k:]
open(D + '/' + NAME, 'w', encoding='utf-8', newline='').write(s)
os.remove(tmp)
print('test copy', D + '/' + NAME, len(s))
