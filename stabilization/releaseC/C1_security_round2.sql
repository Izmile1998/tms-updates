-- =====================================================================================================================
-- Release C / C1 - server security round 2 (review item S-11)
-- Target: the isolated test branch "stabilization-test" ONLY until the owner says otherwise. Not for production as is:
--         run PRECHECK_readonly.sql on production first (existing data that these rules would reject).
-- Rollback: C1_rollback.sql (restores every definition below exactly as it was on Dec 7, 2026).
-- Idempotent: safe to run twice.
--
-- Contents: stricter validation of the shared user list (U1/U2/U5), unique profile emails that follow the sign-in email
-- (P1), company-scoped file storage with a 50 MB upload limit (S1), reduced table privileges (G1: TRUNCATE, TRIGGER,
-- REFERENCES and MAINTAIN revoked from anon and authenticated; authenticated keeps select/insert/update/delete, which
-- row-level security controls; anon loses all table privileges). Daily Expenses functions are not changed (D1).
-- The analysis and the before/after tests are kept outside this repository.
-- =====================================================================================================================
begin;

-- ---------- helpers: the companies this signed-in user may use (master: all) ----------
create or replace function public.my_companies() returns text[]
language sql stable security definer set search_path = public as $$
  select coalesce(array_agg(distinct lower(btrim(e->>'company'))), '{}')
    from public.profiles p, public.kv_store g,
         jsonb_array_elements(case when jsonb_typeof(g.value) = 'array' then g.value else '[]'::jsonb end) e
   where p.id = auth.uid() and p.active and g.company = '_global' and g.key = 'users'
     and jsonb_typeof(e) = 'object' and lower(e->>'email') = lower(p.email)
     and coalesce(e->>'status', 'Active') <> 'Disabled'
$$;
create or replace function public.can_company(p_company text) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_master() or (public.is_active() and lower(btrim(coalesce(p_company, ''))) = any(public.my_companies()))
$$;
revoke all on function public.my_companies() from public, anon;
revoke all on function public.can_company(text) from public, anon;
grant execute on function public.my_companies() to authenticated, service_role;
grant execute on function public.can_company(text) to authenticated, service_role;

-- ---------- U2: what a valid user list looks like (null = valid, else the reason) ----------
create or replace function public.kv_users_problem(v jsonb) returns text
language plpgsql immutable set search_path = public as $$
declare e jsonb; i int := 0; seen_k text[] := '{}'; seen_m text[] := '{}'; k text; m text;
begin
  if v is null or jsonb_typeof(v) <> 'array' then return 'the user list must be a list'; end if;
  for e in select x from jsonb_array_elements(v) x loop
    i := i + 1;
    if jsonb_typeof(e) <> 'object' then return format('entry %s is not a user record', i); end if;
    if coalesce(btrim(e->>'company'), '') = '' then return format('entry %s has no company', i); end if;
    if coalesce(btrim(e->>'username'), '') = '' then return format('entry %s has no user name', i); end if;
    if coalesce(e->>'email', '') !~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' then
      return format('entry %s (%s) has no valid email', i, e->>'username'); end if;
    if coalesce(e->>'role', '') not in ('Master', 'Admin', 'Standard') then
      return format('entry %s (%s) has an unknown role "%s" (Master, Admin or Standard)', i, e->>'username', coalesce(e->>'role', '')); end if;
    if e ? 'status' and coalesce(e->>'status', '') not in ('Active', 'Disabled') then
      return format('entry %s (%s) has an unknown status "%s" (Active or Disabled)', i, e->>'username', coalesce(e->>'status', '')); end if;
    k := lower(btrim(e->>'company')) || '|' || lower(btrim(e->>'username'));
    if k = any(seen_k) then return format('user "%s" appears twice in company %s', e->>'username', e->>'company'); end if;
    m := lower(btrim(e->>'company')) || '|' || lower(btrim(e->>'email'));
    if m = any(seen_m) then return format('email %s is used twice in company %s', e->>'email', e->>'company'); end if;
    seen_k := seen_k || k; seen_m := seen_m || m;
  end loop;
  return null;
