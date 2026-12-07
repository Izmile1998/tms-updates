#!/bin/bash
cd C:/Users/USER/Desktop/PCS/tools; ./srv.sh
L=C:/Users/USER/Desktop/PCS/audit
for pass in "light populated 1" "dark populated 0" "light empty 0"; do
  set -- $pass
  for try in 1 2; do timeout 2400 python3 -u acrawl.py $1 $2 $3 >> $L/crawl_$1_$2.log 2>&1 && break; ./srv.sh; done
done
echo CRAWLDONE >> $L/run_all.log
timeout 1700 python3 -u apop.py > $L/apop.log 2>&1; ./srv.sh
timeout 900 python3 -u apop2.py > $L/apop2.log 2>&1; ./srv.sh
timeout 1500 python3 -u aexp.py > $L/aexp.log 2>&1; ./srv.sh
timeout 900 python3 -u aexp2.py > $L/aexp2.log 2>&1; ./srv.sh
timeout 600 python3 -u aextra.py > $L/aextra.log 2>&1; ./srv.sh
timeout 600 python3 -u tsyncaudit2.py > $L/tsync2b.log 2>&1; ./srv.sh
timeout 700 python3 -u trec.py > $L/trec.log 2>&1
echo ALLDONE >> $L/run_all.log
