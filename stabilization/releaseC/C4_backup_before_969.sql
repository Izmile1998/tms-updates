-- Release C / C4: copy of the data 1.0.969 changes (truck records and what refers to them, work orders), taken right
-- before publishing. Read by C4_restore.sql only. Writes nothing in kv_store. Safe to run more than once (keeps the first copy).
begin;
create table if not exists public.kv_backup_969 as
  select company, key, value, updated_at, updated_by, now() as backed_up_at
  from public.kv_store where false;
alter table public.kv_backup_969 enable row level security;           -- no policies: not readable by the app
insert into public.kv_backup_969 (company, key, value, updated_at, updated_by, backed_up_at)
  select k.company, k.key, k.value, k.updated_at, k.updated_by, now()
  from public.kv_store k
  where k.key in ('trucks','db:fleet','db:fleetOff','db:fleetSheetOut','db:fleetDeleted','db:fleetHidden','db:pti',
                  'db:truckLast','db:sheetSync','db:ownSnap','db:workorders','db:truckAlias','db:truckMergeOK')
    and not exists (select 1 from public.kv_backup_969 b where b.company = k.company and b.key = k.key);
select company, count(*) as keys_copied, min(backed_up_at) as at from public.kv_backup_969 group by company;
commit;
