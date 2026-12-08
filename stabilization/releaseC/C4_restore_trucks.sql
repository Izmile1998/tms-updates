-- Release C / C4 restore: puts the truck data back as it was in the C4 copy (only if the truck merge itself has to be
-- undone; a normal rollback to the 1.0.962 app does NOT need this - 962 works with the merged truck).
-- Work orders are NOT restored here (they keep every change made since); only their unit name is set back for the
-- work orders whose unit was renamed by the merge (to "<number> Sub", e.g. 273006 Sub, 489872 Sub). Everything else changed since the copy, in the keys below, is lost.
begin;
update public.kv_store k set value = b.value, updated_at = now(), updated_by = auth.uid()
  from public.kv_backup_969 b
  where b.company = k.company and b.key = k.key
    and k.key in ('trucks','db:fleet','db:fleetOff','db:fleetSheetOut','db:fleetDeleted','db:pti','db:truckLast','db:sheetSync','db:ownSnap','db:truckAlias',
                  'db:fleetHidden','db:truckMergeOK');
update public.kv_store k set value = (
    select jsonb_agg(case when o.w is not null and (w.value->>'unit') ~ ' Sub$' and (w.value->>'unit') is distinct from (o.w->>'unit') then jsonb_set(jsonb_set(w.value, '{unit}', o.w->'unit'), '{truck}', coalesce(o.w->'truck', o.w->'unit')) else w.value end order by w.ord)
    from jsonb_array_elements(k.value) with ordinality w(value, ord)
    left join lateral (select x.value as w from public.kv_backup_969 b, jsonb_array_elements(b.value) x
                       where b.company = k.company and b.key = 'db:workorders' and x.value->>'id' = w.value->>'id' limit 1) o on true),
  updated_at = now()
  where k.key = 'db:workorders' and jsonb_typeof(k.value) = 'array';
commit;
