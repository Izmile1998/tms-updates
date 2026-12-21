-- PCS Fuel: daily miles from Samsara - TURN ON (production change, owner-approved before running)
-- Run as one transaction. Rollback: 02_turn_off.sql. No secret value appears in this file.

begin;

-- 1) the web-call add-on: lets the database scheduler call the server function
create extension if not exists pg_net with schema extensions;

-- 2) a server-only key, generated inside the database; nobody sees it. The scheduler sends it, the function checks it.
select vault.create_secret(encode(extensions.gen_random_bytes(32), 'hex'), 'pcs_auto_miles_key', 'PCS Fuel: key the scheduler sends to samsara-mileage')
 where not exists (select 1 from vault.secrets where name = 'pcs_auto_miles_key');
-- the project's public (anon) key, needed only to pass the function gateway; it is the same public key the app ships with
select vault.create_secret(:'ANON_PUBLIC_KEY', 'pcs_anon_public_key', 'PCS: public anon key for calling edge functions')
 where not exists (select 1 from vault.secrets where name = 'pcs_anon_public_key');

-- 3) the function asks the database whether a key is the scheduler's key (server role only)
create or replace function public.fuel_auto_key_ok(k text) returns boolean
 language sql security definer set search_path = public, vault as $$
  select coalesce(length(k) >= 40 and exists (select 1 from vault.decrypted_secrets s where s.name = 'pcs_auto_miles_key' and s.decrypted_secret = k), false)
$$;
revoke all on function public.fuel_auto_key_ok(text) from public, anon, authenticated;
grant execute on function public.fuel_auto_key_ok(text) to service_role;

-- 3b) the only way the server reads for a saving run (server role only). It returns nothing but:
--     the Fuel day-record lists asked for (fuel:mdy<Monday>), the two Fuel marks "switch" and "last run",
--     and for each truck its unit number and Samsara ID (no other truck field, no other list).
create or replace function public.fuel_auto_miles_read(co text, keys text[]) returns jsonb
 language plpgsql stable security definer set search_path = public as $$
declare o jsonb := '{}'::jsonb; k text; v jsonb;
begin
  if co is null or co !~ '^[a-z0-9_-]{1,40}$' then raise exception 'company'; end if;
  if keys is null or coalesce(array_length(keys, 1), 0) > 40 then raise exception 'keys'; end if;
  foreach k in array keys loop
    v := null;
    if k ~ '^fuel:mdy[0-9]{4}-[0-9]{2}-[0-9]{2}$' then
      select s.value into v from kv_store s where s.company = co and s.key = k;
    elsif k = 'fuel:fmarks' then
      select coalesce(jsonb_agg(x), '[]'::jsonb) into v from kv_store s, jsonb_array_elements(case when jsonb_typeof(s.value) = 'array' then s.value else '[]'::jsonb end) x
       where s.company = co and s.key = k and x->>'id' in ('Z|autoMiles', 'Z|autoRun');
    elsif k = 'trucks' then
      select coalesce(jsonb_agg(jsonb_build_object('truck', x->'truck', 'samsaraId', x->'samsaraId')), '[]'::jsonb) into v
        from kv_store s, jsonb_array_elements(case when jsonb_typeof(s.value) = 'array' then s.value else '[]'::jsonb end) x where s.company = co and s.key = k;
    else raise exception 'key';
    end if;
    if v is not null then o := o || jsonb_build_object(k, v); end if;
  end loop;
  return o;
end $$;
revoke all on function public.fuel_auto_miles_read(text, text[]) from public, anon, authenticated;
grant execute on function public.fuel_auto_miles_read(text, text[]) to service_role;

-- 4) the only way the server saves: one atomic merge into the Fuel lists of one company.
--    Automatic day records (id 'MA|unit|day') are merged by id. A truck-day that has a record from an uploaded file
--    (same unit and day, not 'Samsara auto', not void) is never written - checked here again, inside the lock, whatever the caller sends.
create or replace function public.fuel_auto_miles_apply(co text, puts jsonb, batch jsonb, logrow jsonb, marks jsonb) returns jsonb
 language plpgsql security definer set search_path = public as $$
