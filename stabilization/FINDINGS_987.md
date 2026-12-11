# 1.0.987 — published

Fuel: the values in the table rows are centred under their headers (the headers were centred in 1.0.984).

| Tab | Before (1.0.986) | After (1.0.987) |
|---|---|---|
| Report | 735 of 738 cells not centred (text left, numbers right) | 56 not centred, all of them texts too long for their column (shown with "…") |
| Purchases | 4,102 of 4,704 cells not centred | 431 not centred, all too long for their column |
| State Mileage | same rule applied; the test data has no rows on this tab, so it was not measured | – |
| Print | – | unchanged (the print document differs only in the printed time) |

One style rule was added; no program logic, data or database change. Sign-in smoke test clean, no script errors.

## Not run

- The Fuel regression suites and the full gate (style-only change).

## Mileage decimals (question from the owner, no change made)

Miles in the Fuel report are end odometer minus start odometer from the saved daily readings, and those readings
are saved as whole miles. The Fuel screen already shows two decimals whenever a value has them. Showing fractions
would mean saving the readings with decimals, which is a change to the mileage system and needs the owner's decision.

## Published

Published to live on Dec 11. Publish checks: 42/42 protected lines restored, name set unchanged, release notes 478 → 479
with the old entries untouched, sign-in smoke test clean, served file identical to the built file.
Decimal miles: skipped on the owner's instruction, no change.
