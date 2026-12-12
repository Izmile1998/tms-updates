# 1.0.994 (published)

## What changed (Fuel > Report: miles only from the uploaded miles file)
The owner's decision: the Fuel window reads no truck odometer and asks Samsara nothing. Miles of a truck in a period
are the sum of the day figures uploaded for that truck in that period, and nothing else.

1. **Miles file reader.** A sheet with a Vehicle column, one column per day and a Total miles column is recognised and
   imported at once when dropped on the Fuel window (or chosen with Import), with no confirm step. One record per truck
   and day. The unit is the number inside the vehicle name. The "FLEET TOTAL" row is not imported; if it is higher than
   the listed trucks added up, the result says so. If a truck's day columns do not add up to its Total (more than
   export rounding), the result says so.
2. **Replace, never add.** A newer file replaces the figure of the same truck and day; the old value stays in the
   record's history. The same file again changes nothing. Undo puts the earlier figure back.
3. **Not a PCS truck.** Such a vehicle goes to Needs review like an unknown fuel unit. Its miles stay out of the totals
   until it is matched.
4. **Removed from Fuel:** the saved-odometer source, the live Samsara question, the old weekly-report miles and the "S"
   badge. State Mileage files feed only the State Mileage tab.
5. **Chips.** "Miles through <day>" and "Fuel through <day>" replace the "week in progress" guess. A period without a
   miles file shows "No miles file for this week · Upload"; Miles, $/mi and MPG show "–". MPG and cost-per-mile
   findings apply only when miles and fuel both cover the whole period.
6. **$/mi.** The "High cost per mile" finding uses the same cost as the $/mi column (fuel cost incl. DEF and fees).
7. Old weeks: nothing is deleted. A past week shows miles once a file covering it is uploaded.

| | 1.0.993 | 1.0.994 |
|---|---|---|
| Where Report miles come from | imported mileage records, else saved odometer readings, else a live Samsara question | the uploaded miles file only |
| Fuel module: uses of the odometer / Samsara bridge | 9 | 0 |
| Bridge functions given to the Fuel window for odometer / Samsara | 4 | 0 |
| Miles file dropped on the window | Import dialog with mapping steps | imported at once, message with Undo |
| Same days in week view and month view | could differ (different sources) | same records, same miles |
| State Mileage file | also counted as Report miles for a fully selected period | State Mileage tab only |
| "High cost per mile" | diesel cost only | same cost as the $/mi column |
| Where day records are stored | - | one list per week (`mdy<Monday>`), synced like the other fuel lists |

Outside Fuel the built file differs from 1.0.993 only in: the Fuel bridge (4 odometer/Samsara entries removed), the
Samsara answer no longer reloading the Fuel window, the sync rule that now also covers the new weekly miles lists, the
version number and the notes. Fleet Map, truck odometers, Maintenance Reports > Mileage, the lease invoice check,
Ask AI and the Samsara server function are untouched.

## Checks (real runs)
- New miles suite with the owner's file (kept private): 32 pass, 0 fail. The week's total, the two named trucks and
  every one of the 60 trucks equal the file; week / month / custom views agree; same file twice adds nothing; newer
  file replaces with history; Undo; unknown vehicle to Needs review and out of the totals; fleet-total and Total-column
  warnings; State Mileage records stay on their tab; Maintenance Reports > By State does not see the day records;
  second computer shows the same miles; no request to the Samsara mileage function.
- Fixture suite: 7 pass, 0 fail ($/mi finding, CSV layout, headings across New Year, state sheet not mistaken,
  Import button route).
- Earlier suites on 1.0.994: Condition 11/0, import 18/0 (one check changed by design: State Mileage is no longer
  Report miles), window/hover 11/0, multi-select 21/0, 1.0.989 suite 39/0, 1.0.988 suite 23/0.
- Start-up smoke: no script errors.
- Not run: full regression gate, Supabase test branch. The old "Samsara re-read" Fuel test no longer applies.

## Known limits
- Older Report code that is no longer used (earlier Report versions, weekly-PDF import, old Fuel Purchases form) is
  still in the file; its clean-up is a separate build.
- Column headings without a year take the year from the file name, otherwise the latest year that is not in the future.

## Published
Live on `main` (commit ea6f8e6). Live file check: 42 of 42 production lines restored, notes 485 -> 486, start-up smoke clean, served file identical to the built file.
