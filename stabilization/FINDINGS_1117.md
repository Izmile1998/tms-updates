# 1.1.17 + samsara-mileage v4 + database change: daily Samsara miles, PREPARED (nothing applied)

Status: prepared and tested off production. Nothing below is live. Waiting for the owner's "yes, turn it on".

## The three changes
1. **Database** `up/samsara_v4/01_turn_on.sql` (rollback `02_turn_off.sql`): web-call add-on pg_net, two vault secrets
   (a random scheduler key generated in the database, and the public anon key), three functions
   (`fuel_auto_key_ok`, `fuel_auto_miles_apply`, `fuel_auto_miles_tick`), one daily job `fuel-auto-miles`
   (09:00 and 10:00 UTC; only the one that is 5 AM US Eastern proceeds), mark `Z|autoSrv` on.
2. **Function** `samsara-mileage` v4 (`up/samsara_v4/`): saving run for the schedule (key checked by the database),
   Fetch now (Master with Fuel edit right) and Retry (any Fuel user, only while the switch is on). Preview unchanged.
   The service role is used only to read the Fuel lists for a saving run and to call `fuel_auto_miles_apply`.
3. **App 1.1.17** (`up/p53_automiles1117.py`): a file record and an automatic record never share one stored record
   (file: `MD|unit|day`, automatic: `MA|unit|day`); the file wins in every total; Undo of the file shows the automatic
   figure again; after Fetch now / Retry the window re-reads the cloud. Nothing visible changes.

## Rules enforced inside the database (whatever the caller sends)
- only records with source "Samsara auto", id `MA|…`, day records; only marks `Z|autoRun` / `Z|autoSrv`
- a truck-day that has a non-void record from an uploaded file is never written (checked under the row lock)
- merge by id, nothing removed; unchanged lists are not rewritten; only the server role may call it

## Tests (all off production)
- SQL on a local PostgreSQL 16 with stand-ins for vault / pg_net / cron: 18 pass / 0 fail; turn-off removes everything, day records kept.
  One real bug found and fixed (name clash in the tick function).
- Function logic with the real Dec 14-20 trips replayed against those SQL functions: plan 20/0, saving 18/0
  (file week: 0 written, 392 kept; empty week: 392 written; re-run: 0 changed; correction keeps old value in history;
  file arriving during the run is not overwritten; Samsara down: nothing saved, failure logged).
- Function entry file with stand-ins for sign-in / database / Samsara (`test_entry.mjs`): 15/0.
- With a copy of the production Fuel guard: server save passes; a PC push that would drop the automatic records is blocked.
- App 1.1.17 browser test: 48/0; smoke clean.

## Not testable before turn-on
The real pg_net call from the database to the function, the vault on production, the cron firing at 5 AM Eastern,
and the service-role path on the deployed function. Each is checked right after turn-on, with the switch still off.

## Published
1.1.18 published to live (main 37df202, sha256 14f1eacd...14ea), together with the 1.1.17 groundwork. Checks: 42/42 lines restored, build marker 1.1.18, 0 test strings, production host only, start-up clean, served checksum = version.json. Server saving, web-call add-on and schedule remain OFF.

## Tightened before turn-on (still nothing applied)
The function's server role no longer reads any table directly. It calls three database functions only:
`fuel_auto_key_ok`, `fuel_auto_miles_read` (Fuel day lists asked for, the two marks "switch" and "last run", unit + Samsara ID
of each truck; every other key is refused) and `fuel_auto_miles_apply`. Tests after the change: SQL 21/0, plan 20/0, saving 18/0, entry file 16/0.
