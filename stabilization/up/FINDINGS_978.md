# 1.0.978 – Fuel window fixes (test build, not published)

Reported by the owner on 1.0.977:

| # | Report | Cause | Change |
|---|--------|-------|--------|
| 1 | A Relay `report.csv` was "not saving, no confirm, not auto detecting" | The file is a second Relay layout (one row per product: Driver Card, Transaction Date, Transaction ID, Product, Product total price …). The app only knew the "All Transactions" layout, so it fell back to the manual column-mapping step with no source chosen. | The layout is recognised by its column names and goes straight to the check-and-confirm step. Same identity as the other layout (`P|Relay|<transaction id>/<product>`), so a purchase in both reports is saved once. |
| 2 | Drag and drop should work right away | There was no drop handling on the Fuel window. | A file dropped anywhere on the Fuel window opens the import and is read at once. View-only accounts get the normal "view only" message. |
| 3 | Dates should not go past the current week | Next had no upper limit and a remembered period was restored as it was. | The newest period is the one that holds today (week, month, custom). Next is greyed out there; a remembered or typed future period is pulled back. |
| 4 | Audit Finding too wide; should save each time | The column had no width and took all free space. A dragged width was only saved at the next redraw. | Audit Finding is 210 px, Report Note takes the free space (full finding text stays in the tooltip). A dragged column width is saved when the mouse is released. |

Not changed: stored fuel records, mileage history, sync, the database. No server or database change is needed.

## Tests (stand-in cloud only)

| Suite | Result |
|---|---|
| New 978 suite (N01–N20) | 20 pass, 0 fail |
| Fuel + Samsara, Samsara mileage, Relay, Fuel 976, Fuel windows | 13, 24, 44, 38, 12 pass – 0 fail |
| Sync audit, saves, multi-user | 15, 13, 3, 33 pass – 0 fail |
| Notes / pickers / layers / read-only / inspection documents, both looks | all pass |
| Mileage suite | 54 pass, 4 fail (M01, M08, M27g, M32 – suite is hard-wired to Dec 10, same as on 1.0.977) |
| Lock checks on the stand-in | S16 and G3f fail – the stand-in has no lock functions, same as on 1.0.977 |

Limits: the drop was tested with the browser's own drop events inside the test browser, not with a mouse dragging a
file from Windows Explorer.

## Published

Published as 1.0.978 on the owner's instruction. The served file equals the tested file (fingerprint in `live/version.json`).
