-- PCS: rollback of 05_company_keys.sql. Use together with samsara-mileage version 7.
-- Removes the per-company key store (any key saved through Management is deleted from the vault) and puts the scheduler back as it was.
begin;
create or replace function public.fuel_auto_miles_tick(force boolean default false) returns integer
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
drop function if exists public.samsara_access(uuid, text), public.samsara_key_get(text), public.samsara_key_set(text, text, text), public.samsara_key_clear(text, text), public.samsara_conn_list();
delete from vault.secrets where name like 'pcs_samsara_key_%';
drop table if exists public.samsara_conn;
commit;
