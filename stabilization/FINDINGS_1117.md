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

## Turned on (production), Dec 21 2026 - owner-approved
- Database: migration `fuel_auto_miles_turn_on` applied (pg_net 0.20.4, two vault entries, four functions, job `fuel-auto-miles` 0 9,10 * * *, mark Z|autoSrv on).
- Function `samsara-mileage` version 4 deployed (rollback: version 3 source in `up/samsara_v3/`, then `02_turn_off.sql`).
- Two-browser sync tests before applying (stand-in server with the guard's "records never disappear" rule): current build 11/12 (the one miss was a
  miscount in the test), with a 1.1.16 PC 12/12, with a 1.1.15 PC 12/12. Automatic records intact in every scenario.
  Known side effect: a PC that created miles offline for a week the server had no list for, was closed, and reopens after the server filled that week,
  has its own file refused ("1 change was refused by the database"); needs an app fix (merge instead of push for a brand-new list).
- Checks on production with the switch OFF: wrong scheduler key 403; run / fetch without sign-in 401; server key cannot run (400); read-only trips still 200;
  forced tick makes 0 calls; a real database web call with the real key reached the function and was answered "switched-off";
  0 automatic records, 0 run-log rows, switch mark absent (off).
- Note: `fuel_auto_miles_tick` is callable by the server role too (default grant); it only starts the same run and only while the switch is on.

## Function version 5 (deployed with the owner's approval)

`up/samsara_v5/` = version 4 with one change in `index.ts`: the server key may also ask the existing read-only
question "odo" (odometers at given moments), next to "trips". That branch opens no database connection and
sends only GET requests to Samsara. `core.js`, `miles.js`, `trips.js` are identical to version 4.
Live is version 5 (version 4 kept in `up/samsara_v4/` for rollback). Checked after deploy: wrong key 403, no sign-in 401, server key asking run/miles/ifta 400. Purpose: test "odometer at Eastern midnight" as the day-miles method.

## Odometer method (function version 6 + app 1.1.19) - prepared, not live

Why: Samsara's Activity Report cuts days at midnight US Eastern and its distance follows the odometer. Checked with real
readings: Dec 7 - 13 +0.04% against the report (58 of 61 vehicles within 10 miles), Dec 14 - 20 +0.08% on the report's window.

`up/samsara_v6/` (version 5 + `miles.js` rewritten, `odoAt()` added to `core.js`; `index.ts` and `trips.js` unchanged):
- a day's miles = odometer at 00:00 Eastern minus odometer at the previous 00:00 Eastern;
- source per truck and day: engine odometer, then GPS odometer, then trips split at midnight; a source is skipped when a
  reading is missing, the difference is negative or above 1,600 miles a day, or it has no reading inside a day with driving;
- each record stores `src` and `tm` (trip miles of the day); the answer lists trucks whose odometer and trips differ by more
  than 10% and more than 50 miles (day or Monday-Sunday week);
- a range with no finished day answers with reason `no-day`.
The database functions are unchanged (the write function stores the two new fields as part of the record).

`up/p55_odo1119.py`, `up/v1119_odo.js`, `h/v1119.html`: Preview shows Samsara miles and the source per truck; Needs review
lists a disagreeing truck with both numbers (Dismiss is remembered and logged); plain "No finished day" message.

Checks: server logic 30/0 on the real data of both weeks; real write function on a local database (391 records with source
stored, file day untouched, other lists unchanged); app 19/0; earlier automatic-miles app test 48/0 on the new build.

## Dec 21 - function version 6 and app 1.1.19 live (switch still off)

- `samsara-mileage` version 6 deployed from `stabilization/up/samsara_v6/` (index.ts, core.js, miles.js, trips.js). The server's copy
  was read back and every file has the same SHA-256 as the repo file. Rollback: `stabilization/up/samsara_v5/`.
- App 1.1.19 published. Rollback: the 1.1.18 files of the previous commit on main.
- Renamed vehicle: the database write function compares the vehicle name text, so version 6 itself now finds a file day of the
  same truck under another name (PCS truck holding the Samsara vehicle ID, or the same single number in the names; a "Sub" unit
  stays its own truck) and writes nothing for that day. If an automatic record is written all the same (name changed beyond
  recognition and no Samsara ID in PCS), the app does not count it: it resolves to no truck and waits in Needs review, and once
  matched to a truck the file day wins. Tests: 7 server cases on real data (37 pass in all), 11 browser checks on 1.1.19 and on 1.1.18.
- Builds older than 1.1.17 do not have this by-truck rule (1.1.16: by truck ID only; older: none).

## Dec 21 - "Replace file miles" (test build 1.1.20, function version 7, database change 03_replace.sql) - prepared (now live, see the last section)

- Master-only action in Fuel settings, under a Preview that shows truck-days kept from a file. The server retires each file day
  Samsara has a figure for (marked void, kept) and puts the Samsara odometer record in its place; Undo restores the file days exactly.
- Server: `stabilization/up/samsara_v7/` (index.ts and miles.js changed; core.js and trips.js identical to version 6).
  Database: `03_replace.sql` adds `fuel_file_miles_replace` and `fuel_file_miles_restore` (server role only); rollback `04_replace_rollback.sql`.
