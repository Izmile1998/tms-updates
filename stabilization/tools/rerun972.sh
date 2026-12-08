#!/bin/bash
# rerun the suites that failed in the 1.0.972 gate: build x field-order setting
cd /tmp/claude-0/s/154506341217/scratchpad/pcsrun/tools
for combo in "v972 0" "v972 1" "v971 1"; do set -- $combo; u=$1; jb=$2; L=../gatelogs/rerun_${u}_jb$jb; mkdir -p $L
 for t in "tsafety.py r$u$jb" "tsyncaudit.py" "tsave2.py" "tmulti.py" "t963.py r$u$jb"; do n=${t%%.py*}
  curl -s localhost:8766/cfg -d "{\"jsonb\":$jb}" >/dev/null
  SYNC_OUT=$L/s1.json SYNC_OUT2=$L/s2.json TMS_URL=http://localhost:8765/$u.html PYTHONIOENCODING=utf-8 timeout 1800 python3 -u $t > $L/$n.log 2>&1
  echo "$u jb$jb $n rc=$? fails: $(grep -c FAIL $L/$n.log) $(grep FAIL $L/$n.log | cut -c1-90 | tr '\n' '|')"
 done; done
curl -s localhost:8766/cfg -d '{"jsonb":0}' >/dev/null
echo DONE