end $$;
revoke all on function public.kv_users_problem(jsonb) from public, anon;
grant execute on function public.kv_users_problem(jsonb) to authenticated, service_role;

-- ---------- U1 / U2 / U5: kv_guard_global (same as before, plus the three marked checks) ----------
create or replace function public.kv_guard_global() returns trigger
language plpgsql security definer set search_path = public as $function$
declare
  uid uuid := auth.uid(); me text; adm text[]; o jsonb; n jsonb; k text; oe jsonb; ne jsonb; f text; prob text;
  self_ok constant text[] := array['lastLogin','name','email'];
begin
  if tg_op = 'DELETE' then
    if old.company <> '_global' then return old; end if;
  elsif new.company <> '_global' and (tg_op = 'INSERT' or old.company <> '_global') then
    return new;
  end if;
  -- [C1-U1/U2] every saved user list must be valid, whoever saves it (signed-in users, the master account included)
  if tg_op <> 'DELETE' and new.key = 'users' and uid is not null then
    prob := public.kv_users_problem(new.value);
    if prob is not null then raise exception 'User list not saved: %', prob using errcode = '22023'; end if;
  end if;
  if uid is null or public.is_master() then return coalesce(new, old); end if;
  if tg_op <> 'UPDATE' or old.key <> new.key or old.company <> new.company then
    raise exception 'Only the master account can add or remove shared settings (%)', coalesce(new.key, old.key) using errcode = '42501';
  end if;
  select lower(email) into me from public.profiles where id = uid;
  select coalesce(array_agg(distinct lower(e->>'company')), '{}') into adm
    from public.kv_store g, jsonb_array_elements(case when jsonb_typeof(g.value)='array' then g.value else '[]'::jsonb end) e
   where g.company = '_global' and g.key = 'users' and lower(e->>'email') = me and e->>'role' = 'Admin' and coalesce(e->>'status','Active') <> 'Disabled';
  if new.key = 'users' then
    o := case when jsonb_typeof(old.value)='array' then old.value else '[]'::jsonb end;
    n := case when jsonb_typeof(new.value)='array' then new.value else '[]'::jsonb end;
    for k in
      select distinct x from (
        select lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) x from jsonb_array_elements(o) e
        union select lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) from jsonb_array_elements(n) e) s
    loop
      -- [C1-U1] a key that appears more than once (only possible in an older, unchecked list) is never "unchanged"
      if (select count(*) from jsonb_array_elements(n) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k) > 1 then
        raise exception 'User list not saved: user % appears twice', k using errcode = '22023';
      end if;
      select e into oe from jsonb_array_elements(o) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k limit 1;
      select e into ne from jsonb_array_elements(n) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k limit 1;
      if oe is not distinct from ne then continue; end if;
      if lower(coalesce(oe->>'company', ne->>'company')) = any(adm)
         and lower(coalesce(ne->>'company', oe->>'company')) = any(adm)
         and coalesce(oe->>'role','') <> 'Master' and coalesce(ne->>'role','') <> 'Master' then continue; end if;
      if oe is not null and ne is not null and lower(coalesce(oe->>'email', ne->>'email', '')) = me then
        for f in select x from (select jsonb_object_keys(oe) x union select jsonb_object_keys(ne)) z loop
          if (oe->f) is distinct from (ne->f) and not (f = any(self_ok)) then
            raise exception 'You can only change your own sign-in details on the user list (field %)', f using errcode = '42501';
          end if;
        end loop;
        -- [C1-U5] the email of your own entry may only become your own sign-in email
        if lower(coalesce(ne->>'email', '')) <> me then
          raise exception 'You can only change your own sign-in details on the user list (email must stay %)', me using errcode = '42501';
        end if;
        continue;
      end if;
      raise exception 'Only the master account or a company Admin can change user accounts' using errcode = '42501';
    end loop;
    return new;
  elsif new.key = 'companies' then
    for k in select x from (select jsonb_object_keys(coalesce(old.value,'{}'::jsonb)) x union select jsonb_object_keys(coalesce(new.value,'{}'::jsonb))) z loop
      if (old.value->k) is distinct from (new.value->k) and not (lower(k) = any(adm)) then
        raise exception 'Only the master account or that company''s Admin can change a company profile' using errcode = '42501';
      end if;
    end loop;
    return new;
  end if;
  raise exception 'Only the master account can change shared setting %', new.key using errcode = '42501';
