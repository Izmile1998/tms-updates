#!/bin/bash
# make the test copy of a build: sanitized + one test hook line.  usage: mktest.sh <build.html> <dir> <port>
set -e
D=${2:-C:/Users/USER/Desktop/PCS/hc}; P=${3:-8767}; mkdir -p $D
for a in 3d img icon-180.png icon-192.png icon-512.png penske.pdf; do [ -e $D/$a ] || cp -r C:/Users/USER/Desktop/PCS/h/$a $D/; done
python3 C:/Users/USER/Desktop/PCS/tools/sanitize.py "$1" /tmp/cand_s_$P.html >/dev/null
python3 - "$D" "$P" <<'PY'
import sys
D,P=sys.argv[1],sys.argv[2]
s=open('/tmp/cand_s_'+P+'.html',encoding='utf-8').read()
i=s.index('/* ---------- V927 / V937: Estimates window');j=s.index('</script>',i);k=s.rindex('})();',i,j)
s=s[:k]+'window.__ev=c=>eval(c);\n'+s[k:]
open(D+'/index.html','w',encoding='utf-8').write(s)
PY
curl -s -o /dev/null localhost:$P || (cd $D && setsid nohup python3 -m http.server $P >/dev/null 2>&1 &)
sleep 1; echo served $P
