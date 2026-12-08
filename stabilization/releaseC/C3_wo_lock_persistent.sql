-- =====================================================================================================================
-- Release C / C3 - work-order locks that do not expire (owner's rule of 8 Dec 2026), for app build 1.0.968.
-- Replaces C2 (which was only on the test branch and is never applied to production). Rollback: C3_rollback.sql.
-- Idempotent. Needs the S1/P1 hotfix (public.tms_known_company, public.is_active, public.is_master; on production).
--
-- Rule:
--  * The first ACCOUNT that opens a work order holds its lock. Anyone else gets view-only. The lock has no timer: it
--    stays when the holder loses internet, closes the browser or the PC crashes.
--  * It is released only by the holder's account (any computer): closing the work order while online, or signing out
--    (wo_lock_release / wo_lock_release_mine).
--  * The master account (profiles.role = 'master'; not Admins, not Standard users) can unlock: the lock moves to the
--    master and the unlock is logged (wo_lock_log). The previous holder's changes made before the unlock are never kept.
--  * Server guard (trigger on kv_store 'db:workorders'): a save that changes or deletes a work order locked by another
--    account keeps the server's copy of that work order (the rest of the save goes through). The same holds for the
--    previous holder of an unlocked work order until their app has acknowledged the unlock.
--  * Saves of work orders that nobody has open take a short "temporary" lock while they are written (2-minute
--    safety limit), so a delete and a save of the same work order can never interleave.
--  * Every change is mirrored to kv_store row 'lock:<work order id>' so other computers see it live.
-- =====================================================================================================================
begin;

-- C2 (test branch only) had a different shape (session + expiry): remove it
do $$ begin
  if exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = 'wo_locks' and column_name = 'session_id') then
    drop function if exists public.wo_lock_break(text, text);
    drop function if exists public.wo_lock_status(text, text);
    drop function if exists public.wo_lock_release(text, text, text);
    drop function if exists public.wo_lock_heartbeat(text, text, text, int);
    drop function if exists public.wo_lock_acquire(text, text, text, int);
    drop function if exists public.wo_lock_holder(public.wo_locks);
    drop function if exists public.wo_lock_check(text, text, text);
    drop table public.wo_locks;
  end if;
end $$;

create table if not exists public.wo_locks (
  company     text        not null,
  wo_id       text        not null,
  user_id     uuid        not null,
  user_name   text,
  user_email  text,
  acquired_at timestamptz not null default now(),
  temp        boolean     not null default false,
  primary key (company, wo_id),
  constraint wo_locks_wo_len check (length(wo_id) between 1 and 200)
);
create table if not exists public.wo_lock_log (
  id         bigserial   primary key,
  company    text        not null,
  wo_id      text        not null,
  action     text        not null,
  at         timestamptz not null default now(),
  by_user    uuid,
  by_name    text,
  from_user  uuid,
  from_name  text,
  from_since timestamptz,
  acked_at   timestamptz
);
create index if not exists wo_lock_log_from on public.wo_lock_log (from_user) where acked_at is null;
alter table public.wo_locks enable row level security;      -- no policies: only the functions below touch them
alter table public.wo_lock_log enable row level security;
revoke all on table public.wo_locks, public.wo_lock_log from public, anon, authenticated;
grant all on table public.wo_locks, public.wo_lock_log to service_role;
revoke all on sequence public.wo_lock_log_id_seq from public, anon, authenticated;

create or replace function public.wo_lock_ok(p_company text) returns text
language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'sign in first' using errcode = '42501'; end if;
  if not (public.is_active() and public.tms_known_company(p_company)) then raise exception 'not allowed for this company' using errcode = '42501'; end if;
  return lower(btrim(p_company));
end $$;

create or replace function public.wo_lock_json(l public.wo_locks) returns jsonb
language sql stable as $$
  select case when l.company is null then null else jsonb_build_object('id', l.wo_id, 'uid', l.user_id, 'name', l.user_name, 'email', l.user_email,
    'since', l.acquired_at, 'temp', l.temp, 'mine', l.user_id = auth.uid()) end
