-- =====================================================================================================================
-- Release C / C1 rollback - restores the state of Dec 7, 2026 (read from the test branch before C1 was applied):
-- original kv_guard_global, storage policies, table privileges, bucket limit and Daily Expenses functions; removes the
-- helpers, the unique email index and the email-sync trigger that C1 added. Idempotent.
-- =====================================================================================================================
begin;

-- kv_guard_global as it was
create or replace function public.kv_guard_global() returns trigger
language plpgsql security definer set search_path = public as $function$
declare
  uid uuid := auth.uid(); me text; adm text[]; o jsonb; n jsonb; k text; oe jsonb; ne jsonb; f text;
  self_ok constant text[] := array['lastLogin','name','email'];
begin
  if tg_op = 'DELETE' then
    if old.company <> '_global' then return old; end if;
  elsif new.company <> '_global' and (tg_op = 'INSERT' or old.company <> '_global') then
    return new;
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

-- profiles: email index and email-sync trigger removed
drop trigger if exists on_auth_user_email_changed on auth.users;
drop function if exists public.handle_user_email_change();
drop index if exists public.profiles_email_lower_uniq;

-- storage policies as they were
drop policy if exists "tms files read" on storage.objects;
drop policy if exists "tms files write" on storage.objects;
drop policy if exists "tms files update" on storage.objects;
drop policy if exists "tms files delete" on storage.objects;
create policy "tms files read" on storage.objects for select to authenticated
  using ((bucket_id = 'tms-files'::text) and (select public.is_active() as is_active));
create policy "tms files write" on storage.objects for insert to authenticated
  with check ((bucket_id = 'tms-files'::text) and (select public.is_active() as is_active));
create policy "tms files update" on storage.objects for update to authenticated
  using ((bucket_id = 'tms-files'::text) and (select public.is_active() as is_active));
create policy "tms files delete" on storage.objects for delete to authenticated
  using ((bucket_id = 'tms-files'::text) and (select public.is_active() as is_active));
update storage.buckets set file_size_limit = null where id = 'tms-files';

-- table privileges as they were
grant select, insert, update, delete, truncate, references, trigger, maintain
  on public.kv_store, public.kv_backups, public.locks, public.profiles, public.wo_counters, public.wo_status_autofix_log, public.work_orders
  to anon, authenticated;
grant truncate, references, trigger, maintain on public.daily_expenses_note to anon, authenticated;

-- Daily Expenses as they were
create or replace function public.daily_expenses_get(p_id text) returns json
language sql security definer set search_path = public as $function$
  select row_to_json(n) from (select text, rate, ts from daily_expenses_note where id = p_id) n;
$function$;
create or replace function public.daily_expenses_save(p_id text, p_text text, p_rate numeric, p_ts bigint, p_base bigint) returns json
language plpgsql security definer set search_path = public as $function$
declare cur bigint;
begin
  if length(p_id) < 16 then
    raise exception 'sync code too short';
  end if;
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

-- helpers removed
drop function if exists public.kv_users_problem(jsonb);
drop function if exists public.can_company(text);
drop function if exists public.my_companies();

commit;
