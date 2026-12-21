-- PCS Fuel: daily miles from Samsara - TURN OFF / rollback of 01_turn_on.sql. Stored miles and history are not touched.
begin;
select cron.unschedule('fuel-auto-miles') where exists (select 1 from cron.job where jobname = 'fuel-auto-miles');
select public.fuel_auto_miles_apply('westmore', '[]'::jsonb, null, null, jsonb_build_array(jsonb_build_object('id', 'Z|autoSrv', 'v', jsonb_build_object('on', false))));
drop function if exists public.fuel_auto_miles_tick(boolean);
drop function if exists public.fuel_auto_miles_apply(text, jsonb, jsonb, jsonb, jsonb);
drop function if exists public.fuel_auto_key_ok(text);
drop function if exists public.fuel_auto_miles_read(text, text[]);
delete from vault.secrets where name in ('pcs_auto_miles_key', 'pcs_anon_public_key');
-- pg_net is left installed (unused, no cost); to remove it as well: drop extension if exists pg_net;
commit;
-- then redeploy samsara-mileage version 3 (up/samsara_v3/)
