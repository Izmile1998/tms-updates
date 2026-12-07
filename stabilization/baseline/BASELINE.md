# Stage 0: baseline (Dec 7, 2026, 14:20 UTC)

## Production version
- **Version file:** `live/version.json` on GitHub reads build 1.0.962, sha256 `aa517c7e…71ad2`.
- **Copies kept:**
  - production file: `PRODUCTION_live_index.html`;
  - development baseline: `DEV_BASELINE_1.0.962.html`, byte-identical to production;
  - previous live build: `PREVIOUS_1.0.958.html`.
- **Build pipeline:** `upbuild.py` plus the stage modules `p1`…`p8`. It reproduces 1.0.962 exactly.

## Production database, read-only checks
- **Rows:** `kv_store` has 271 rows. `westmore/db:leaseInv` has 121 invoices.
- **Backups:** `kv_backups` holds 1,300 rows.
  - Oldest: Nov 28 17:18 UTC. Newest: Dec 7 12:00 UTC.
  - Taken by cron job `kv-backup-6h` (`0 */6 * * *`, active), kept 14 days.
- **Restore procedure (not run):** copy `value` from the chosen `kv_backups` row back into `kv_store` for that company and key. Before that, take a fresh backup with `select public.kv_take_backup()`.
- **Server protections in place:**
  - `kv_guard_mass_delete`: blocks deleting, or shrinking to below 10 items, 12 shared lists that hold 10 or more items;
  - `kv_guard_global`: user list and company list;
  - security fix 1 (Dec 5): access only for people on the user list.

## Live behaviour since 1.0.962 (Supabase request logs, read-only)

| 15 min from (UTC) | Invoice-list delete attempts | Quick checks | Full checks | Errors |
|---|---|---|---|---|
| 13:30 | 50 | 0 | 0 | 50 |
| 13:45 | 78 | 0 | 0 | 78 |
| 14:00 (1.0.962 published 14:03) | 12 | 18 | 4 | 15 |
| 14:15 | 0 | 6 | 1 | 0 |

## Isolated test database
- **Branch:** "stabilization-test" (`lwxtzxbdbjikkenltscn`), created with the owner's approval. Its schema came from the production migrations, plus the auth trigger and storage bucket and policies.
- **Test accounts:** izzy@ (master), wade@, damon@ (on the user list) and stranger@ (not on it), all `@pcs.test`.
- **Real-client checks, all from this workspace:**
  - Node, supabase-js 2.45.4: sign-in, write and read work.
  - Headless Chrome, the same library: sign-in works, the live-update subscription works, and each live update carries `commit_timestamp` (server commit time).
- **Limits found:**
  - The HTTP `Date` header is not exposed to the browser (CORS), so it can't be used to set the clock.
  - Live updates start arriving about 1–3 seconds after "SUBSCRIBED".

## Inventory
`SYNC_FUNCTIONS_1.0.962.md` lists every sync function with its line, the sync functions it calls, and its number of call sites.
