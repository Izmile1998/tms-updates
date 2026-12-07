-- =====================================================================================================================
-- Release C / C2 - atomic server-side work-order lock (session id, server expiry, heartbeat)
-- Target: the isolated test branch "stabilization-test" ONLY. Rollback: C2_rollback.sql. Idempotent. Needs the
-- S1/P1 hotfix (public.tms_known_company; in production since Dec 7, 2026). Any active user may lock work orders of
-- any known company (the owner's dropdown decision), as the records themselves allow. The app does not call these functions yet (wiring the client is a later release).
--
-- Model: one row per (company, work order). The holder is an editing SESSION (one window), not a user, so the same
-- person in two windows does not get two locks. All times are the database server's clock (now()); clients never send
-- times. A lock that is not renewed (heartbeat) expires on its own, so a crashed window cannot keep it.
--   wo_lock_acquire(company, wo_id, session, ttl_s)  -> {ok, mine, holder{user_id,name,session}, expires_at, server_now}
--   wo_lock_heartbeat(company, wo_id, session, ttl_s)-> {ok, expires_at, server_now}   ok=false: the lock is gone/taken
--   wo_lock_release(company, wo_id, session)         -> {ok}                          only the holder's session
--   wo_lock_status(company, wo_id)                   -> {locked, holder, expires_at, server_now}
--   wo_lock_break(company, wo_id)                    -> {ok}  master, or an Admin of that company
-- Acquire is one INSERT ... ON CONFLICT DO UPDATE ... WHERE (expired or same session): concurrent callers are serialized
-- by the row lock, so exactly one wins.
-- =====================================================================================================================
begin;

create table if not exists public.wo_locks (
  company      text        not null,
  wo_id        text        not null,
  session_id   text        not null,
  user_id      uuid        not null,
  user_name    text,
  acquired_at  timestamptz not null default now(),
  heartbeat_at timestamptz not null default now(),
  expires_at   timestamptz not null,
  primary key (company, wo_id),
  constraint wo_locks_session_len check (length(session_id) between 8 and 100),
  constraint wo_locks_wo_len check (length(wo_id) between 1 and 200)
);
alter table public.wo_locks enable row level security;   -- no policies: only the functions below touch it
revoke all on table public.wo_locks from public, anon, authenticated;
grant all on table public.wo_locks to service_role;

create or replace function public.wo_lock_check(p_company text, p_wo text, p_session text) returns void
language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'sign in first' using errcode = '42501'; end if;
  if not (public.is_active() and public.tms_known_company(p_company)) then raise exception 'not allowed for this company' using errcode = '42501'; end if;
  if p_wo is null or length(p_wo) not between 1 and 200 then raise exception 'bad work order id' using errcode = '22023'; end if;
  if p_session is not null and length(p_session) not between 8 and 100 then raise exception 'bad session id' using errcode = '22023'; end if;
end $$;

create or replace function public.wo_lock_holder(l public.wo_locks) returns jsonb
language sql immutable as $$
  select case when l.company is null then null else jsonb_build_object('user_id', l.user_id, 'name', l.user_name, 'session', l.session_id) end
$$;

create or replace function public.wo_lock_acquire(p_company text, p_wo text, p_session text, p_ttl_s int default 90) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare ttl interval := make_interval(secs => greatest(15, least(coalesce(p_ttl_s, 90), 600))); r public.wo_locks; nm text;
begin
  perform public.wo_lock_check(p_company, p_wo, p_session);
  if p_session is null then raise exception 'bad session id' using errcode = '22023'; end if;
  select coalesce(nullif(btrim(full_name), ''), email) into nm from public.profiles where id = auth.uid();
  insert into public.wo_locks as w (company, wo_id, session_id, user_id, user_name, acquired_at, heartbeat_at, expires_at)
  values (lower(btrim(p_company)), p_wo, p_session, auth.uid(), nm, now(), now(), now() + ttl)
  on conflict (company, wo_id) do update
     set session_id = excluded.session_id, user_id = excluded.user_id, user_name = excluded.user_name,
         acquired_at = case when w.session_id = excluded.session_id then w.acquired_at else now() end,
         heartbeat_at = now(), expires_at = now() + ttl
   where w.expires_at <= now() or w.session_id = excluded.session_id
  returning * into r;
  if found then
    return jsonb_build_object('ok', true, 'mine', true, 'holder', public.wo_lock_holder(r), 'expires_at', r.expires_at, 'server_now', now());
  end if;
  select * into r from public.wo_locks where company = lower(btrim(p_company)) and wo_id = p_wo;
  return jsonb_build_object('ok', false, 'mine', false, 'holder', public.wo_lock_holder(r), 'expires_at', r.expires_at, 'server_now', now());
end $$;

create or replace function public.wo_lock_heartbeat(p_company text, p_wo text, p_session text, p_ttl_s int default 90) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare ttl interval := make_interval(secs => greatest(15, least(coalesce(p_ttl_s, 90), 600))); r public.wo_locks;
begin
  perform public.wo_lock_check(p_company, p_wo, p_session);
  -- renew only while this session still holds the row (even if it just expired and nobody took it over)
  update public.wo_locks set heartbeat_at = now(), expires_at = now() + ttl
   where company = lower(btrim(p_company)) and wo_id = p_wo and session_id = p_session
  returning * into r;
  if found then return jsonb_build_object('ok', true, 'expires_at', r.expires_at, 'server_now', now()); end if;
  select * into r from public.wo_locks where company = lower(btrim(p_company)) and wo_id = p_wo;
  return jsonb_build_object('ok', false, 'holder', public.wo_lock_holder(r), 'expires_at', r.expires_at, 'server_now', now());
end $$;

create or replace function public.wo_lock_release(p_company text, p_wo text, p_session text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
begin
  perform public.wo_lock_check(p_company, p_wo, p_session);
  delete from public.wo_locks where company = lower(btrim(p_company)) and wo_id = p_wo and session_id = p_session;
  return jsonb_build_object('ok', found, 'server_now', now());
end $$;

create or replace function public.wo_lock_status(p_company text, p_wo text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare r public.wo_locks;
begin
  perform public.wo_lock_check(p_company, p_wo, null);
  select * into r from public.wo_locks where company = lower(btrim(p_company)) and wo_id = p_wo;
  return jsonb_build_object('locked', found and r.expires_at > now(), 'holder', case when found and r.expires_at > now() then public.wo_lock_holder(r) end,
                            'expires_at', r.expires_at, 'server_now', now());
end $$;

create or replace function public.wo_lock_break(p_company text, p_wo text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare adm boolean;
begin
  perform public.wo_lock_check(p_company, p_wo, null);
  select public.is_master() or exists(
    select 1 from public.profiles p, public.kv_store g,
           jsonb_array_elements(case when jsonb_typeof(g.value) = 'array' then g.value else '[]'::jsonb end) e
     where p.id = auth.uid() and g.company = '_global' and g.key = 'users' and jsonb_typeof(e) = 'object'
       and lower(e->>'email') = lower(p.email) and e->>'role' = 'Admin' and coalesce(e->>'status', 'Active') <> 'Disabled'
       and lower(btrim(e->>'company')) = lower(btrim(p_company))) into adm;
  if not adm then raise exception 'only the master account or an Admin of this company can break a lock' using errcode = '42501'; end if;
  delete from public.wo_locks where company = lower(btrim(p_company)) and wo_id = p_wo;
  return jsonb_build_object('ok', found, 'server_now', now());
end $$;

do $$ declare f text; begin
  foreach f in array array['wo_lock_check(text,text,text)', 'wo_lock_holder(public.wo_locks)', 'wo_lock_acquire(text,text,text,int)',
                           'wo_lock_heartbeat(text,text,text,int)', 'wo_lock_release(text,text,text)', 'wo_lock_status(text,text)', 'wo_lock_break(text,text)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to service_role';
  end loop;
  foreach f in array array['wo_lock_acquire(text,text,text,int)', 'wo_lock_heartbeat(text,text,text,int)', 'wo_lock_release(text,text,text)',
                           'wo_lock_status(text,text)', 'wo_lock_break(text,text)'] loop
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  -- internal helpers: not callable by signed-in users directly
  execute 'revoke all on function public.wo_lock_check(text,text,text) from authenticated';
  execute 'revoke all on function public.wo_lock_holder(public.wo_locks) from authenticated';
end $$;

commit;
