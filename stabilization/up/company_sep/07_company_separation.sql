-- PCS: every company is separate IN THE DATABASE - production change, owner-approved before running.
-- Rollback: 08_company_separation_rollback.sql. No data row is changed, moved or deleted by this script.
-- Today the rules say "any active account": an account of one company can read and write the rows of every company.
-- After this script an account reaches only the rows of a company it belongs to (it has a user entry there that is
-- not Disabled). The Master account reaches every company, as today. An account that belongs to two companies
-- reaches those two. The shared "_global" rows (company list, user list) stay readable as today; who may change
-- them is already limited by the existing guard.
begin;

-- the companies of the signed-in account, lower case
create or replace function public.tms_my_companies() returns text[]
 language sql stable security definer set search_path = public as $$
  select coalesce(array_agg(distinct lower(btrim(e->>'company'))), '{}')
    from public.profiles p, public.kv_store g, jsonb_array_elements(case when jsonb_typeof(g.value) = 'array' then g.value else '[]'::jsonb end) e
   where p.id = auth.uid() and p.active and g.company = '_global' and g.key = 'users'
     and lower(e->>'email') = lower(p.email) and coalesce(e->>'status', 'Active') <> 'Disabled' and coalesce(btrim(e->>'company'), '') <> ''
$$;
-- may the signed-in account use this company?
create or replace function public.tms_member(co text) returns boolean
 language sql stable security definer set search_path = public as $$
  select auth.uid() is not null and coalesce(btrim(co), '') <> ''
     and (public.is_master() or lower(btrim(co)) = any(public.tms_my_companies()))
$$;
revoke all on function public.tms_my_companies(), public.tms_member(text) from public, anon;
grant execute on function public.tms_my_companies(), public.tms_member(text) to authenticated, service_role;

-- company data (trucks, drivers, work-order lists, invoices, disputes, safety, files lists, settings ...)
drop policy if exists kv_all on public.kv_store;
create policy kv_all on public.kv_store for all to authenticated
  using ((select public.is_active()) and (company = '_global' or (select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])))
  with check ((select public.is_active()) and (company = '_global' or (select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])));

-- work orders
drop policy if exists work_orders_all on public.work_orders;
create policy work_orders_all on public.work_orders for all to authenticated
  using ((select public.is_active()) and ((select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])))
  with check ((select public.is_active()) and ((select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])));

-- edit locks
drop policy if exists lk_read on public.locks;
create policy lk_read on public.locks for select to authenticated
  using ((select public.is_active()) and ((select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])));
drop policy if exists lk_write on public.locks;
create policy lk_write on public.locks for all to authenticated
  using ((select public.is_active()) and ((select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])) and (locked_by = auth.uid() or heartbeat < now() - interval '2 minutes'))
  with check ((select public.is_active()) and ((select public.is_master()) or lower(company) = any((select public.tms_my_companies())::text[])) and locked_by = auth.uid());

-- documents and attachments (the first folder of a file is its company)
drop policy if exists "tms files read" on storage.objects;
create policy "tms files read" on storage.objects for select to authenticated
  using (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]) and public.tms_member((storage.foldername(name))[1]));
drop policy if exists "tms files write" on storage.objects;
create policy "tms files write" on storage.objects for insert to authenticated
  with check (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]) and public.tms_member((storage.foldername(name))[1]));
drop policy if exists "tms files update" on storage.objects;
create policy "tms files update" on storage.objects for update to authenticated
  using (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]) and public.tms_member((storage.foldername(name))[1]))
  with check (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]) and public.tms_member((storage.foldername(name))[1]));
drop policy if exists "tms files delete" on storage.objects;
create policy "tms files delete" on storage.objects for delete to authenticated
  using (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]) and public.tms_member((storage.foldername(name))[1]));

-- work-order locks (all lock functions go through this check) and work-order numbers
create or replace function public.wo_lock_ok(p_company text) returns text
 language plpgsql stable security definer set search_path to 'public' as $function$
begin
  if auth.uid() is null then raise exception 'sign in first' using errcode = '42501'; end if;
  if not (public.is_active() and public.tms_known_company(p_company) and public.tms_member(p_company)) then raise exception 'not allowed for this company' using errcode = '42501'; end if;
  return lower(btrim(p_company));
end $function$;

create or replace function public.tms_next_wo_number(p_company text) returns integer
 language plpgsql security definer set search_path to 'public' as $function$
declare n integer;
begin
  if not (public.is_active() and public.tms_member(p_company)) then raise exception 'not allowed' using errcode = '42501'; end if;
  insert into wo_counters(company, value) values (p_company, 1)
  on conflict (company) do update set value = wo_counters.value + 1 returning value into n;
  return n;
end; $function$;

commit;
