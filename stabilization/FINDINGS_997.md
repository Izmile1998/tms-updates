# 1.0.997 — Fuel: purchases on units marked "not ours" are counted (published)

## What changed
| | Before (1.0.996) | Now (1.0.997) |
|---|---|---|
| Purchase on a unit marked "not ours" | left out of the Report and of every total | counted in the Report and in every total |
| Purchases tab | line crossed out, not in the totals line | normal line, counted, still labelled "Not ours" |
| Note above the Report | "N lines marked not ours · $X left out" | "N lines marked not ours · $X included" |
| Report rows | no row for the unit | the unit has its own row |
| Needs review | unit kept out | unit kept out (unchanged) |
| Stored data, marks, miles | — | unchanged |

## Real test (private copy, owner's own files, not production)
- Same files loaded on 1.0.996 and 1.0.997 through the app's own importer.
- 1.0.996: 10 of 11 weeks match the owner's expected totals; one week is short by exactly the one purchase on the marked unit.
- 1.0.997: 11 of 11 weeks match (purchases, diesel gallons, retail, discount, discounted price, card total, mileage).
- Start-up smoke test: no errors.

## Known side effect
The unit's Report row shows "Need to check" with "Unit not matched", and the purchase appears under "purchase to verify", because the unit is not a truck in PCS.

## Published
Live on main as 1.0.997 (commit fe13694). Live file checked byte for byte against the built file; 42 of 42 protected lines restored; release notes 488 → 489.
