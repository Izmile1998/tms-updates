# 1.0.998 — Fuel: units marked "not ours" no longer raise warnings (published)

## What changed (for a unit marked "not ours")
| | Before (1.0.997) | Now (1.0.998) |
|---|---|---|
| Counted in the Report and every total | yes | yes (unchanged) |
| Condition column | "Need to check" | grey "Not ours" label |
| Audit Finding column | "Unit not matched" | – |
| "purchase to verify" note | raised | not raised |
| "truck to check" card | raised | not raised |
| Bottom count | counted under "need to check" | counted under "normal" |
| Row position (sorted by Condition) | at the top | with the normal rows, by unit number |
| Stored data and marks | — | unchanged; no Condition is saved for such a unit |

Real trucks keep all their warnings.

## Real test (private copy, owner's own files, not production)
- Same files loaded on 1.0.997 and 1.0.998 through the app's own importer; a saved automatic "Need to check" for the unit was added on both, as on the live data.
- Month totals (lines, gallons, retail, discount, discounted price, card total, miles): identical on both builds.
- All 11 weekly totals: identical on both builds.
- 1.0.997: warnings shown as in the table. 1.0.998: none of them; other rows unchanged; no page errors.
- Start-up smoke test: no errors.

## Published
Live on main as 1.0.998 (commit 6fbc9d8). Live file checked byte for byte against the built file; 42 of 42 protected lines restored; release notes 489 → 490.
