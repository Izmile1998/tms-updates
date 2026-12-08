#!/bin/bash
# final real-branch runs on the final 1.0.969 build, one after another (they share the test branch)
cd /tmp/claude-0/s/154506341217/scratchpad/pcsrun/real; L=/tmp/claude-0/s/154506341217/scratchpad/final969; mkdir -p $L
export REAL_APP=http://localhost:8791/v969.html
timeout 2400 python3 tL968.py b969 > $L/tL968.log 2>&1; echo "tL968 rc=$?" >> $L/done.txt
timeout 1200 python3 tT969.py b969 > $L/tT969.log 2>&1; echo "tT969 rc=$?" >> $L/done.txt
timeout 1800 python3 tF_multi.py b969 > $L/tF_multi.log 2>&1; echo "tF_multi rc=$?" >> $L/done.txt
timeout 1800 python3 treal_a.py b969 > $L/treal_a.log 2>&1; echo "treal_a rc=$?" >> $L/done.txt
timeout 1800 python3 tF_mixed969.py b969 > $L/tF_mixed.log 2>&1; echo "tF_mixed rc=$?" >> $L/done.txt
timeout 1200 python3 tF_traffic.py b969 > $L/tF_traffic.log 2>&1; echo "tF_traffic rc=$?" >> $L/done.txt
echo ALLDONE >> $L/done.txt
