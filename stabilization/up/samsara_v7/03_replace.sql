-- PCS Fuel: "Replace file miles" (Master's deliberate action) and its undo - production change, owner-approved before running.
-- Adds two functions. Changes no data when applied. Rollback: 04_replace_rollback.sql.
-- Both functions can be run by the server role only (the samsara-mileage function, after it has checked: signed in, active,
-- Master, edit rights on this company's Fuel). They touch nothing but: the Fuel day-record lists (fuel:mdy<Monday>),
-- the Fuel import history (fuel:fbatches: one row added, or one row marked undone) and the Fuel log (fuel:flog: one row added).
begin;

-- 1) Replace. pairs = [{ "retire": "<id of the file day record>" or null, "put": { automatic day record } }, ...]
--    retire given : that file record is marked void (kept, with who / when / which action) and the automatic record takes its place.
--                   If the file record is not there any more (or is already void), nothing is written for that truck-day.
--    retire null  : same rule as the daily run - written only when the truck-day has no record from a file.
create or replace function public.fuel_file_miles_replace(co text, pairs jsonb, batch jsonb, logrow jsonb) returns jsonb
 language plpgsql security definer set search_path = public as $$
declare k text; cur jsonb; nxt jsonb; pr jsonb; r jsonb; f jsonb; old jsonb; i int; j int;
        replaced int := 0; wrote int := 0; skipped int := 0; fm numeric := 0; sm numeric := 0; bid text; who text; at text; b2 jsonb; l2 jsonb;
begin
  if co is null or co !~ '^[a-z0-9_-]{1,40}$' then raise exception 'company'; end if;
  if jsonb_typeof(coalesce(pairs, 'null'::jsonb)) <> 'array' or jsonb_array_length(pairs) = 0 or jsonb_array_length(pairs) > 5000 then raise exception 'pairs'; end if;
  bid := batch->>'id'; who := batch->>'by'; at := batch->>'at';
  if bid is null or bid !~ '^A[a-z0-9]{6,40}$' or coalesce(who, '') = '' or coalesce(at, '') = '' or batch->>'source' is distinct from 'Samsara auto'
     or batch->>'kind' is distinct from 'miles' or (batch->'replace') is distinct from 'true'::jsonb then raise exception 'batch'; end if;
  if exists (select 1 from jsonb_array_elements(pairs) p where p->'put'->>'provider' is distinct from 'Samsara auto' or p->'put'->>'id' is null or p->'put'->>'id' not like 'MA|%'
               or (p->'put'->>'day') is distinct from '1' or (p->'put'->>'date') !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' or jsonb_typeof(p->'put'->'miles') is distinct from 'number'
               or (p->'put'->>'miles')::numeric < 0 or p->'put'->'void' is not null) then raise exception 'record'; end if;
  for k in select distinct 'fuel:mdy' || (date_trunc('week', (p->'put'->>'date')::date))::date::text from jsonb_array_elements(pairs) p order by 1 loop
    insert into kv_store(company, key, value) values (co, k, '[]'::jsonb) on conflict (company, key) do nothing;
    select case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end into cur from kv_store where company = co and key = k for update;
    nxt := cur;
    for pr in select p from jsonb_array_elements(pairs) p where 'fuel:mdy' || (date_trunc('week', (p->'put'->>'date')::date))::date::text = k loop
      r := pr->'put' || jsonb_build_object('batch', bid, 'batchName', 'Samsara auto', 'by', who, 'at', at);
      if pr->>'retire' is not null then
        select x, (ord - 1)::int into f, j from jsonb_array_elements(nxt) with ordinality t(x, ord)
         where x->>'id' = pr->>'retire' and x->>'date' = r->>'date' and (x->>'day') = '1' and x->>'provider' is distinct from 'Samsara auto'
           and (x->'void' is null or x->'void' in ('null'::jsonb, 'false'::jsonb)) limit 1;
        if not found then skipped := skipped + 1; continue; end if;                     -- no longer a file day: leave everything as it is
        select x, (ord - 1)::int into old, i from jsonb_array_elements(nxt) with ordinality t(x, ord) where x->>'id' = r->>'id' limit 1;
        if found and old->>'provider' is distinct from 'Samsara auto' then skipped := skipped + 1; continue; end if;
        nxt := jsonb_set(nxt, array[j::text], f || jsonb_build_object('void', jsonb_build_object('by', who, 'at', at, 'reason', 'Replaced with Samsara odometer miles', 'batch', bid, 'auto', r->>'id')));
        if found then nxt := jsonb_set(nxt, array[i::text], r); else nxt := nxt || jsonb_build_array(r); end if;
        replaced := replaced + 1; fm := fm + coalesce((f->>'miles')::numeric, 0); sm := sm + (r->>'miles')::numeric;
      else
        if exists (select 1 from jsonb_array_elements(nxt) x where x->>'date' = r->>'date' and upper(btrim(x->>'unitRaw')) = upper(btrim(r->>'unitRaw'))
                    and x->>'provider' is distinct from 'Samsara auto' and (x->'void' is null or x->'void' in ('null'::jsonb, 'false'::jsonb))) then
          skipped := skipped + 1; continue;
        end if;
        select x, (ord - 1)::int into old, i from jsonb_array_elements(nxt) with ordinality t(x, ord) where x->>'id' = r->>'id' limit 1;
        if not found then nxt := nxt || jsonb_build_array(r); wrote := wrote + 1;
        elsif old->>'provider' is distinct from 'Samsara auto' then skipped := skipped + 1;
        else nxt := jsonb_set(nxt, array[i::text], r); wrote := wrote + 1; end if;
      end if;
    end loop;
    if nxt is distinct from cur then update kv_store set value = nxt, updated_at = now(), updated_by = null where company = co and key = k; end if;
  end loop;
  if replaced + wrote > 0 then
    b2 := batch || jsonb_build_object('counts', coalesce(batch->'counts', '{}'::jsonb) || jsonb_build_object('new', replaced + wrote, 'replaced', replaced),
                                      'totals', coalesce(batch->'totals', '{}'::jsonb) || jsonb_build_object('fileMiles', round(fm, 1), 'samsaraMiles', round(sm, 1)));
    insert into kv_store(company, key, value) values (co, 'fuel:fbatches', '[]'::jsonb) on conflict (company, key) do nothing;
    update kv_store set value = (case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) || jsonb_build_array(b2), updated_at = now(), updated_by = null
     where company = co and key = 'fuel:fbatches' and not exists (select 1 from jsonb_array_elements(case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) b where b->>'id' = bid);
    if logrow is not null then
      l2 := logrow || jsonb_build_object('replaced', replaced, 'added', wrote, 'fileMiles', round(fm, 1), 'samsaraMiles', round(sm, 1), 'by', who, 'at', at);
      insert into kv_store(company, key, value) values (co, 'fuel:flog', '[]'::jsonb) on conflict (company, key) do nothing;
      update kv_store set value = (case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) || jsonb_build_array(l2), updated_at = now(), updated_by = null
       where company = co and key = 'fuel:flog';
    end if;
  end if;
  return jsonb_build_object('replaced', replaced, 'wrote', wrote, 'skipped', skipped, 'fileMiles', round(fm, 1), 'samsaraMiles', round(sm, 1));
end $$;
revoke all on function public.fuel_file_miles_replace(text, jsonb, jsonb, jsonb) from public, anon, authenticated;
grant execute on function public.fuel_file_miles_replace(text, jsonb, jsonb, jsonb) to service_role;

-- 2) Undo of one replacement. Every file day that the replacement retired comes back exactly as it was (only its void mark is
--    removed) and the automatic record that took its place is marked void. A truck-day for which a newer file was uploaded
--    in the meantime is left alone (the newer file stays in charge). Days the replacement only added are marked void too.
create or replace function public.fuel_file_miles_restore(co text, batch_id text, who text, at text, reason text, logrow jsonb) returns jsonb
 language plpgsql security definer set search_path = public as $$
