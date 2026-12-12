# 1.1.4 – Stage E: State Mileage, and Stage F: Samsara restrictions (test build, not published)

## Stage E
| | Before (1.1.3) | Now (1.1.4) |
|---|---|---|
| Which periods exist | not shown | "On file:" buttons – every month, complete quarters and years, and every run of months without a hole |
| Week or part of a month selected | empty grid, "Mileage on 1 of 30 days" | explanation: one figure per truck, state and month; PCS does not estimate or divide it; choose a whole month |
| Period partly covering a month | that month silently missing | note "Not included: Aug 2026 – only part of that month is selected" |
| After importing a state file | jumped to the week of the first record | the period on screen stays |
| Daily / weekly state files later | would be added on top of the monthly figures | a month that has monthly records never adds dated records to it; a week shows only dated records |
| Figures | as imported | unchanged: stored and shown at the file's 0.1 mile |

### Reconciliation with the original workbook (independent script, decimal arithmetic)
* 6,255 lines in "Monthly detail" = 6,255 records in the database; every truck / month / state group has the same figure.
* Aug 675,475.3 · Sep 852,183.4 · Oct 965,014.5 · Nov 851,039.4 · total 3,343,712.6.
* The workbook's own grand total is 3,343,716.1 (3.5 more). Cause: the workbook's summary sheets were totalled before
  rounding, the detail lines after rounding to 0.1. 182 of the 280 truck-month cells differ from the sum of their
  detail lines, none by more than 0.6 mile; the differences add up to exactly 3.5. Nothing was adjusted.

### Tests
tE: 19 of 19 on 1.1.4 (1.1.3 fails the two behaviour checks, as expected). tD (Stage D): 32 of 32 on 1.1.4.

## Stage F
* The Fuel module contains no call to Samsara (0 matches) and asks the host for no odometer.
* Samsara patches of the app (p27, p28, p36) are byte-identical to 1.0.999; the three Samsara/odometer functions of the
  built page have unchanged bodies; `db:mileHist` and `db:truckLast` code is untouched (same reference counts).
* No server function was deployed or changed in this task. One timer was added in 1.1.2 (local "not uploaded yet"
  sweep, every 4 s, no network request of its own).
* Manual imports kept: Samsara Truck Mileage file and State Mileage file.