$$;

-- mirror of one lock into kv_store (live updates on the other computers); null = no lock
create or replace function public.wo_lock_mirror(p_company text, p_wo text) returns void
language plpgsql volatile security definer set search_path = public as $$
declare l public.wo_locks; v jsonb;
begin
  select * into l from public.wo_locks where company = p_company and wo_id = p_wo and not temp;
  if found then
    v := jsonb_build_object('v', 968, 'id', l.wo_id, 'uid', l.user_id, 'name', l.user_name, 'email', l.user_email, 'since', l.acquired_at);
    insert into public.kv_store (company, key, value, updated_by, updated_at) values (p_company, 'lock:' || p_wo, v, auth.uid(), now())
      on conflict (company, key) do update set value = excluded.value, updated_by = excluded.updated_by, updated_at = excluded.updated_at
      where kv_store.value is distinct from excluded.value;
  else
    delete from public.kv_store where company = p_company and key = 'lock:' || p_wo;
  end if;
end $$;

-- open a work order for editing: {ok, mine, lock{...}}; ok=false: another account holds it (lock = holder)
create or replace function public.wo_lock_open(p_company text, p_wo text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company); r public.wo_locks; nm text; em text;
begin
  if p_wo is null or length(p_wo) not between 1 and 200 then raise exception 'bad work order id' using errcode = '22023'; end if;
  select coalesce(nullif(btrim(full_name), ''), email), email into nm, em from public.profiles where id = auth.uid();
  insert into public.wo_locks as w (company, wo_id, user_id, user_name, user_email, acquired_at, temp)
  values (c, p_wo, auth.uid(), nm, em, now(), false)
  on conflict (company, wo_id) do update
     set user_id = excluded.user_id, user_name = excluded.user_name, user_email = excluded.user_email, temp = false,
         acquired_at = case when w.user_id = excluded.user_id and not w.temp then w.acquired_at else now() end
   where w.user_id = excluded.user_id or (w.temp and w.acquired_at < now() - interval '2 minutes')
  returning * into r;
  if found then
    perform public.wo_lock_mirror(c, p_wo);
    return jsonb_build_object('ok', true, 'mine', true, 'lock', public.wo_lock_json(r), 'server_now', now());
  end if;
  select * into r from public.wo_locks where company = c and wo_id = p_wo;
  return jsonb_build_object('ok', false, 'mine', false, 'lock', public.wo_lock_json(r), 'server_now', now());
end $$;

-- temporary locks while saving work orders that are not open: [{id, mine, temp, lock}]
create or replace function public.wo_lock_claim(p_company text, p_ids text[]) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company); i text; r public.wo_locks; nm text; em text; out jsonb := '[]'::jsonb;
begin
  if coalesce(array_length(p_ids, 1), 0) > 2000 then raise exception 'too many work orders' using errcode = '22023'; end if;
  select coalesce(nullif(btrim(full_name), ''), email), email into nm, em from public.profiles where id = auth.uid();
  foreach i in array coalesce(p_ids, '{}') loop
    continue when i is null or length(i) not between 1 and 200;
    insert into public.wo_locks as w (company, wo_id, user_id, user_name, user_email, acquired_at, temp)
    values (c, i, auth.uid(), nm, em, now(), true)
    on conflict (company, wo_id) do update
       set user_id = excluded.user_id, user_name = excluded.user_name, user_email = excluded.user_email, acquired_at = now(), temp = true
     where w.temp and (w.user_id = excluded.user_id or w.acquired_at < now() - interval '2 minutes')
    returning * into r;
    if found then out := out || jsonb_build_array(jsonb_build_object('id', i, 'mine', true, 'temp', true));
    else
      select * into r from public.wo_locks where company = c and wo_id = i;
      out := out || jsonb_build_array(jsonb_build_object('id', i, 'mine', r.user_id = auth.uid(), 'temp', false, 'lock', public.wo_lock_json(r)));
    end if;
  end loop;
  return out;
