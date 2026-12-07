"""Make a real-database test copy of a build: connection points at the isolated test branch (anon key, test accounts),
the Supabase library is served locally (same version 2.45.4), plus the window.__ev test hook. Production values are
replaced and asserted absent."""
import sys, json, re
src, dst = sys.argv[1], sys.argv[2]
E = json.load(open('C:/Users/USER/Desktop/PCS/real/env.json'))
s = open(src, encoding='utf-8').read()
old = re.search(r"const CLOUD_URL='[^']*',CLOUD_KEY='[^']*';", s).group(0)
s = s.replace(old, "const CLOUD_URL='%s',CLOUD_KEY='%s';" % (E['url'], E['anon']))
s = s.replace('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js', 'supabase.js')
i = s.index('/* ---------- V927 / V937: Estimates window'); j = s.index('</script>', i); k = s.rindex('})();', i, j)
s = s[:k] + 'window.__ev=c=>eval(c);\n' + s[k:]
assert 'tmudehcx' + 'raseiciwsizp' not in s, 'production address still present'
open(dst, 'w', encoding='utf-8').write(s); print('real test copy ->', dst)
