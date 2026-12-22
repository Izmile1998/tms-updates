-- PCS: rollback of 07_company_separation.sql - puts the rules back exactly as they were. No data row is touched.
begin;
drop policy if exists kv_all on public.kv_store;
create policy kv_all on public.kv_store for all to authenticated using ((select public.is_active())) with check ((select public.is_active()));
drop policy if exists work_orders_all on public.work_orders;
create policy work_orders_all on public.work_orders for all to authenticated using ((select public.is_active())) with check ((select public.is_active()));
drop policy if exists lk_read on public.locks;
create policy lk_read on public.locks for select to authenticated using ((select public.is_active()));
drop policy if exists lk_write on public.locks;
create policy lk_write on public.locks for all to authenticated
  using ((select public.is_active()) and (locked_by = auth.uid() or heartbeat < now() - interval '2 minutes'))
  with check ((select public.is_active()) and locked_by = auth.uid());
drop policy if exists "tms files read" on storage.objects;
create policy "tms files read" on storage.objects for select to authenticated
  using (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]));
drop policy if exists "tms files write" on storage.objects;
create policy "tms files write" on storage.objects for insert to authenticated
  with check (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]));
drop policy if exists "tms files update" on storage.objects;
create policy "tms files update" on storage.objects for update to authenticated
  using (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]))
  with check (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]));
drop policy if exists "tms files delete" on storage.objects;
create policy "tms files delete" on storage.objects for delete to authenticated
  using (bucket_id = 'tms-files' and (select public.is_active()) and public.tms_known_company((storage.foldername(name))[1]));
create or replace function public.wo_lock_ok(p_company text) returns text
 language plpgsql stable security definer set search_path to 'public' as $function$
begin
  if auth.uid() is null then raise exception 'sign in first' using errcode = '42501'; end if;
  if not (public.is_active() and public.tms_known_company(p_company)) then raise exception 'not allowed for this company' using errcode = '42501'; end if;
  return lower(btrim(p_company));
end $function$;
create or replace function public.tms_next_wo_number(p_company text) returns integer
 language plpgsql security definer set search_path to 'public' as $function$
declare n integer;
begin
  if not public.is_active() then raise exception 'not allowed' using errcode = '42501'; end if;
  insert into wo_counters(company, value) values (p_company, 1)
  on conflict (company) do update set value = wo_counters.value + 1 returning value into n;
  return n;
end; $function$;
drop function if exists public.tms_member(text);
drop function if exists public.tms_my_companies();
commit;
