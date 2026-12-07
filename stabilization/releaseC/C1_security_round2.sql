-- =====================================================================================================================
-- Release C / C1 - server security round 2 (review item S-11)
-- Target: the isolated test branch "stabilization-test" ONLY until the owner says otherwise. Not for production as is:
--         run PRECHECK_readonly.sql on production first (existing data that these rules would reject).
-- Rollback: C1_rollback.sql (restores the state before C1; never reverts the U5 or S1/P1 hotfixes).
-- Idempotent: safe to run twice.
--
-- Contents: stricter validation of the shared user list (U1/U2/U5), a 50 MB upload limit for tms-files (S1b), reduced
-- table privileges (G1: TRUNCATE, TRIGGER,
-- REFERENCES and MAINTAIN revoked from anon and authenticated; authenticated keeps select/insert/update/delete, which
-- row-level security controls; anon loses all table privileges). Daily Expenses functions are not changed (D1).
-- The analysis and the before/after tests are kept outside this repository.
-- =====================================================================================================================
-- Requires: the U5 hotfix and the S1/P1 hotfix (version 2) already applied (both in production since Dec 7, 2026).
-- C1 no longer contains S1 or P1: profiles and file rules are the hotfix's (every active user, known company folders).
begin;

-- ---------- U2: what a valid user list looks like (null = valid, else the reason) ----------
-- p_prev = the list as it was before this save. A user name or an email that appears more than once in a company is
-- refused only if the save ADDS a copy (more copies than before); copies that already existed are allowed (owner's
-- decision of Dec 7, 2026: same approach as the U5 hotfix), so lists that already contain them can still be saved.
create or replace function public.kv_users_problem(v jsonb, p_prev jsonb default null) returns text
language plpgsql immutable set search_path = public as $$
declare e jsonb; i int := 0; d text; prev jsonb := case when jsonb_typeof(p_prev) = 'array' then p_prev else '[]'::jsonb end;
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
  end loop;
  -- a NEW second (or further) copy of a user name in a company
  select a.k into d from (select lower(btrim(x->>'company')) || '|' || lower(btrim(x->>'username')) k, count(*) c from jsonb_array_elements(v) x group by 1) a
   where a.c > greatest(1, (select count(*) from jsonb_array_elements(prev) p
                             where jsonb_typeof(p) = 'object' and lower(btrim(p->>'company')) || '|' || lower(btrim(p->>'username')) = a.k)) limit 1;
  if d is not null then return format('user "%s" would appear twice in company %s', split_part(d, '|', 2), split_part(d, '|', 1)); end if;
  -- a NEW second (or further) copy of an email in a company
  select a.k into d from (select lower(btrim(x->>'company')) || '|' || lower(btrim(x->>'email')) k, count(*) c from jsonb_array_elements(v) x group by 1) a
   where a.c > greatest(1, (select count(*) from jsonb_array_elements(prev) p
                             where jsonb_typeof(p) = 'object' and lower(btrim(p->>'company')) || '|' || lower(btrim(p->>'email')) = a.k)) limit 1;
  if d is not null then return format('email %s would be used twice in company %s', split_part(d, '|', 2), split_part(d, '|', 1)); end if;
  return null;
end $$;
revoke all on function public.kv_users_problem(jsonb, jsonb) from public, anon;
grant execute on function public.kv_users_problem(jsonb, jsonb) to authenticated, service_role;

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
    prob := public.kv_users_problem(new.value, case when tg_op = 'UPDATE' then old.value end);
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
      -- [C1-U1] no NEW second entry with the same company + user name (existing copies are allowed, as in the U5 hotfix)
      if (select count(*) from jsonb_array_elements(n) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k)
         > greatest(1, (select count(*) from jsonb_array_elements(o) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k)) then
        raise exception 'User list not saved: user % appears twice', k using errcode = '22023';
      end if;
      select e into oe from jsonb_array_elements(o) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k limit 1;
      select e into ne from jsonb_array_elements(n) e where lower(coalesce(e->>'company',''))||'|'||lower(coalesce(e->>'username','')) = k limit 1;
      if oe is not distinct from ne then continue; end if;
      if lower(coalesce(oe->>'company', ne->>'company')) = any(adm)
         and lower(coalesce(ne->>'company', oe->>'company')) = any(adm)
         and coalesce(oe->>'role','') <> 'Master' and coalesce(ne->>'role','') <> 'Master' then continue; end if;
      if oe is not null and ne is not null and lower(coalesce(oe->>'email', '')) = me then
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

-- ---------- S1b: upload size limit (the file rules themselves are the S1/P1 hotfix, in production since Dec 7) ----------
update storage.buckets set file_size_limit = 52428800 where id = 'tms-files';

-- ---------- G1: table privileges ----------
-- authenticated: only these four (select/insert/update/delete stay; row-level security controls them)
revoke truncate, trigger, references, maintain on all tables in schema public from authenticated;
-- anon: nothing is used before sign-in
revoke all on all tables in schema public from anon;

commit;