declare k text; cur jsonb; nxt jsonb; x jsonb; a jsonb; i int; j int; b jsonb; restored int := 0; superseded int := 0; removed int := 0; fm numeric := 0; sm numeric := 0; v jsonb; l2 jsonb;
begin
  if co is null or co !~ '^[a-z0-9_-]{1,40}$' then raise exception 'company'; end if;
  if batch_id is null or batch_id !~ '^A[a-z0-9]{6,40}$' or coalesce(who, '') = '' or coalesce(at, '') = '' then raise exception 'batch'; end if;
  select e into b from kv_store s, jsonb_array_elements(case when jsonb_typeof(s.value) = 'array' then s.value else '[]'::jsonb end) e
   where s.company = co and s.key = 'fuel:fbatches' and e->>'id' = batch_id for update of s;
  if b is null or (b->'replace') is distinct from 'true'::jsonb then return jsonb_build_object('ok', false, 'why', 'This replacement was not found.'); end if;
  if b->'undone' is not null and b->'undone' not in ('null'::jsonb, 'false'::jsonb) then return jsonb_build_object('ok', false, 'why', 'This replacement is already undone.'); end if;
  v := jsonb_build_object('by', who, 'at', at, 'reason', coalesce(nullif(reason, ''), 'Undo'), 'batch', batch_id);
  for k in select s.key from kv_store s where s.company = co and s.key ~ '^fuel:mdy[0-9]{4}-[0-9]{2}-[0-9]{2}$' and jsonb_typeof(s.value) = 'array'
            and exists (select 1 from jsonb_array_elements(s.value) e where e->'void'->>'batch' = batch_id or e->>'batch' = batch_id) order by 1 loop
    select value into cur from kv_store where company = co and key = k for update;
    nxt := cur;
    for x, j in select e, (ord - 1)::int from jsonb_array_elements(cur) with ordinality t(e, ord) loop
      if x->'void'->>'batch' = batch_id and x->'void'->>'auto' is not null and x->>'provider' is distinct from 'Samsara auto' then
        -- a newer file figure for the same truck and day stays in charge
        if exists (select 1 from jsonb_array_elements(nxt) y where y->>'id' <> x->>'id' and y->>'date' = x->>'date' and upper(btrim(y->>'unitRaw')) = upper(btrim(x->>'unitRaw'))
                    and y->>'provider' is distinct from 'Samsara auto' and (y->'void' is null or y->'void' in ('null'::jsonb, 'false'::jsonb))) then
          superseded := superseded + 1; continue;
        end if;
        nxt := jsonb_set(nxt, array[j::text], x - 'void'); restored := restored + 1; fm := fm + coalesce((x->>'miles')::numeric, 0);
        select e, (ord - 1)::int into a, i from jsonb_array_elements(nxt) with ordinality t(e, ord) where e->>'id' = x->'void'->>'auto' limit 1;
        if found and a->>'provider' = 'Samsara auto' and (a->'void' is null or a->'void' in ('null'::jsonb, 'false'::jsonb)) then
          nxt := jsonb_set(nxt, array[i::text], a || jsonb_build_object('void', v)); sm := sm + coalesce((a->>'miles')::numeric, 0);
        end if;
      end if;
    end loop;
    -- days the replacement added where there was no record at all
    for x, j in select e, (ord - 1)::int from jsonb_array_elements(nxt) with ordinality t(e, ord) loop
      if x->>'batch' = batch_id and x->>'provider' = 'Samsara auto' and (x->'void' is null or x->'void' in ('null'::jsonb, 'false'::jsonb)) then
        nxt := jsonb_set(nxt, array[j::text], x || jsonb_build_object('void', v)); removed := removed + 1;
      end if;
    end loop;
    if nxt is distinct from cur then update kv_store set value = nxt, updated_at = now(), updated_by = null where company = co and key = k; end if;
  end loop;
  update kv_store set value = (select jsonb_agg(case when e->>'id' = batch_id then e || jsonb_build_object('undone', jsonb_build_object('by', who, 'at', at, 'reason', coalesce(nullif(reason, ''), 'Undo'))) else e end order by ord)
                                 from jsonb_array_elements(value) with ordinality t(e, ord)), updated_at = now(), updated_by = null
   where company = co and key = 'fuel:fbatches';
  if logrow is not null then
    l2 := logrow || jsonb_build_object('restored', restored, 'fileMiles', round(fm, 1), 'samsaraMiles', round(sm, 1), 'keptNewerFile', superseded, 'by', who, 'at', at);
    insert into kv_store(company, key, value) values (co, 'fuel:flog', '[]'::jsonb) on conflict (company, key) do nothing;
    update kv_store set value = (case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) || jsonb_build_array(l2), updated_at = now(), updated_by = null
     where company = co and key = 'fuel:flog';
  end if;
  return jsonb_build_object('ok', true, 'restored', restored, 'superseded', superseded, 'removed', removed, 'fileMiles', round(fm, 1), 'samsaraMiles', round(sm, 1));
end $$;
revoke all on function public.fuel_file_miles_restore(text, text, text, text, text, jsonb) from public, anon, authenticated;
grant execute on function public.fuel_file_miles_restore(text, text, text, text, text, jsonb) to service_role;

commit;