- The everyday rule is unchanged: the run and "Fetch now" still go through `fuel_auto_miles_apply`, which never writes a file day.
- A 0-mile day record is no longer activity for "Inactive truck has activity".
- Tests (private data, results only): server + real database functions on the real week 37/37; browser on 1.1.20 28/28;
  earlier Fuel tests on 1.1.20: 19/19, 48/48, 11/11. Long regression not run.
- Known limit: a PC still on a build older than 1.1.20 that presses Undo on the replacement row in History uses the old undo,
  which would retire the Samsara days without bringing the file days back. Run Undo from 1.1.20.

## Dec 21 - "Replace file miles" is LIVE (app 1.1.20, function version 7, two database functions)

Owner's condition before publishing: a two-PC test on the test build. Result: 20 checks pass, 0 fail (run twice).

| Case | What was done | Result |
|---|---|---|
| 1 | PC A presses Replace; PC B still holds the older copy, saves an unrelated change into the same week | days stay replaced; 208,296.3 on both PCs and the server; nothing counted twice |
| 2 | PC B offline before the Replace (with an unsent change), back online after it, syncs | days stay replaced; PC B's change saved; 208,296.3 on both |
| 3 | PC A presses Undo while PC B is open (from History, with PC B on the replaced copy saving a change, and the 10-second Undo) | 206,312.7 on both; every file record exactly as before; nothing counted twice |

Published:
- Database: `fuel_file_miles_replace` and `fuel_file_miles_restore` (from `up/samsara_v7/03_replace.sql`), server role only. Their stored bodies are identical to the tested ones. Applying them changed no data. Rollback: `up/samsara_v7/04_replace_rollback.sql`.
- Function `samsara-mileage` version 7, deployed from `up/samsara_v7/`; all four deployed files match the repo files by SHA-256. Rollback: version 6 (`up/samsara_v6/`).
- App 1.1.20 on `main` (commits 46ecef0 + 25d9284). Rollback: 1.1.19 (commit 7be9a93).
- Note: the first publish commit carried only the app file; the version file and the notes followed about two minutes later (25d9284).

Checked after publishing (read-only): the automatic switch is still on, the schedule `fuel-auto-miles` is unchanged (`0 9,10 * * *`, active), and the stored miles are byte-for-byte the same as before (same fingerprint over all weekly lists, same last-change time, 0 automatic records, 0 replacements done).

## Samsara separate per company (test build 1.1.21 + samsara-mileage version 8) - NOT live

Prepared, not deployed, not published. Files: `up/samsara_v8/` (route.js, live.js, index.ts; core.js, miles.js, trips.js are
byte-identical to version 7; `05_company_keys.sql`, rollback `06_company_keys_rollback.sql`), `up/p57_samsara1121.py`,
`up/v1121_sam.js`.

- One key per company, chosen by the server from the company named in the request; no default, no fallback.
- A signed-in account gets Samsara data only for a company it belongs to (Master excepted); anything else is 403.
- The scheduler skips a company without a key; the function also answers "not connected" without writing anything.
- Management > Samsara (Master only): Add key / Replace key / Disconnect. Keys live in the database vault.
- Order of going live: SQL, then function version 8, then the app (version 7 does not know the `status` request).
- Open: the gateway route `/samsara/<company>/live` is outside this repo and still answers direct calls until the
  gateway itself is changed.

Checks run: server routing + database functions on the stand-in database 38/38; browser test 18/18;
rollback script applied and re-applied on the stand-in database.

## Company separation (test build 1.1.21 + `up/company_sep/07_company_separation.sql`) - NOT live

- Cause in the app: two built-in lists of the first company (old dispute spreadsheet, truck aliases) were applied in
  every company. Now first-company only (`up/p58_company1121.py`). Training title follows the open company;
  browser-remembered training progress / hidden cards / mileage titles / hidden CSA boxes are per company.
- Cause in the database: row rules were "any active account". `07_company_separation.sql` limits kv_store,
  work_orders, locks, file storage, work-order locks and work-order numbers to companies the account belongs to
  (Master: all). Rollback `08_company_separation_rollback.sql`. Tested on the stand-in database.
- Still shared by design of the present structure: the `_global` user list and company list, and `profiles`.

## 1.1.21 published (2026-12-22)
- Database: `05_company_keys.sql` and `07_company_separation.sql` applied. Rollback: `06_...` and `08_...`.
- Function `samsara-mileage` version 8 deployed; all 6 files match `stabilization/up/samsara_v8/` by SHA-256. Rollback: version 7.
- App 1.1.21 on main, commit b9018d2, sha256 4f1d666f5cb78c5aefac3f0fee99f1a814e6ee64948bce97204e0169e4132117. Rollback: 1.1.20 (25d9284).
- After publish: stored Fuel miles fingerprint, row counts, automatic switch (on) and the 5:00 AM schedule are identical to before.
- Live checks: Westmore odometers and live positions answer as before; companies without a key get "not connected"; wrong key 403; not signed in 401.
- Per company, a signed-in account now sees only its own company's rows (checked with one account per company); Master sees all.