end $function$;

-- ---------- P1: one profile per email; the profile email follows the sign-in email ----------
create unique index if not exists profiles_email_lower_uniq on public.profiles (lower(email)) where email is not null;
create or replace function public.handle_user_email_change() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.email is distinct from old.email then update public.profiles set email = new.email where id = new.id; end if;
  return new;
end $$;
revoke all on function public.handle_user_email_change() from public, anon, authenticated;
drop trigger if exists on_auth_user_email_changed on auth.users;
create trigger on_auth_user_email_changed after update of email on auth.users
  for each row execute function public.handle_user_email_change();

-- ---------- S1: files only for the companies you are listed in (folder name = company) ----------
drop policy if exists "tms files read" on storage.objects;
drop policy if exists "tms files write" on storage.objects;
drop policy if exists "tms files update" on storage.objects;
drop policy if exists "tms files delete" on storage.objects;
create policy "tms files read" on storage.objects for select to authenticated
  using (bucket_id = 'tms-files' and public.can_company((storage.foldername(name))[1]));
create policy "tms files write" on storage.objects for insert to authenticated
  with check (bucket_id = 'tms-files' and public.can_company((storage.foldername(name))[1]));
create policy "tms files update" on storage.objects for update to authenticated
  using (bucket_id = 'tms-files' and public.can_company((storage.foldername(name))[1]))
  with check (bucket_id = 'tms-files' and public.can_company((storage.foldername(name))[1]));
create policy "tms files delete" on storage.objects for delete to authenticated
  using (bucket_id = 'tms-files' and public.can_company((storage.foldername(name))[1]));
update storage.buckets set file_size_limit = 52428800 where id = 'tms-files';

-- ---------- G1: table privileges ----------
revoke truncate, trigger, references, maintain on all tables in schema public from anon, authenticated;
revoke all on all tables in schema public from anon;

-- ---------- D1: Daily Expenses, compatible input limits ----------
create or replace function public.daily_expenses_get(p_id text) returns json
language sql security definer set search_path = public as $function$
  select row_to_json(n) from (select text, rate, ts from daily_expenses_note
   where id = p_id and length(p_id) between 16 and 256) n;
$function$;
create or replace function public.daily_expenses_save(p_id text, p_text text, p_rate numeric, p_ts bigint, p_base bigint) returns json
language plpgsql security definer set search_path = public as $function$
declare cur bigint;
begin
  if length(p_id) < 16 then raise exception 'sync code too short'; end if;
  if length(p_id) > 256 then raise exception 'sync code too long'; end if;
  if length(coalesce(p_text, '')) > 2000000 then raise exception 'note too long'; end if;
  if p_rate is null or p_rate < 0 or p_rate > 1000000000 then raise exception 'rate out of range'; end if;
  select ts into cur from daily_expenses_note where id = p_id for update;
  if not found then
    insert into daily_expenses_note (id, text, rate, ts) values (p_id, p_text, p_rate, p_ts);
    return json_build_object('ok', true, 'ts', p_ts);
  end if;
  if cur <> p_base then
    return json_build_object('ok', false, 'note',
      (select row_to_json(n) from (select text, rate, ts from daily_expenses_note where id = p_id) n));
  end if;
  update daily_expenses_note set text = p_text, rate = p_rate, ts = p_ts, updated_at = now() where id = p_id;
  return json_build_object('ok', true, 'ts', p_ts);
end;
$function$;

commit;
