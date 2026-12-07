#!/bin/bash
cd C:/Users/USER/Desktop/PCS/tools
for t in tsig tundo tappundo fin2 trev tsave2 tmulti tlay taaa3 tinv tinv2 taaa4 taaa5 taaa6 taaa7 taaa8 trepro2; do
  echo "== $t"
  timeout 900 python3 $t.py $( [ $t = tinv ] && echo "http://localhost:8765/index.html 150 3000") 2>&1 | grep -v agent | grep -E "FAIL|SUMMARY|Error|line [0-9]+, in main|PERF|ms" | head -12
done
echo ALLDONE
