-- Rollback of 03_replace.sql: removes the two functions. Changes no data (day records already replaced stay as they are;
-- undo a replacement from Fuel History BEFORE running this if the file figures should come back).
begin;
drop function if exists public.fuel_file_miles_replace(text, jsonb, jsonb, jsonb);
drop function if exists public.fuel_file_miles_restore(text, text, text, text, text, jsonb);
commit;
