#!/bin/bash
# $1 = label, $2 = url
cd C:/Users/USER/Desktop/PCS/tools; ./srv.sh; L=C:/Users/USER/Desktop/PCS/up/evidence/logs_$1; mkdir -p $L
export TMS_URL=$2
timeout 1800 python3 -u tsafety.py $1 > $L/tsafety.log 2>&1
SYNC_OUT=C:/Users/USER/Desktop/PCS/up/evidence/sync_S0-S15_$1.json timeout 900 python3 -u tsyncaudit.py > $L/tsyncaudit.log 2>&1
SYNC_OUT2=C:/Users/USER/Desktop/PCS/up/evidence/sync_S16-S17_$1.json timeout 600 python3 -u tsyncaudit2.py > $L/tsyncaudit2.log 2>&1
timeout 600 python3 -u tinv.py $2 400 800 > $L/tinv.log 2>&1
timeout 600 python3 -u trepro2.py > $L/trepro2.log 2>&1
timeout 600 python3 -u tsave2.py > $L/tsave2.log 2>&1
timeout 900 python3 -u tmulti.py > $L/tmulti_estimates.log 2>&1
echo GATEDONE > $L/done
