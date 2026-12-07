-- Release C - READ-ONLY precheck. Lists existing data that C1 would reject, so it can be cleaned BEFORE C1 is applied
-- anywhere with real data. It changes nothing. Run on the test branch (done) and, only when the owner decides, on
-- production with read-only access.
with u as (
  select e, ord from public.kv_store g,
       jsonb_array_elements(case when jsonb_typeof(g.value) = 'array' then g.value else '[]'::jsonb end) with ordinality x(e, ord)
   where g.company = '_global' and g.key = 'users')
select 'entries that are not objects' as check, count(*)::text as result from u where jsonb_typeof(e) <> 'object'
union all select 'entries without email / bad email', coalesce(string_agg(ord::text, ','), 'none') from u where jsonb_typeof(e) = 'object' and coalesce(e->>'email', '') !~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
union all select 'entries with unknown role', coalesce(string_agg(ord::text || ':' || coalesce(e->>'role', '(none)'), ','), 'none') from u where jsonb_typeof(e) = 'object' and coalesce(e->>'role', '') not in ('Master', 'Admin', 'Standard')
union all select 'entries with unknown status', coalesce(string_agg(ord::text || ':' || (e->>'status'), ','), 'none') from u where jsonb_typeof(e) = 'object' and e ? 'status' and coalesce(e->>'status', '') not in ('Active', 'Disabled')
union all select 'entries without company or user name', coalesce(string_agg(ord::text, ','), 'none') from u where jsonb_typeof(e) = 'object' and (coalesce(btrim(e->>'company'), '') = '' or coalesce(btrim(e->>'username'), '') = '')
union all select 'same user name twice in a company', coalesce(string_agg(k, ','), 'none') from (select lower(btrim(e->>'company')) || '|' || lower(btrim(e->>'username')) k from u where jsonb_typeof(e) = 'object' group by 1 having count(*) > 1) d
union all select 'same email twice in a company', coalesce(string_agg(k, ','), 'none') from (select lower(btrim(e->>'company')) || '|' || lower(btrim(e->>'email')) k from u where jsonb_typeof(e) = 'object' group by 1 having count(*) > 1) d
union all select 'profiles sharing an email', coalesce(string_agg(m, ','), 'none') from (select lower(email) m from public.profiles where email is not null group by 1 having count(*) > 1) d
union all select 'profile email differs from sign-in email', count(*)::text from public.profiles p join auth.users a on a.id = p.id where lower(coalesce(p.email, '')) <> lower(coalesce(a.email, ''))
union all select 'files outside a company folder', count(*)::text from storage.objects where bucket_id = 'tms-files' and coalesce((storage.foldername(name))[1], '') = ''
union all select 'files larger than 50 MB', count(*)::text from storage.objects where bucket_id = 'tms-files' and coalesce((metadata->>'size')::bigint, 0) > 52428800
union all select 'files per company folder', coalesce(string_agg(f || '=' || n, ', '), 'none') from (select (storage.foldername(name))[1] f, count(*)::text n from storage.objects where bucket_id = 'tms-files' group by 1) d
union all select 'Daily Expenses codes outside 16..256 chars', count(*)::text from public.daily_expenses_note where length(id) not between 16 and 256
union all select 'Daily Expenses notes over 2,000,000 chars', count(*)::text from public.daily_expenses_note where length(text) > 2000000;
