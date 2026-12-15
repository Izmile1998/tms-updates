# 1.1.9 – Fuel: refunds, corrected and no-truck purchases, one $/mi definition (published Dec 15)

Built on 1.1.8. The Fuel module source (`fuel976.js`, `fuel976.css`) is edited in place; one new patch,
`p45_fuel119.py`, updates the text of the Metric guide. No database migration, no new table, column or function.
Records already stored are not rewritten when 1.1.9 opens them. No other PCS module is touched.

## What changed

### Import (Relay)
| Case | 1.1.8 | 1.1.9 | Source |
|---|---|---|---|
| Refund / reversal with negative gallons | row rejected ("need review"), money and gallons missing | imported as a credit: money in "Refunds and credits", gallons and discount taken back | `fuel976.js` row check ~l.883–887 |
| Credit of money only (no quantity) | rejected (diesel line) | imported, no gallons changed | ~l.882 |
| Credit with a positive gallon figure | gallons were added | money counted, gallons not counted, finding "Credit to check" | `effQtyK` l.53, `derive` l.139 |
| Row without a truck number | rejected | imported, shown in the row "Unassigned", counted in Total billed; "Assign truck…" stores the choice as a mark with who/when/history – the purchase itself is not edited | ~l.874, `assign119` l.2081, `own()` l.600 |
| Pending / declined row | skipped (a pending row could claim the transaction ID before the settled row of the same file) | skipped and reported; never claims the ID | `relayRead` l.1320 |
| Purchase already imported, Relay changed it (amount, gallons, truck or date) | silently ignored | replaced in place; the complete previous version is appended to the record's `hist` with who/when; reported as "corrected by Relay"; undo of that import restores the previous version | `diff119` l.917, ~l.899, `undoBatch` l.952 |
| Several lines of the same product under one transaction ID (line layout) | second line treated as a repeat | each kept; numbered by content, so a reordered file gives the same IDs. Only a fully identical row is a repeat | `relayReadLines` l.1340 |
| "relay driver id" column | required | not required | `RELAY_TXN` |
| Reporting date | US-Eastern day of the processing time (the import note said "work date") | Relay `work_date` = the day at the fuel station; the original processing time stamp stays on every line. One constant (`DATE119`) switches back | l.1295, `relayRead` l.1323, `own()` l.600 |
| Days a file covers | first–last purchase day | the same by default; the import message names the days and offers "Check export dates…"; the "Fuel through" chip opens the same dialog. Changes are logged, old dates kept on the file record | `range119` l.2101 |

Record identity is unchanged: `P|Relay|<transaction id>/<product>`. A record corrected to a date in another week stays
in the stored week list it was first saved in (`_sd`), so it can never exist twice.

### Calculations
| Figure | 1.1.8 | 1.1.9 |
|---|---|---|
| Total billed | every line | the same |
| Billed breakdown | Diesel · DEF (reefer inside DEF) · Fees = everything else | six categories, each line in exactly one: Diesel · DEF · Reefer · Fees · Other charges · Refunds and credits. Their sum is checked against Total billed on screen (`cat119`, l.1497) |
| Truck $/mi | everything billed to the truck ÷ miles | (diesel + DEF + fees) ÷ miles; reefer fuel and other charges are not tractor cost (l.161–162) |
| Fleet $/mi | diesel only ÷ miles (a different definition from the truck column) | "All-in $/mi" = the truck definition, summed; "Diesel $/mi" shown separately |
| Fleet MPG | sum of miles ÷ sum of diesel gallons | the same weighted formula, over trucks with **complete** miles and diesel only (l.194–198) |
| Truck with miles for only part of the uploaded days | MPG and $/mi shown as normal figures | "partial" (value in the tooltip), left out of the fleet figures |
| "Not ours", Unassigned, unknown truck | in the totals | in Total billed; never in fleet MPG or $/mi |
| No miles record vs 0 miles | "–" vs 0 | the same |
| Typed purchase that matches a Relay purchase (truck, day ±1, gallons) | counted twice without notice | still counted (nothing is removed automatically), finding + chip; "Keep both" / "Count Relay only" / "Count again" – marks with who/when and an audit entry; the typed purchase is never deleted (`manualDup119` l.129, `mdup119` l.2091) |
| Precision | integer cents and thousandths of a gallon; ratios unrounded until display | the same |

### Screen
Six header tiles, icons, compact layout and the Details dropdown are kept. Additions only: three more categories in
"Billed breakdown" (shown when not zero), one "Fleet efficiency" line in Details, "partial" cells, the "Unassigned"
row with "Assign truck…", one chip for typed purchases, three small dialogs inside the Fuel window.

## Tests (stand-in backend, owner's real files; amounts kept private)
| Test | Result |
|---|---|
| `t119` edge cases on the final build (list in `evidence/t119_1109.json`) | 49 pass / 0 fail |
| Records stored by 1.1.8 opened by 1.1.9: equal to a fresh import, nothing rewritten, repeat import = 0 new / 0 corrected | 5 pass / 0 fail |
| 1.1.8 → 1.1.9, 11 weeks: whole-import billed, diesel cost, discount, gallons, miles, line count | identical |
| Lines with a different amount, gallons, product or truck | 0 of 4,177 |
| Purchases counted on another day / week / month because of the work-date rule | 89 / 8 / 2 |
| Sum of all weekly changes; sum of all monthly changes | 0; 0 |
| Truck-week rows compared / different / not explained by a moved purchase | 980 / 14 / 0 |
| Smoke (page opens, no script error) | clean |
| Regression gate | stopped at the owner's request after 9 suites; those 9 gave the same result as 1.1.8 (same two known failures: S16, G3f). They ran on the build before the last one-line fix (the "which trucks?" filter). Not run: the remaining gate suites |

## Not verified
* That Relay's own statements use `work_date` – no Relay documentation or statement was available. In all 2,456 real
  rows `work_date` equals the local calendar day of the processing time stamp.
* The time zone of the Samsara miles file – the file carries no time zone.
* Reconciliation with a Relay statement – none provided.
* A run against the real test database (stand-in backend only).

Nothing is published. Production was not touched.

## Published
Published Dec 15 on the owner's instruction: live `main` commit 06dbeb6, `live/version.json` build 1.1.9,
sha256 7aca648c085221098a7e4e2ac10bb5e663e2fd6d9a6b70368acdd224af016461 (served file verified byte-identical).
Rollback: restore `live/` from f0ddc1e (1.1.8). No database change. The "Not verified" items above were still open.
