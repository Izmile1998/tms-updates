#!/bin/bash
# Local SQL test of C3, C3_rollback, C4 backup/restore on a Supabase-like shim. usage: run.sh
R=$(dirname "$0")/..; T=$(dirname "$0")
P="psql -h /var/tmp/pgc -p 55432 -U postgres -v ON_ERROR_STOP=1 -q -tA"
$P -d postgres -c "drop database if exists t969" -c "create database t969"
Q="$P -d t969"
pass=0; fail=0
chk(){ if [ "$2" == "$3" ]; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1 | expected [$3] got [$2]"; fail=$((fail+1)); fi; }
as(){ echo "set role authenticated; set request.jwt.claim.sub='10000000-0000-0000-0000-00000000000$1'; $2"; }
$Q -f $T/C4_local_shim.sql
# production-like data: 3 variants of 273006 + 12 other trucks, work orders 108 / 123 / 200
$Q <<'SQL'
insert into kv_store(company,key,value) values
('westmore','trucks',(select jsonb_agg(x) from (select jsonb_build_object('truck',t) x from unnest(array['273006','273006 SUB','SUBUNIT 273006']) t
   union all select jsonb_build_object('truck',(585500+g)::text) from generate_series(1,12) g) s)),
('westmore','db:fleetOff','[{"name":"489872 (Sub)"},{"name":"Sub Unit489872"}]'),
('westmore','db:workorders','[{"id":"108","unit":"273006 SUB","notes":"a"},{"id":"123","unit":"SUBUNIT 273006","truck":"SUBUNIT 273006","notes":"b"},{"id":"200","unit":"585512","notes":"c"},{"id":"300","unit":"Sub Unit489872","notes":"d"},{"id":"301","unit":"777000 Sub","notes":"e"}]');
SQL
# --- C3 apply twice (idempotent)
$Q -f $R/C3_wo_lock_persistent.sql && $Q -f $R/C3_wo_lock_persistent.sql; chk "C3 applies twice" "$?" "0"
chk "C3 functions present" "$($Q -c "select count(*) from pg_proc where proname like 'wo_lock%' or proname='kv_guard_wo_lock'")" "14"
# wade opens W108; damon cannot; damon's save that changes 108 keeps the server copy; master unlock moves lock
chk "wade opens 108" "$($Q -c "$(as 2 "select (wo_lock_open('westmore','108')->>'ok')")" | tail -1)" "true"
chk "damon refused" "$($Q -c "$(as 3 "select (wo_lock_open('westmore','108')->>'ok')")" | tail -1)" "false"
$Q -c "$(as 3 "update kv_store set value=jsonb_set(value,'{0,notes}','\"damon\"') where key='db:workorders'")"
chk "guard keeps server copy for locked 108" "$($Q -c "select value->0->>'notes' from kv_store where key='db:workorders'")" "a"
chk "mirror row lock:108" "$($Q -c "select value->>'name' from kv_store where key='lock:108'")" "Wade Test"
chk "admin (damon) cannot unlock" "$($Q -c "$(as 3 "select wo_lock_unlock('westmore','108')")" 2>&1 | grep -c 'only the master')" "1"
chk "master unlock -> master holds" "$($Q -c "$(as 1 "select wo_lock_unlock('westmore','108')->'lock'->>'name'")" | tail -1)" "Izzy Test"
chk "unlock logged" "$($Q -c "select count(*) from wo_lock_log where action='unlock'")" "1"
# --- C4 backup (twice: keeps the first copy)
$Q -f $R/C4_backup_before_969.sql >/dev/null && $Q -c "update kv_store set value=value||'[{\"truck\":\"later\"}]' where key='db:fleetOff'" && $Q -f $R/C4_backup_before_969.sql >/dev/null; chk "C4 backup runs twice" "$?" "0"
chk "backup keys" "$($Q -c "select count(*) from kv_backup_969")" "3"
chk "backup kept first copy" "$($Q -c "select jsonb_array_length(value) from kv_backup_969 where key='db:fleetOff'")" "2"
chk "app cannot read backup" "$($Q -c "$(as 2 "select count(*) from kv_backup_969")" 2>&1 | grep -c 'permission denied')" "1"
# --- simulate what 1.0.969 does: merge trucks, rename WO 108/123 units; another user later edits WO 200 and WO 123 notes
$Q -c "$(as 1 "select wo_lock_release('westmore','108')")" >/dev/null
$Q -c "$(as 1 "update kv_store set value=(select jsonb_agg(x) from jsonb_array_elements(value) x where x->>'truck' not like '%273006%')||'[{\"truck\":\"273006 Sub\",\"mergedFrom\":[\"273006\",\"273006 SUB\",\"SUBUNIT 273006\"]}]' where key='trucks'")"
$Q -c "$(as 1 "update kv_store set value='[{\"id\":\"108\",\"unit\":\"273006 Sub\",\"notes\":\"a\"},{\"id\":\"123\",\"unit\":\"273006 Sub\",\"truck\":\"273006 Sub\",\"notes\":\"b2 after merge\"},{\"id\":\"200\",\"unit\":\"585512\",\"notes\":\"c2\"},{\"id\":\"201\",\"unit\":\"273006 Sub\",\"notes\":\"new\"},{\"id\":\"300\",\"unit\":\"489872 Sub\",\"notes\":\"d\"},{\"id\":\"301\",\"unit\":\"777000 Sub\",\"notes\":\"e2\"}]' where key='db:workorders'")"
chk "merged trucks count" "$($Q -c "select jsonb_array_length(value) from kv_store where key='trucks'")" "13"
# --- rollback order from the checklist: C3_rollback (twice), then C4 restore in the SQL editor (no signed-in user)
$Q -c "$(as 2 "select wo_lock_open('westmore','200')")" >/dev/null
$Q -f $R/C3_rollback.sql && $Q -f $R/C3_rollback.sql; chk "C3_rollback runs twice" "$?" "0"
chk "lock objects gone" "$($Q -c "select (select count(*) from pg_proc where proname like 'wo_lock%' or proname='kv_guard_wo_lock')+(select count(*) from pg_class where relname in ('wo_locks','wo_lock_log'))+(select count(*) from pg_trigger where tgname='kv_guard_wo_lock')")" "0"
chk "lock mirror rows removed" "$($Q -c "select count(*) from kv_store where key like 'lock:%'")" "0"
chk "data untouched by C3_rollback" "$($Q -c "select jsonb_array_length(value) from kv_store where key='db:workorders'")" "6"
$Q -f $R/C4_restore_trucks.sql; chk "C4 restore runs (mass-delete guard emulated)" "$?" "0"
chk "trucks back to the copy" "$($Q -c "select (k.value=b.value)::text from kv_store k join kv_backup_969 b using(company,key) where key='trucks'")" "true"
chk "fleetOff back to the copy" "$($Q -c "select jsonb_array_length(value) from kv_store where key='db:fleetOff'")" "2"
chk "WO 108 unit back" "$($Q -c "select x->>'unit' from kv_store, jsonb_array_elements(value) x where key='db:workorders' and x->>'id'='108'")" "273006 SUB"
chk "WO 123 unit+truck back, later notes kept" "$($Q -c "select concat_ws('|',x->>'unit',x->>'truck',x->>'notes') from kv_store, jsonb_array_elements(value) x where key='db:workorders' and x->>'id'='123'")" "SUBUNIT 273006|SUBUNIT 273006|b2 after merge"
chk "WO 200 later change kept" "$($Q -c "select x->>'notes' from kv_store, jsonb_array_elements(value) x where key='db:workorders' and x->>'id'='200'")" "c2"
chk "new WO 201 (no copy) kept as is" "$($Q -c "select x->>'unit' from kv_store, jsonb_array_elements(value) x where key='db:workorders' and x->>'id'='201'")" "273006 Sub"
chk "WO order and count kept" "$($Q -c "select string_agg(x->>'id',',' order by o) from kv_store, jsonb_array_elements(value) with ordinality y(x,o) where key='db:workorders'")" "108,123,200,201,300,301"
chk "WO 300 (489872 merge) unit back" "$($Q -c "select x->>'unit' from kv_store, jsonb_array_elements(value) x where key='db:workorders' and x->>'id'='300'")" "Sub Unit489872"
chk "WO 301 already named N Sub: unchanged, later notes kept" "$($Q -c "select concat_ws('|',x->>'unit',x->>'notes') from kv_store, jsonb_array_elements(value) x where key='db:workorders' and x->>'id'='301'")" "777000 Sub|e2"
# --- re-apply C3 after rollback (publish again)
$Q -f $R/C3_wo_lock_persistent.sql; chk "C3 re-applies after rollback" "$?" "0"
echo "TOTAL pass=$pass fail=$fail"
