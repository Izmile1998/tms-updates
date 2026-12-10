# 1.0.976 (test build, not published): one Fuel window

Fleet ribbon: `Fuel Purchases` + `Fuel Reports` become one `Fuel` button. It opens one PCS window with three tabs:
Report (default), Purchases, State Mileage. The layout is the owner's approved Fuel Audit V9 design, placed inside a
normal PCS window. No company fuel figures, driver names or report files are in this repository or in the app file.

## What changed in the app

| Area | Before (1.0.975) | Now (1.0.976) |
|---|---|---|
| Ribbon | two buttons, two windows | one `Fuel` button, one window, three tabs |
| Old links | `fuelpurchases`, `fuelreports` | still work: they open the Purchases / Report tab of the same window |
| Storage | fuel store holds `purchases`, `mileage` | same two lists untouched + new lists in the same store: `wk<year>` (weekly summaries), `led<Monday date>` (imported transactions, one list per week), `frdrv` (Relay driver links), `mil<year>` (imported mileage), `fbatches` (import batches), `fnotes` (explanations), `flog` (audit trail) |
| Sync | PCS sync engine | the same engine. The new lists are ordinary keys of the existing fuel store, so they use the same outbox, version checks, record-level merge by `id`, offline recovery and "never delete" rule. No second sync engine, no private database |
| Database | – | no schema change, no migration, no SQL |
| Permissions | per ribbon button name | the `Fuel`, `Fuel Purchases` and `Fuel Reports` settings are all honoured; view-only accounts can browse but every save is refused by the window itself; hidden accounts get no button and no window |
| Personal settings | – | last period, hidden columns, column widths per user (`fa9prefs:<company>:<user>`); window size/position through the normal PCS window memory |
| Sample data | V9 prototype had sample trucks and purchases | none. The window is empty until real records are imported or entered |

Import is done by a person in the window (weekly PDF, CSV, Excel, manual). Nothing is imported automatically, an
update never repeats an import, and importing the same weekly report twice adds nothing (content fingerprint).
Undo marks a batch void; records are never deleted. A weekly summary never creates purchase lines, vendors, cards,
state splits or odometers; where detailed transactions exist for the same week only the not-itemised remainder of
the summary is counted.

