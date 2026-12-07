#!/bin/bash
cd C:/Users/USER/Desktop/PCS/tools
while ! grep -q VISDONE /tmp/vis_c.log 2>/dev/null; do sleep 10; done
pkill -f mocksb.py; sleep 1; ./srv.sh
E=C:/Users/USER/Desktop/PCS/up/evidence
./run_gate.sh final957 http://localhost:8769/index.html
pkill -f mocksb.py; sleep 1; ./srv.sh
TMS_URL=http://localhost:8765/index.html timeout 1800 python3 -u tsafety.py final954 > $E/logs_final954_tsafety.log 2>&1
TMS_URL=http://localhost:8765/index.html SYNC_OUT=$E/sync_S0-S15_final954.json timeout 900 python3 -u tsyncaudit.py > $E/logs_final954_tsyncaudit.log 2>&1
TMS_URL=http://localhost:8765/index.html SYNC_OUT2=$E/sync_S16-S17_final954.json timeout 600 python3 -u tsyncaudit2.py > $E/logs_final954_tsyncaudit2.log 2>&1
for x in base954:8765 cand957:8769; do TMS_URL=http://localhost:${x#*:}/index.html timeout 1500 python3 -u tleak2.py 30 $E/leak_30_${x%:*}.json > $E/logs_leak_${x%:*}.log 2>&1; done
SHOT=$E/chains_957.png TMS_URL=http://localhost:8769/index.html timeout 200 python3 tchains.py 2>&1 | grep "^{" > $E/chains_957.json
for x in base954:8765 cand957:8769; do PERF_OUT=$E/perf_${x%:*}.json TMS_URL=http://localhost:${x#*:}/index.html timeout 1800 python3 -u aperf.py > $E/logs_perf_${x%:*}.log 2>&1; done
echo FINALDONE > $E/final.done
