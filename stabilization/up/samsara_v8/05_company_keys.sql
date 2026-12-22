-- PCS: one Samsara key per company - production change, owner-approved before running. Rollback: 06_company_keys_rollback.sql.
-- No secret value appears in this file. Applying it changes no Fuel, truck or mileage data.
-- What it adds:
--   samsara_conn         one row per company: connected / server / off. No key in it. No browser can read or write it.
--   samsara_access       does this account belong to this company (server role only)
--   samsara_key_get      the key of ONE company, for the samsara-mileage function (server role only)
--   samsara_key_set      save or replace a company's key in the database vault (server role only)
--   samsara_key_clear    remove a company's key (server role only)
--   samsara_conn_list    companies and their status, never a key (server role only)
-- What it changes: fuel_auto_miles_tick (the 5:00 AM scheduler) now skips a company that has no key.
begin;

create table if not exists public.samsara_conn (
  company   text primary key check (company ~ '^[a-z0-9_-]{1,40}$'),
  status    text not null check (status in ('connected', 'server', 'off')),
  secret_id uuid,
  by_name   text,
  at        timestamptz not null default now()
);
alter table public.samsara_conn enable row level security;          -- no policy: signed-in accounts and the public key get nothing
revoke all on table public.samsara_conn from public, anon, authenticated;

-- Westmore's key stays where it is today (the function's own secret); this row only says so.
insert into public.samsara_conn(company, status, by_name) values ('westmore', 'server', 'setup') on conflict (company) do nothing;

create or replace function public.samsara_access(uid uuid, co text) returns jsonb
 language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'master', exists (select 1 from public.profiles p where p.id = uid and p.active and p.role = 'master'),
    'member', exists (select 1 from public.profiles p where p.id = uid and p.active and co ~ '^[a-z0-9_-]{1,40}$'
                and exists (select 1 from public.kv_store g, jsonb_array_elements(case when jsonb_typeof(g.value) = 'array' then g.value else '[]'::jsonb end) e
                             where g.company = '_global' and g.key = 'users' and lower(e->>'email') = lower(p.email)
                               and lower(e->>'company') = lower(co) and coalesce(e->>'status', 'Active') <> 'Disabled')))
$$;

create or replace function public.samsara_key_get(co text) returns jsonb
 language plpgsql stable security definer set search_path = public, vault as $$
declare r public.samsara_conn; k text;
begin
  select * into r from public.samsara_conn c where c.company = co;
  if not found then return jsonb_build_object('status', 'none'); end if;
  if r.status = 'connected' then
    select s.decrypted_secret into k from vault.decrypted_secrets s where s.id = r.secret_id;
    if k is null or k = '' then return jsonb_build_object('status', 'none'); end if;
    return jsonb_build_object('status', 'connected', 'key', k);
  end if;
  return jsonb_build_object('status', r.status);
end $$;

create or replace function public.samsara_key_set(co text, k text, who text) returns jsonb
 language plpgsql security definer set search_path = public, vault as $$
declare sid uuid;
begin
  if co is null or co !~ '^[a-z0-9_-]{1,40}$' then raise exception 'company'; end if;
  if k is null or length(k) < 20 or length(k) > 300 or k ~ '\s' then raise exception 'key'; end if;
  select c.secret_id into sid from public.samsara_conn c where c.company = co for update;
  if sid is not null and exists (select 1 from vault.secrets s where s.id = sid) then
    perform vault.update_secret(sid, k);
  else
    delete from vault.secrets s where s.name = 'pcs_samsara_key_' || co;
    sid := vault.create_secret(k, 'pcs_samsara_key_' || co, 'PCS: Samsara API key of company ' || co);
  end if;
  insert into public.samsara_conn(company, status, secret_id, by_name, at) values (co, 'connected', sid, left(coalesce(who, ''), 40), now())
    on conflict (company) do update set status = 'connected', secret_id = excluded.secret_id, by_name = excluded.by_name, at = now();
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.samsara_key_clear(co text, who text) returns jsonb
 language plpgsql security definer set search_path = public, vault as $$
