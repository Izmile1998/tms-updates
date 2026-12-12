# 1.1.0 — Fuel Stage A: data protection (test build, NOT published)

Stage A of the Fuel stabilization. Nothing is live; the production database was only read.

## What changed
| | Before (1.0.999) | Now (1.1.0 + database proposal A1) |
|---|---|---|
| Fuel lists in the 6-hourly server backup | not included | every changed Fuel list is copied; the newest copy of each list is never pruned |
| Restore of Fuel from backup | no procedure | tested procedure, with a safety copy of the present state first |
| Fuel permission checked by the database | no (only in the app) | yes: view-only accounts cannot write, hidden accounts cannot read |
| Records disappearing / list emptied or deleted / imported amounts overwritten / history log rewritten / many records voided at once | accepted by the database | refused by the database (single corrections and import undo still work) |
| "Saved" after a Fuel change | reported at once | reported after this computer has really stored it; for imports and undo, after the database confirmed it |
| Fuel history log | a later entry for the same record could replace the earlier one | every entry is kept |
| Where Fuel is stored on the computer | existing IndexedDB layer | unchanged (no new storage engine) |

## Real tests (isolated test database, owner's real files, private evidence kept outside the repo)
| Test | Result |
|---|---|
| Database rules called directly as master / edit / view / hidden account | 47 of 47 pass |
| Real app on the test database: import of all files, second PC, view-only, hidden, files imported twice | 21 of 21 pass; all reference totals equal; second import adds 0 records |
| Same run with 1.0.999 against the new database rules (older PCs) | 20 of 21; nothing blocked or stuck. The one miss is the history-log defect that 1.1.0 fixes |
| Backup, simulated loss on 7 lists, restore | all Fuel lists identical to before the loss (checksum) |
| Backup pruning after 14 days | newest copy of each Fuel list kept |
| Local storage: content, restart, leaving the page, renderer crash, failed write, failed write + no connection | pass |
| Import-type save, browser killed immediately | nothing lost; "saved" came after the database confirmed (about 0.6–0.7 s) |
| Small single edit, browser killed 0.3 s / 3 s later | nothing lost |
| Small single edit, browser killed at the same instant | that one edit can still be lost (see limits) |
| Older Fuel suites t997 / t998 / t999 | output identical to 1.0.999 |
| Start-up smoke test | no errors |

## Known limits
- A small single edit whose upload has not finished can be lost if the browser is killed in the same fraction of a second. The fix belongs to the upload queue (Stage C).
- "Storage full" could not be forced in the test browser; the failed-write path was tested by making the write fail.
- Power loss of the whole computer cannot be tested here.
- Small edits are now confirmed after about 0.3 s instead of instantly.

## Not done
The full regression has not been run (planned for Stage I). Database proposal A1 is not applied to production.
