# 1.1.1 — Fuel Stage B: storage and sync optimisation (test build, NOT published)

Same storage layer (IndexedDB through the existing local-storage layer) and same sync engine; no new engine, no new
local database, no change of record IDs. Nothing is live; the production database was not changed for this stage.

## What changed
| | Before (1.1.0) | Now (1.1.1) |
|---|---|---|
| Fuel on this computer | one record of ~10.7 MB | one record per list (a week of purchases, a week of miles, a month of state mileage, notes, log …) |
| One edit writes to disk | 10.7 MB | 0.7 MB (the list it belongs to) |
| One edit keeps the window busy | ~260 ms | ~33 ms |
| Small edit confirmed as stored | ~270 ms | ~26 ms |
| Reload of all data from the database | 3.1 s | 1.0 s |
| Memory used with Fuel open | 161 MB | 72 MB |
| Upload after one edit | the changed list (0.7 MB) | the changed list (0.7 MB) — unchanged |
| State mileage | one list per year (3.4 MB) | one list per month (largest 0.76 MB) for new imports; year lists are still read |
| File name / when / who of an import | repeated on every record | stored once on the import; shown as before |
| Stored size of the same imports | 11.6 MB | 10.0 MB (−13 %) |

## Real tests (isolated test database, owner's real files; evidence kept outside the repo)
| Test | Result |
|---|---|
| Profile written by 1.1.0 opened by 1.1.1: record split into 38 lists, every list identical by checksum | pass |
| Second start: nothing to split | pass |
| Totals after split, after 5 edits and after a full reload | equal to the reference |
| Roll-back: 1.1.0 on the same profile, then 1.1.1 again | reference totals both times, nothing waiting or refused, no stale lists |
| Clean import of all files with 1.1.1, second PC, view-only, hidden | 21 of 21; all reference totals equal |
| State mileage per month after import | equal to the reference month figures; 6,255 records |
| Storage suite (restart, leave page, crash, kill, failed local write, failed write + no connection) | pass, except the Stage A item below |
| Two windows of the app in one browser | a save in one reaches the other (only that list) |
| Older Fuel suites t997 / t998 / t999 | output identical to 1.1.0 |
| Start-up smoke test | no errors |
| Optional database step "existing state mileage per month" and its rollback (test database only) | records identical by checksum before, after and after rollback |

## Known limits
- Still open from Stage A: a small single edit can be lost if the browser is killed in the same instant (upload queue; Stage C).
- The purchases of one week are one list; an edit to one line uploads that week (about 0.7 MB for a busy week).
- A PC that still runs 1.1.0 or older does not show state mileage filed per month, and shows no file name for records
  written by 1.1.1. Purchases, miles and all totals are the same on both.
- A browser without IndexedDB cannot hold the whole Fuel data (same on 1.1.0): it shows only part of it.
- Changes made in the Fuel window are no longer reverted by Ctrl+Z; corrections and import undo in the Fuel window are unchanged.

## Not done
The full regression has not been run (planned for Stage I).
