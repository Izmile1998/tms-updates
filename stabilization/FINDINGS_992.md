# 1.0.992 (published)

## What changed (Fuel import)
1. **Unit number is read out of a vehicle name.** "Ryder Unit#207327", "Unit 285865 (Ryder)", "Subunit 527281 (Ryder)"
   are matched to trucks 207327 / 285865 / 527281 Sub. Rule: used only when the text as written is not a PCS truck and
   it holds exactly one number. In a mileage file the number is kept even when PCS has no such truck (shown as "not
   in the truck list"); in a purchases file the text stays as written unless the number is a PCS truck.
2. **A mileage file may carry a Month column** ("Sep 2026", "2026-09", "9/2026"). Each row is saved for its own
   calendar month; no period has to be typed in. A month figure is never split into weeks.
3. **A state-mileage workbook is recognised when dropped in**: unit + state + miles and no fuel quantities = mileage;
   in a workbook with several sheets the one with a Month column is picked. Everything can still be changed by hand.

| | 1.0.991 | 1.0.992 |
|---|---|---|
| State-mileage workbook dropped into Fuel | offered as "Fuel purchases", first sheet, Date required | "Mileage", month-by-month sheet, month per row |
| "Ryder Unit#1003" in the unit column | not matched to truck 1003 | matched to truck 1003 |
| Mileage file with a Date column / with no date at all | dated per day / period asked | same as before |

## Checks (real runs, made-up fixture data)
- New import suite: 18 pass, 0 fail (on 1.0.991: the workbook is not recognised, 2 of 3 fail as expected).
- The owner's own report was read through privately up to the review step (nothing saved): all rows read,
  0 errors, totals equal a separate count per month. No figures from it are kept in this repository.
- Saved odometer history and last readings are byte-identical before and after import and undo.
- Earlier Fuel suites and start-up smoke on 1.0.992: see the report in the session.
- Not run: full regression gate, Supabase test branch.

## Published
Live on main as 1.0.992 (commit 436a44c). Served file compared byte for byte with the prepared file: same. Earlier Fuel suites on 1.0.992: 11/0, 20/0, 39/0, 23/0, 7/0; smoke clean.
