-- minimal Supabase-like shim for the local SQL test C3_C4_local_test.sh (needs a local Postgres on socket /var/tmp/pgc port 55432; not production code)
do $$ begin create role anon nologin; exception when duplicate_object then null; end $$; do $$ begin create role authenticated nologin; exception when duplicate_object then null; end $$; do $$ begin create role service_role nologin; exception when duplicate_object then null; end $$;
create schema auth;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
grant usage on schema auth to anon, authenticated, service_role; grant execute on function auth.uid() to public;
create table public.profiles (id uuid primary key, email text, full_name text, role text, active boolean default true);
create function public.is_active() returns boolean language sql stable security definer as $$ select coalesce((select active from public.profiles where id = auth.uid()), false) $$;
create function public.is_master() returns boolean language sql stable security definer as $$ select coalesce((select role = 'master' from public.profiles where id = auth.uid()), false) $$;
create function public.tms_known_company(c text) returns boolean language sql stable as $$ select lower(btrim(c)) = 'westmore' $$;
create table public.kv_store (company text not null, key text not null, value jsonb, updated_at timestamptz default now(), updated_by uuid, primary key (company, key));
grant select, insert, update, delete on public.kv_store to authenticated;
-- emulation of the production mass-delete guard (list >= 10 items losing >= 3 and dropping below 75%), applied to EVERY caller (worst case)
create function public.kv_guard_mass_delete() returns trigger language plpgsql as $$
declare o int; n int; begin
  if jsonb_typeof(old.value) = 'array' and jsonb_typeof(new.value) = 'array' then
    o := jsonb_array_length(old.value); n := jsonb_array_length(new.value);
    if o >= 10 and o - n >= 3 and n < o * 0.75 then raise exception 'Blocked: % would shrink from % to %', new.key, o, n; end if;
  end if; return new; end $$;
create trigger kv_guard_mass_delete before update on public.kv_store for each row execute function public.kv_guard_mass_delete();
insert into public.profiles values
 ('10000000-0000-0000-0000-000000000001','izzy@pcs.test','Izzy Test','master',true),
 ('10000000-0000-0000-0000-000000000002','wade@pcs.test','Wade Test','standard',true),
 ('10000000-0000-0000-0000-000000000003','damon@pcs.test','Damon Test','admin',true);
