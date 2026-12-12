# 1.1.2 — Fuel Stage C: financial sync and import safety (test build, NOT published)

Same sync engine and same upload queue. Nothing is live; no production database change is needed for this stage.

## What changed
| | Before (1.1.1) | Now (1.1.2) |
|---|---|---|
| Edit stored on the PC, browser killed before the upload queue reached the disk | lost at the next sign-in (replaced by the database copy) | found at the next sign-in and uploaded |
| Import killed in the middle of the upload | part of the file could stay un-uploaded and be replaced | the upload is completed after reopening |
| Two people correct the quantity of the same purchase at the same moment | one correction could be filed under a new id (detached) or dropped | both are kept under that purchase; the case is listed for review |
| Amounts / quantities / miles changed by two people (netC, retailC, discC, feeC, qtyK …) | not known to the engine as money fields; newest save could replace the other without a review | the saved value stays and the case is listed for review |
| Same file imported by two people at once, then "Undo import" | undo covered only the lines filed under that entry (part of the file) | undo covers the whole file |

```
Before:  edit → stored on PC ✔ → upload queue (browser storage, written late) ✗ kill → sign-in replaces local copy → edit gone
Now:     edit + "not uploaded yet" note → one transaction in the local database ✔ → kill → sign-in finds the note
         → engine's own restore step re-bases the list on the database copy → uploaded
```

## Real tests (isolated test database, two separate browsers = two employees, owner's real files)
| Test | Result |
|---|---|
| Same Relay file imported by two people at the same moment | every line once in the database; both show the same totals |
| Overlapping imports by two people at the same time (fuel + miles files), then state mileage | all 9 reference figures equal on both; no record twice; nothing waiting or refused |
| Different notes / marks by two people at the same moment | all kept, both history entries kept |
| Same purchase corrected by two people at once (first corrections, then again) | all four corrections kept under the purchase; listed for review |
| Database unreachable during a save | change kept, status line says it waits; uploaded when reachable |
| Offline changes while the other person changes the same week | all changes on both computers |
| Same change sent many times; same file imported again | nothing twice ("0 new") |
| Undo of an import after a correction on one of its lines | lines void on both, database accepted it, correction and history kept; re-import returns to the reference |
| Undo of a file whose lines are split between two people's import entries | whole file undone (1,785 lines) on both; re-import returns to the reference |
| Import killed 0.5 s / 1.2 s / 2.0 s / 3.5 s after the file was dropped | after reopening the file is completely in the database every time; nothing waiting |
| Small edit, browser killed in the same instant (failed in Stages A and B) | pass: found and uploaded after reopening |
| All files imported a second time (21 checks) | 21 of 21 |
| Older Fuel suites t997 / t998 / t999 | output identical to 1.1.0 |
| Start-up smoke test | no errors |

Totals: two-people suite 21 of 21, undo/kill suite 12 of 12, storage round 7 of 7.

## Known limits
- When two people import the same file at the same moment, the import list shows one entry per person for that file
  (one of them may show no lines). Totals are correct and undo covers the whole file.
- An import of several weeks is not one database transaction; it is made complete by resuming after an interruption.
- Power loss of the whole computer cannot be tested here.

## Not done
The full regression has not been run (planned for Stage I).
