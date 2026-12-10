# 1.0.976 (test build, not published): one Fuel window

Fleet ribbon: `Fuel Purchases` + `Fuel Reports` become one `Fuel` button. It opens one PCS window with three tabs:
Report (default), Purchases, State Mileage. The layout is the owner's approved Fuel Audit V9 design, placed inside a
normal PCS window. No company fuel figures, driver names or report files are in this repository or in the app file.

## What changed in the app

| Area | Before (1.0.975) | Now (1.0.976) |
|---|---|---|
| Ribbon | two buttons, two windows | one `Fuel` button, one window, three tabs |
| Old links | `fuelpurchases`, `fuelreports` | still work: they open the Purchases / Report tab of the same window |
| Storage | fuel store holds `purchases`, `mileage` | same two lists untouched + new lists in the same store: `wk<year>` (weekly summaries), `led<year>` (imported transactions), `mil<year>` (imported mileage), `fbatches` (import batches), `fnotes` (explanations), `flog` (audit trail) |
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

## Tests (isolated stand-in cloud, two test computers; production not touched)

| Suite | Result |
|---|---|
| `t976` – the 30 checks from the brief + 8 extra | 38 of 38 |
| `t976ui` – window behaviour, per-user settings, undo, rollback to 1.0.975 | pending |
| Sync audit S0–S17, save/repro, Estimates multi-user, safety | pending |
| 1.0.974 suites (layers, pickers, notes, read-only) + 1.0.975 documents, Classic light and Modern Compact dark | pending |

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

- State Mileage shows only records entered or imported in PCS. PCS has no Samsara state-by-state mileage feed, and
  weekly totals are never spread across states.
- The original PDF is not stored; the batch keeps its file name, size and SHA-256 fingerprint.
- Audit thresholds are fixed constants (listed in the guide), not yet editable in Settings.
- One weekly summary of ~60 trucks is about 21 KB in the fuel store (about 1.1 MB per year, one list per year).

## Rollback

- Data: Fuel → Import history → Undo marks the batch void (kept, auditable). No SQL.
- App: republish the previous production file under the next build number (same steps as `PUBLISHED_1.0.975.md`).
  Tested: 1.0.975 running on the same data and saving a fuel purchase leaves the new lists untouched in the cloud,
  and they are back when the new version is opened again.