declare k text; cur jsonb; nxt jsonb; r jsonb; old jsonb; i int; wrote int := 0; kept int := 0; m jsonb;
begin
  if co is null or co !~ '^[a-z0-9_-]{1,40}$' then raise exception 'company'; end if;
  if jsonb_typeof(coalesce(puts, '[]'::jsonb)) <> 'array' then raise exception 'puts'; end if;
  -- day records, one weekly list at a time
  for k in select distinct 'fuel:mdy' || (date_trunc('week', (p->>'date')::date))::date::text from jsonb_array_elements(coalesce(puts, '[]'::jsonb)) p order by 1 loop
    insert into kv_store(company, key, value) values (co, k, '[]'::jsonb) on conflict (company, key) do nothing;
    select case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end into cur from kv_store where company = co and key = k for update;
    nxt := cur;
    for r in select p from jsonb_array_elements(puts) p where 'fuel:mdy' || (date_trunc('week', (p->>'date')::date))::date::text = k loop
      if r->>'provider' is distinct from 'Samsara auto' or r->>'id' is null or r->>'id' not like 'MA|%' or (r->>'day') is distinct from '1' then raise exception 'record'; end if;
      if exists (select 1 from jsonb_array_elements(nxt) x where x->>'date' = r->>'date' and upper(btrim(x->>'unitRaw')) = upper(btrim(r->>'unitRaw'))
                  and x->>'provider' is distinct from 'Samsara auto' and (x->'void' is null or x->'void' in ('null'::jsonb, 'false'::jsonb))) then
        kept := kept + 1; continue;                                                    -- this truck-day came from a file: keep it
      end if;
      select x, (ord - 1)::int into old, i from jsonb_array_elements(nxt) with ordinality t(x, ord) where x->>'id' = r->>'id' limit 1;
      if not found then nxt := nxt || jsonb_build_array(r); wrote := wrote + 1;
      elsif old->>'provider' is distinct from 'Samsara auto' then kept := kept + 1;    -- the id is held by something that is not ours: keep it
      else nxt := jsonb_set(nxt, array[i::text], r); wrote := wrote + 1; end if;
    end loop;
    if nxt is distinct from cur then update kv_store set value = nxt, updated_at = now(), updated_by = null where company = co and key = k; end if;
  end loop;
  -- the import history row, the log row, the marks
  if batch is not null and wrote > 0 then
    insert into kv_store(company, key, value) values (co, 'fuel:fbatches', '[]'::jsonb) on conflict (company, key) do nothing;
    update kv_store set value = (case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) || jsonb_build_array(batch), updated_at = now(), updated_by = null
     where company = co and key = 'fuel:fbatches' and not exists (select 1 from jsonb_array_elements(case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) b where b->>'id' = batch->>'id');
  end if;
  if logrow is not null then
    insert into kv_store(company, key, value) values (co, 'fuel:flog', '[]'::jsonb) on conflict (company, key) do nothing;
    update kv_store set value = (case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) || jsonb_build_array(logrow), updated_at = now(), updated_by = null
     where company = co and key = 'fuel:flog';
  end if;
  for m in select x from jsonb_array_elements(coalesce(marks, '[]'::jsonb)) x loop
    if m->>'id' not in ('Z|autoRun', 'Z|autoSrv') then raise exception 'mark'; end if;
    insert into kv_store(company, key, value) values (co, 'fuel:fmarks', '[]'::jsonb) on conflict (company, key) do nothing;
    update kv_store set value = (select coalesce(jsonb_agg(x), '[]'::jsonb) from jsonb_array_elements(case when jsonb_typeof(value) = 'array' then value else '[]'::jsonb end) x where x->>'id' is distinct from m->>'id') || jsonb_build_array(m),
           updated_at = now(), updated_by = null where company = co and key = 'fuel:fmarks';
  end loop;
  return jsonb_build_object('wrote', wrote, 'kept', kept);
end $$;
revoke all on function public.fuel_auto_miles_apply(text, jsonb, jsonb, jsonb, jsonb) from public, anon, authenticated;
grant execute on function public.fuel_auto_miles_apply(text, jsonb, jsonb, jsonb, jsonb) to service_role;

-- 5) what the scheduler runs: at 5:00 AM US Eastern (the job fires at 09:00 and 10:00 UTC; only the one that is 5 AM Eastern goes on),
--    ask the function to run for each company whose Master switched "Get miles from Samsara automatically" on.
create or replace function public.fuel_auto_miles_tick(force boolean default false) returns int
 language plpgsql security definer set search_path = public, vault, extensions, net as $$
declare c text; n int := 0; k_cron text; k_anon text;
begin
  if not force and extract(hour from (now() at time zone 'America/New_York')) <> 5 then return 0; end if;
  select decrypted_secret into k_cron from vault.decrypted_secrets where name = 'pcs_auto_miles_key';
  select decrypted_secret into k_anon from vault.decrypted_secrets where name = 'pcs_anon_public_key';
  if k_cron is null or k_anon is null then return 0; end if;
  for c in select s.company from kv_store s, jsonb_array_elements(case when jsonb_typeof(s.value) = 'array' then s.value else '[]'::jsonb end) x
            where s.key = 'fuel:fmarks' and x->>'id' = 'Z|autoMiles' and (x->'v'->>'on')::boolean is true loop
    -- this week's and next week's day lists exist before anyone works in them (an empty list changes nothing in the app)
    insert into kv_store(company, key, value) select c, 'fuel:mdy' || (date_trunc('week', (now() at time zone 'America/New_York')::date + d))::date::text, '[]'::jsonb from (values (0), (7)) w(d) on conflict (company, key) do nothing;
    perform net.http_post(url := 'https://tmudehcxraseiciwsizp.supabase.co/functions/v1/samsara-mileage',
      headers := jsonb_build_object('Content-Type', 'application/json', 'Authorization', 'Bearer ' || k_anon, 'x-pcs-cron-key', k_cron),
      body := jsonb_build_object('op', 'run', 'company', c, 'scheduled', true), timeout_milliseconds := 150000);
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.fuel_auto_miles_tick(boolean) from public, anon, authenticated;

-- 6) the daily schedule
select cron.schedule('fuel-auto-miles', '0 9,10 * * *', 'select public.fuel_auto_miles_tick()');

-- 7) tell the app that saving is available, so the Master's switch unlocks (it stays OFF until the Master turns it on)
select public.fuel_auto_miles_apply('westmore', '[]'::jsonb, null, null, jsonb_build_array(jsonb_build_object('id', 'Z|autoSrv', 'v', jsonb_build_object('on', true, 'at', to_char(now() at time zone 'utc', 'YYYY-MM-DD"T"HH24:MI:SS"Z"')))));

commit;