end $$;

create or replace function public.wo_lock_release_temp(p_company text, p_ids text[]) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company); n int;
begin
  delete from public.wo_locks where company = c and wo_id = any(coalesce(p_ids, '{}')) and user_id = auth.uid() and temp;
  get diagnostics n = row_count;
  return jsonb_build_object('ok', true, 'released', n);
end $$;

-- close: releases only the caller's own lock
create or replace function public.wo_lock_release(p_company text, p_wo text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company);
begin
  delete from public.wo_locks where company = c and wo_id = p_wo and user_id = auth.uid();
  if found then perform public.wo_lock_mirror(c, p_wo); return jsonb_build_object('ok', true, 'released', true); end if;
  return jsonb_build_object('ok', true, 'released', false);
end $$;

-- sign out: releases every lock of the caller's account in that company
create or replace function public.wo_lock_release_mine(p_company text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company); w text; n int := 0;
begin
  for w in delete from public.wo_locks where company = c and user_id = auth.uid() returning wo_id loop
    perform public.wo_lock_mirror(c, w); n := n + 1;
  end loop;
  return jsonb_build_object('ok', true, 'released', n);
end $$;

create or replace function public.wo_lock_list(p_company text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company);
begin
  return jsonb_build_object('locks', coalesce((select jsonb_agg(public.wo_lock_json(l) order by l.acquired_at) from public.wo_locks l where l.company = c and not l.temp), '[]'::jsonb),
                            'server_now', now());
end $$;

-- master only: the lock moves to the master; logged
create or replace function public.wo_lock_unlock(p_company text, p_wo text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company); r public.wo_locks; nm text; em text;
begin
  if not public.is_master() then raise exception 'only the master account can unlock a work order' using errcode = '42501'; end if;
  select coalesce(nullif(btrim(full_name), ''), email), email into nm, em from public.profiles where id = auth.uid();
  select * into r from public.wo_locks where company = c and wo_id = p_wo for update;
  if found and r.user_id <> auth.uid() then
    insert into public.wo_lock_log (company, wo_id, action, by_user, by_name, from_user, from_name, from_since)
    values (c, p_wo, 'unlock', auth.uid(), nm, r.user_id, r.user_name, r.acquired_at);
  end if;
  insert into public.wo_locks as w (company, wo_id, user_id, user_name, user_email, acquired_at, temp)
  values (c, p_wo, auth.uid(), nm, em, now(), false)
  on conflict (company, wo_id) do update set user_id = excluded.user_id, user_name = excluded.user_name, user_email = excluded.user_email,
     acquired_at = case when w.user_id = excluded.user_id and not w.temp then w.acquired_at else now() end, temp = false
  returning * into r;
  perform public.wo_lock_mirror(c, p_wo);
  return jsonb_build_object('ok', true, 'mine', true, 'lock', public.wo_lock_json(r), 'server_now', now());
end $$;

-- the caller's work orders that the master unlocked and that their app has not acknowledged yet
create or replace function public.wo_lock_lost(p_company text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company);
begin
  return coalesce((select jsonb_agg(jsonb_build_object('n', id, 'id', wo_id, 'by', by_name, 'at', at) order by id) from public.wo_lock_log
                   where company = c and from_user = auth.uid() and action = 'unlock' and acked_at is null), '[]'::jsonb);
end $$;

create or replace function public.wo_lock_ack(p_company text, p_n bigint[]) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company); n int;
begin
  update public.wo_lock_log set acked_at = now() where company = c and from_user = auth.uid() and id = any(coalesce(p_n, '{}')) and acked_at is null;
  get diagnostics n = row_count;
  return jsonb_build_object('ok', true, 'acked', n);
end $$;

