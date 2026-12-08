# Publish checklist: 1.0.969 (everyone at once, no pilot)

Nothing below is done until the owner says "publish".

## What gets published

| # | What | Where |
|---|------|-------|
| 1 | `C4_backup_before_969.sql`: a copy of the truck and work-order data inside the database (table `kv_backup_969`; the app cannot read it) | production SQL editor |
| 2 | `C3_wo_lock_persistent.sql`: work-order locks that are saved in the database, the master unlock, the unlock log, and the server guard | production SQL editor |
| 3 | The app, 1.0.969: `live/index.html` (production copy made by `tools/mklive.py` from the tested build), `live/version.json` (build `1.0.969` + sha256 of index.html), `live/notes.json` (the in-app notes) | `main` branch of the repository |

In the app (963 → 969):
- the 963–967 sync, speed and look changes
- the 968 locks
- the 969 one-truck-per-number rules and the Inactivate/Delete fix

The truck merges need no SQL. The first Admin or master computer that opens 1.0.969 merges them within about 10 seconds:
- 273006 ("273006", "273006 SUB", "SUBUNIT 273006") becomes "273006 Sub".
- 489872 ("489872 (Sub)", "Sub Unit489872") becomes "489872 Sub" (still Inactive).
- From then on, any new name variant of an existing truck number is merged into it automatically (owner's OK, 8 Dec).

Privacy: the published `index.html` contains no driver names in the fleet starter list (it is shipped empty; production never uses it). The release notes are the sanitized ones.

Order:
1. Run 1.
2. Run 2.
3. Commit and push 3 in one commit.

Open computers see "Update required" within a minute, save what they have, and reload into 1.0.969 (the existing update lock).

## Rollback to 1.0.962

A computer only moves to a higher build number, so going back means publishing the 962 app as **1.0.970**. It is prepared and tested: the production 962 code with only the build number, notes and empty starter list changed (`tools/mkrollback.py`).

1. On `main`, replace `live/index.html` with the 1.0.970 rollback file.
2. Set `live/version.json` to `{"build": "1.0.970", "sha256": "<sha256 of that file>"}`.
3. Put the 970 entry on top of `live/notes.json`.
4. Commit and push. Every computer moves to it within about a minute. The status bar then shows "Synced" (the 962 wording) instead of "All changes saved".
5. Then run `C3_rollback.sql` in production. It removes the lock tables, functions and guard; 962 never used them.
6. Only if the truck merge itself has to be undone: run `C4_restore_trucks.sql`. It returns the truck records to the copy from step 1 of the publish and gives work orders 108 and 123 their old unit names back. Changes to those keys made after the copy are lost.

1.0.962 works with the merged "273006 Sub", so step 6 is normally not needed.

Step 6 notes (tested on a local copy of the database setup, `releaseC/tests/C3_C4_local_test.sh`, 29/29):
- Work-order changes made after publishing are kept; only the unit/truck name of work orders that existed at the copy and were renamed to "<number> Sub" by the merge goes back (273006, 489872).
- A work order CREATED after publishing for "273006 Sub" keeps that name, but after step 6 the Trucks list no longer has
  "273006 Sub"; change its unit by hand to one of the three old names.

## Check right after publishing (10 minutes)

1. **Sign-in:** master, one Admin and one standard user each sign in; the title bar shows v1.0.969.
2. **"All changes saved":** the status bar on each computer settles on "All changes saved" (no "did not save").
3. **Locks:** user A opens a work order; user B sees "A has this open since …" and cannot edit or delete. A closes it, and B can open it. The master sees Unlock on the banner and the list under Management › Locked Work Orders.
4. **Trucks:**
   - Lists › Trucks shows one "273006 Sub" (no "273006", "273006 SUB" or "SUBUNIT 273006").
   - Lists › Trucks with Status All shows one "489872 Sub", Inactive (no "489872 (Sub)" or "Sub Unit489872").
   - Work orders 108 and 123 show unit 273006 Sub.
   - The last row of the list is fully visible.
   - After the next Samsara poll (about 2 minutes), its odometer is the Samsara reading.
5. **Lease totals:** Penske invoice …1196 still adds to **$30,746.69**. AAA Lease November for 585512 = **$4,896.92** "including substitutes" (substitutes **$1,314.34**). The other three AAA trucks: 585615 $4,074.82, 588187 $4,174.20, 587198 $4,040.67.
6. **Exports:** AAA Lease report › Export to Excel downloads a file. Lists › Trucks › Print and one Invoice Report print preview open and look as before.

If any of 1–6 fails, roll back (above) and send the screenshot.