declare sid uuid;
begin
  if co is null or co !~ '^[a-z0-9_-]{1,40}$' then raise exception 'company'; end if;
  select c.secret_id into sid from public.samsara_conn c where c.company = co for update;
  if sid is not null then delete from vault.secrets s where s.id = sid; end if;
  delete from vault.secrets s where s.name = 'pcs_samsara_key_' || co;
  insert into public.samsara_conn(company, status, secret_id, by_name, at) values (co, 'off', null, left(coalesce(who, ''), 40), now())
    on conflict (company) do update set status = 'off', secret_id = null, by_name = excluded.by_name, at = now();
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.samsara_conn_list() returns jsonb
 language sql stable security definer set search_path = public as $$
  with co as (
    select lower(btrim(k)) c from public.kv_store g, jsonb_object_keys(case when jsonb_typeof(g.value) = 'object' then g.value else '{}'::jsonb end) k
     where g.company = '_global' and g.key = 'companies'
    union select lower(btrim(e->>'company')) from public.kv_store g, jsonb_array_elements(case when jsonb_typeof(g.value) = 'array' then g.value else '[]'::jsonb end) e
     where g.company = '_global' and g.key = 'users' and jsonb_typeof(e) = 'object'
    union select unnest(array['westmore', 'straight2it'])
    union select company from public.samsara_conn)
  select coalesce(jsonb_agg(jsonb_build_object('company', co.c, 'status', coalesce(s.status, 'none'), 'by', coalesce(s.by_name, ''), 'at', s.at) order by co.c), '[]'::jsonb)
    from co left join public.samsara_conn s on s.company = co.c where co.c ~ '^[a-z0-9_-]{1,40}$'
$$;

revoke all on function public.samsara_access(uuid, text), public.samsara_key_get(text), public.samsara_key_set(text, text, text), public.samsara_key_clear(text, text), public.samsara_conn_list() from public, anon, authenticated;
grant execute on function public.samsara_access(uuid, text), public.samsara_key_get(text), public.samsara_key_set(text, text, text), public.samsara_key_clear(text, text), public.samsara_conn_list() to service_role;

-- The 5:00 AM scheduler: the same function as today with ONE added condition (marked) - a company is called only when it has a key.
create or replace function public.fuel_auto_miles_tick(force boolean default false) returns integer
 language plpgsql security definer set search_path = public, vault, extensions, net as $$
declare c text; n int := 0; k_cron text; k_anon text;
begin
  if not force and extract(hour from (now() at time zone 'America/New_York')) <> 5 then return 0; end if;
  select decrypted_secret into k_cron from vault.decrypted_secrets where name = 'pcs_auto_miles_key';
  select decrypted_secret into k_anon from vault.decrypted_secrets where name = 'pcs_anon_public_key';
  if k_cron is null or k_anon is null then return 0; end if;
  for c in select s.company from kv_store s, jsonb_array_elements(case when jsonb_typeof(s.value) = 'array' then s.value else '[]'::jsonb end) x
            where s.key = 'fuel:fmarks' and x->>'id' = 'Z|autoMiles' and (x->'v'->>'on')::boolean is true
              and exists (select 1 from public.samsara_conn k where k.company = s.company and k.status in ('connected', 'server'))   -- ADDED: only companies with their own key
  loop
    -- this week's and next week's day lists exist before anyone works in them (an empty list changes nothing in the app)
    insert into kv_store(company, key, value) select c, 'fuel:mdy' || (date_trunc('week', (now() at time zone 'America/New_York')::date + d))::date::text, '[]'::jsonb from (values (0), (7)) w(d) on conflict (company, key) do nothing;
    perform net.http_post(url := 'https://tmudehcxraseiciwsizp.supabase.co/functions/v1/samsara-mileage',
      headers := jsonb_build_object('Content-Type', 'application/json', 'Authorization', 'Bearer ' || k_anon, 'x-pcs-cron-key', k_cron),
      body := jsonb_build_object('op', 'run', 'company', c, 'scheduled', true), timeout_milliseconds := 150000);
    n := n + 1;
  end loop;
  return n;
end $$;

commit;
