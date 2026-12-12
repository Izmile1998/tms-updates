# 1.0.990 - Fuel: change Condition for all selected trucks; header width (test build)

## What changed
With several rows selected in Fuel > Report, choosing a Condition on one of the selected rows now changes all the
selected rows. Before, only the row whose box was clicked changed.

- The list shows a first line "Change N selected trucks" when it will apply to several rows.
- One save and one history-log entry for the whole change (who, when, which trucks really changed).
- A message "N selected trucks are now X" with Undo for 10 seconds; Undo puts every truck back as it was.
- "Reset to automatic" also applies to all selected rows.
- The Condition box of a row that is not part of the selection still changes only that row.
- If the save fails, nothing changes on screen.

| | Before (1.0.989) | Now (1.0.990) |
|---|---|---|
| 5 rows selected, Condition picked on one | 1 row changes | all 5 change |
| Saves / log entries for 5 rows | 5 separate clicks | 1 |
| Undo | no | yes, 10 seconds |

## Tests (test build, stand-in cloud)
- New checks: 20 pass / 0 fail on 1.0.990 (one extra check skipped: needs rows that all share a condition).
  The same first steps on 1.0.989: only one of the five rows changed (fault reproduced).
- Covered: drag-select, list header, all rows change, no other row changes, one log entry, Undo, mixed conditions,
  reset to automatic, non-selected row, single row as before, Esc, failed save, second PC after sync, dark mode,
  read-only user, no script errors.
- Start-up smoke check: clean.
- Not run: full regression gate, Supabase test branch.

## Header width (added to the same build)
- With no rows ("No trucks match") the header stopped short of the window and showed the columns at their saved
  widths. Cause: the empty line spanned one column more than the table shows (a hidden column was counted), which
  created an extra invisible column that took the free space. The empty line now spans exactly the shown columns.
- A column could be dragged down to 36 px, narrower than its header text. Now the limit is the header text plus room
  for the sort arrow; widths saved earlier below that limit are widened to it when the table is drawn.

| Owner's case (Condition saved at 50 px, Audit Finding at 60 px) | Before (1.0.989) | Now (1.0.990) |
|---|---|---|
| Header text cut | Condition, Audit Finding | none |
| No rows: header ends at | 1011 of 1258 px | 1258 of 1258 px |
| Narrowest "Fuel cost" can be dragged | 36 px (text is 51 px) | 86 px |

Limit: the minimum protects the header text. Cell text in a column dragged to its minimum can still be shortened with "...".
