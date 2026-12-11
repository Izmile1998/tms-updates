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

See the report sent to the owner for the counts of the run on this build. New suite: 20 checks (N01–N20) – recognition,
totals against a separate calculation, saved once, second import adds nothing, same purchase in the other Relay layout
adds nothing, drop, view-only drop, period limit in all three modes, column widths.

Limits: the drop was tested with the browser's own drop events inside the test browser, not with a mouse dragging a
file from Windows Explorer.