create or replace function public.wo_lock_log_list(p_company text, p_limit int default 50) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare c text := public.wo_lock_ok(p_company);
begin
  if not public.is_master() then raise exception 'only the master account can see the unlock log' using errcode = '42501'; end if;
  return coalesce((select jsonb_agg(x order by (x->>'n')::bigint desc) from (
    select jsonb_build_object('n', id, 'id', wo_id, 'at', at, 'by', by_name, 'from', from_name, 'from_since', from_since, 'acked', acked_at) x
      from public.wo_lock_log where company = c order by id desc limit greatest(1, least(coalesce(p_limit, 50), 500))) s), '[]'::jsonb);
end $$;

-- server guard: work orders locked by another account (or unlocked away from the writer, not yet acknowledged)
-- keep the server's copy; everything else in the save goes through
create or replace function public.kv_guard_wo_lock() returns trigger
language plpgsql security definer set search_path = public as $$
declare uid uuid := auth.uid(); w text; oe jsonb; ne jsonb; ni bigint; nv jsonb;
begin
  if uid is null then return coalesce(new, old); end if;
  if tg_op = 'DELETE' then
    if old.key = 'db:workorders' and exists (select 1 from public.wo_locks l where l.company = old.company and l.user_id <> uid
                                             and not (l.temp and l.acquired_at < now() - interval '2 minutes')) then
      raise exception 'Blocked: work orders are open by another user' using errcode = '42501';
    end if;
    return old;
  end if;
  if new.key <> 'db:workorders' or tg_op <> 'UPDATE' or jsonb_typeof(old.value) <> 'array' or jsonb_typeof(new.value) <> 'array' then return new; end if;
  nv := new.value;
  for w in
    select l.wo_id from public.wo_locks l where l.company = new.company and l.user_id <> uid and not (l.temp and l.acquired_at < now() - interval '2 minutes')
    union
    select g.wo_id from public.wo_lock_log g where g.company = new.company and g.from_user = uid and g.action = 'unlock' and g.acked_at is null
  loop
    oe := null; ne := null; ni := null;
    select e into oe from jsonb_array_elements(old.value) e where e->>'id' = w limit 1;
    select e, o - 1 into ne, ni from jsonb_array_elements(nv) with ordinality x(e, o) where e->>'id' = w limit 1;
    if oe is not distinct from ne then continue; end if;
    if ne is null then nv := nv || jsonb_build_array(oe);
    elsif oe is null then nv := nv - ni::int;
    else nv := jsonb_set(nv, array[ni::text], oe);
    end if;
  end loop;
  new.value := nv;
  return new;
end $$;
drop trigger if exists kv_guard_wo_lock on public.kv_store;
create trigger kv_guard_wo_lock before update or delete on public.kv_store for each row execute function public.kv_guard_wo_lock();

do $$ declare f text; begin
  foreach f in array array['wo_lock_ok(text)', 'wo_lock_json(public.wo_locks)', 'wo_lock_mirror(text,text)', 'wo_lock_open(text,text)',
     'wo_lock_claim(text,text[])', 'wo_lock_release_temp(text,text[])', 'wo_lock_release(text,text)', 'wo_lock_release_mine(text)',
     'wo_lock_list(text)', 'wo_lock_unlock(text,text)', 'wo_lock_lost(text)', 'wo_lock_ack(text,bigint[])', 'wo_lock_log_list(text,int)',
     'kv_guard_wo_lock()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to service_role';
  end loop;
  foreach f in array array['wo_lock_open(text,text)', 'wo_lock_claim(text,text[])', 'wo_lock_release_temp(text,text[])', 'wo_lock_release(text,text)',
     'wo_lock_release_mine(text)', 'wo_lock_list(text)', 'wo_lock_unlock(text,text)', 'wo_lock_lost(text)', 'wo_lock_ack(text,bigint[])',
     'wo_lock_log_list(text,int)'] loop
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  -- internal helpers: not callable by signed-in users directly
  foreach f in array array['wo_lock_ok(text)', 'wo_lock_json(public.wo_locks)', 'wo_lock_mirror(text,text)', 'kv_guard_wo_lock()'] loop
    execute 'revoke all on function public.' || f || ' from authenticated';
  end loop;
end $$;

commit;
