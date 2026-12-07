-- Release C / C2 rollback: removes the work-order lock functions and table (nothing else used them). Idempotent.
begin;
drop function if exists public.wo_lock_break(text, text);
drop function if exists public.wo_lock_status(text, text);
drop function if exists public.wo_lock_release(text, text, text);
drop function if exists public.wo_lock_heartbeat(text, text, text, int);
drop function if exists public.wo_lock_acquire(text, text, text, int);
drop function if exists public.wo_lock_holder(public.wo_locks);
drop function if exists public.wo_lock_check(text, text, text);
drop table if exists public.wo_locks;
commit;
