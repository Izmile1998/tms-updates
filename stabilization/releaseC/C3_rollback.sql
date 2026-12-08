-- Release C / C3 rollback: removes the persistent work-order locks (guard trigger, functions, tables and the
-- 'lock:' mirror rows written by them). App build 1.0.962 does not use any of it. Idempotent.
begin;
drop trigger if exists kv_guard_wo_lock on public.kv_store;
drop function if exists public.kv_guard_wo_lock();
drop function if exists public.wo_lock_log_list(text, int);
drop function if exists public.wo_lock_ack(text, bigint[]);
drop function if exists public.wo_lock_lost(text);
drop function if exists public.wo_lock_unlock(text, text);
drop function if exists public.wo_lock_list(text);
drop function if exists public.wo_lock_release_mine(text);
drop function if exists public.wo_lock_release(text, text);
drop function if exists public.wo_lock_release_temp(text, text[]);
drop function if exists public.wo_lock_claim(text, text[]);
drop function if exists public.wo_lock_open(text, text);
drop function if exists public.wo_lock_mirror(text, text);
drop function if exists public.wo_lock_json(public.wo_locks);
drop function if exists public.wo_lock_ok(text);
delete from public.kv_store where key like 'lock:%' and jsonb_typeof(value) = 'object' and value->>'v' = '968';
drop table if exists public.wo_lock_log;
drop table if exists public.wo_locks;
commit;