Audit rules (shown in the window's guide): low / high purchase MPG, cost per mile, 100+ miles with no fuel, fuel with
no mileage, unusually large weekly or single purchase, a truck marked inactive that has activity, a row the source
report itself flagged. Original report condition and note are kept next to the recalculated values.

## Relay fuel-card files and mileage (added Dec 10)

| Area | Before | Now |
|---|---|---|
| Relay "All Transactions" CSV | columns had to be mapped by hand | recognised by its column names; goes straight to the check screen |
| One transaction with several products | – | one line per product (Diesel, DEF, Reefer, fee). The transaction total is kept for checking and never added again |
| Identity | file row | `Relay` + Relay transaction id + product, kept as text. The same transaction cannot be saved twice, from any copy of the file, by any number of people |
| Two computers, same file, same moment | every line was stored twice (general PCS rule: "two new records with one number are two records") | fuel import lists only: same provider transaction id = same record, the copy already in the cloud is kept. Work orders and all other lists keep the general rule |
| Dates | – | week = Relay work date (the day at the fuel station). The original time stamp is kept on every line; lines that are another day in Eastern time are counted on the check screen |
| Relay drivers report | – | recognised automatically. Links Relay Driver ID → PCS driver once: automatic when the name fits one PCS driver or two of name / e-mail / phone agree; everything else waits for a person. Never changes a driver, truck or assignment |
| Purchase lists | one list per year | one list per week (`led<Monday>`), same store, same sync |
| Miles for MPG and cost per mile | only from imported mileage or a weekly report | when a truck has neither, from the odometer readings PCS already saves daily from its Samsara connection: last reading of the period − last reading of the day before. Missing reading, backwards reading, impossible jump, or no movement although fuel was bought → N/A with the reason. Never today's odometer, never an estimate |
| State Mileage with no records | "no state mileage recorded" | says why (the existing Samsara connection has no miles-by-state feed) and lists the odometer readings used per truck |
| Weekly report with the wrong week | – | flagged when its fuel totals equal, to the cent, the Relay transactions of another week. Nothing is moved automatically |
| Coverage | – | the report names the providers on file ("Relay only"); it does not claim to be all company fuel |

No Samsara call, token, polling loop or mileage table was added: the Fuel window only reads the history PCS already has.
No database change.

## Mileage reports: Odometer | Distance | By State (added Dec 10, module `p27_mileage976.py`)

Maintenance Reports → Mileage. The existing Mileage History button now opens a row `History  Odometer | Distance | By State`
above the existing History row. Nothing was added to the main toolbar.

| Area | Before | Now |
|---|---|---|
| Odometer view | the Mileage screen | the same screen, drawn by the same code. Checked state by state against the previous build: identical |
| Distance view | – | miles driven per truck for a day, week (Monday–Sunday), month, quarter, year or any two dates; previous / next arrows; totals per leasing group and for the fleet; optional start / end odometer columns |
| By State view | – | `Unit | Driver | one column per state | Total`, leasing filter, truck / driver search, sorting, fixed header and Unit column, all states or only those with miles. Shows only real state-mileage records (the ones under Fuel → State Mileage); with none on file it says so |
| Miles of a period | (Fuel window only) | one calculation, `PCSMILE.calc`, used by this window and by the Fuel window: last saved reading on the last day − last saved reading on the day before the first day |
| Missing / wrong readings | – | missing boundary reading, reading going backwards (reset, correction), or a jump above 1,500 miles per day → "N/A" with the reason. Today's odometer is never subtracted from an arbitrary old reading |
| Unfinished period | – | marked "period not finished – miles to date" |
| Trucks | – | identity is the PCS truck number the history was saved under. A truck that changed leasing group is counted once; a truck that is inactive today keeps its history; nothing is added to or merged in the Truck Database |
| Collapse | Odometer: returns to Today (unchanged) | Distance / By State: controls hidden, view and period kept |
| Exports | Copy table / list / picture per card | Odometer unchanged. Distance cards: the same three. Distance and By State: an Excel file with every truck (VIN, leasing company, dates, readings or state columns, totals, data source, missing note). Print carries the view and period |
| Writes | daily history record by the existing job | the new views write nothing: no history write, no Truck Database write, no cloud write, no timer, no network request |

What was not touched: the automatic odometer update from Samsara (`fmBgTick` / `fmAutoApply`), the daily history record
(`snap`), the 800-day retention, the sync and merge rules, the database. The only edit to existing code is one line that
makes the existing date field available to the new row.

Samsara: PCS reaches Samsara only through the existing gateway route `/samsara/<company>/live` (current odometer per
vehicle; the token stays on the gateway). That route has no history and no state miles. The official Samsara API has both
(`/fleet/vehicles/stats/history` with `obdOdometerMeters,gpsOdometerMeters`, token scope "Read Vehicle Statistics";
`/fleet/reports/ifta/vehicle` and the IFTA detail job, token scope "Read IFTA (US)"), but they need two new read-only
routes on the gateway and a token that has those scopes. Not built, not requested; proposal with the owner.

## Tests (isolated stand-in cloud, two test computers; production not touched)

| Suite | Result |
|---|---|
| `t976` – the 30 checks from the brief + 8 extra | 38 of 38 |
| `trelay` – the owner's two Relay files, drivers report and five duplicate files: totals to the cent, repeat import, two computers at once, mixed Diesel/DEF, driver and truck matching, odometer mileage and its N/A cases, week boundaries, wrong-week summary, failed save, cloud outage + reload, view-only | 44 of 44 |
| `t976ui` – window behaviour, per-user settings, undo, rollback to 1.0.975 | 12 of 12 |
| `tmile` – Mileage reports, with the company's saved odometer history (read-only copy) in the stand-in cloud and a stand-in Samsara gateway answering with the real Dec 9 and Dec 10 readings: automatic odometer update, daily history record, history sync, Odometer view identical to the previous build in 10 states, the four toolbar icons, expand / collapse, every period type against an independent re-calculation, both requested weeks, By State, leasing filter, search, sorting, truck identity, missing readings, resets and jumps, inactive trucks, Samsara not answering, Refresh, Excel / Copy / Copy picture / Print, Fuel ↔ Maintenance figures, both looks, small window, two computers, restart, updates continuing after the window is closed, history before = after | 58 of 58 |
| Fuel suites again after Fuel was switched to the shared calculation (`trelay`, `t976`, `t976ui`) | 44, 38, 12 – all pass |
| Sync audit S0–S17, save/repro, Estimates multi-user, safety | all pass except the two work-order lock checks (S16, G3f), which fail the same way before this work: the stand-in cloud has no lock function |
| 1.0.974 suites (layers, pickers, notes, read-only) + 1.0.975 documents, Classic light and Modern Compact dark | all pass |

History protection, measured: every day before the test day had the same fingerprint before and after the whole run
(36 days, 2,362 readings, 67 trucks, first Nov 2), equal to the fingerprint computed in production; the new views made
0 writes to the history and 0 Samsara requests. Sync of the history behaves the same as in the previous build (three
two-computer scenarios compared).

Faults found by these tests and fixed: two computers importing the same file at the same moment stored every line
twice; the view-only guard blocked browsing; a hidden column was only remembered at the next redraw; four team trucks
were wrongly marked "odometer jump"; a truck with fuel and a frozen odometer showed 0.00 MPG instead of N/A.

The 30 checks: one Fuel button · old button gone without data loss · PCS window manager · three tabs · existing
records present · 63 rows · the three reference totals to the cent · reconciliation difference visible · no
placeholder records · re-import adds nothing · historical driver names kept · no duplicate trucks · truck statuses
and every non-fuel record unchanged · detailed transactions in a summarised week not double counted · missing
discounts/fees shown as unknown, not 0 · explanations never change totals · two users at the same moment · refused
and failed saves not shown as saved · PCS sync still works · the 16 other Fleet buttons · light/dark in both looks ·
760×480 window · last row reachable · spreadsheet print with every truck · view-only and hidden accounts · no
listeners or elements left after 8 open/close cycles · update does not repeat the import · a change waiting to
upload survives the update.

## Limitations

- Mileage → Distance: a period is available only when a reading was saved on its last day and on the day before its
  first day. History starts Nov 2, 2026 and has no record for Nov 21 and Nov 22, so periods that start on Nov 23 or
  before Nov 3 show N/A. A reading is the last one saved that day while PCS was open somewhere, not midnight exactly.
- Mileage → By State has no figures until state-mileage records exist (entered or imported under Fuel → State Mileage,
  or the Samsara state report once the gateway can read it).
- Ask AI works as before (on the Odometer view); it was not taught the two new views.
- State Mileage shows only records entered or imported in PCS. PCS has no Samsara state-by-state mileage feed, and
  weekly totals are never spread across states.
- Odometer miles use the reading saved while PCS was open (last one of the day), not exactly midnight; a day with no
  saved reading at a period boundary makes that period N/A. Exact history and state miles need one new read-only route
  on the existing gateway (proposal with the owner; not built).
- Relay e-mail ingestion is designed only (server side); nothing is enabled and no mailbox is touched.
- Only providers that were imported are in the figures; the report names them.
- The original PDF is not stored; the batch keeps its file name, size and SHA-256 fingerprint.
- Audit thresholds are fixed constants (listed in the guide), not yet editable in Settings.
- One weekly summary of ~60 trucks is about 21 KB in the fuel store (about 1.1 MB per year, one list per year).

## Rollback

- Mileage reports only: build without `p27_mileage976` (one module, no data, no migration). The saved view choice is one
  entry in the browser's own storage and is ignored by older builds.
- Data: Fuel → Import history → Undo marks the batch void (kept, auditable). No SQL.
- App: republish the previous production file under the next build number (same steps as `PUBLISHED_1.0.975.md`).
  Tested: 1.0.975 running on the same data and saving a fuel purchase leaves the new lists untouched in the cloud,
  and they are back when the new version is opened again.
