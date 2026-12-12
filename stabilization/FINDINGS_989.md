# 1.0.989 - Fuel: one sort arrow, link only on the value, Condition box on selected rows (published)

## What changed
1. **Sort mark.** A sorted Fuel column showed two marks (Fuel's arrow and the triangle of the app's shared table sorter).
   Cause: the shared click-to-sort for plain tables also acted on Fuel tables, on top of Fuel's own sort. Besides the
   second mark, the two could disagree - the arrow said ascending while the rows were in descending order.
   Now the shared sorter leaves Fuel's sortable tables alone; Fuel shows one small white arrow right after the header
   text (up = ascending, down = descending). The arrow is drawn outside the text flow, so the column width and the
   header text position do not change. Unsorted columns show no mark.
   The small odometer table on State Mileage (no sort of its own) keeps the shared sorter and shows the same single arrow.
2. **Chains window** had the same double mark (its own mark plus the shared one). Fixed the same way. No other window has it.
3. **Link area.** Fuel cost, MPG and Audit Finding were clickable over the whole cell. Now only the value itself is.
   Clicking the empty part of the cell selects the row.
4. **Selected rows.** With several rows selected, pointing at the Condition box turned it white (white text on white).
   Now it gets a light outline and stays readable, light and dark.

| | Before (1.0.988) | Now (1.0.989) |
|---|---|---|
| Marks on a sorted Fuel column | 2 at times | always 1 |
| Arrow agrees with row order | not always | always |
| Header text moves when sorted | up to 6.5 px | 0 |
| Fuel cost hand/underline on the empty part of the cell | yes | no |
| Condition box on selected rows when pointed at | white box | readable |
| Other windows with a double mark | Chains | none (26 windows, 461 header clicks) |

## Tests (test build, stand-in cloud)
- New checks: 39 pass / 0 fail on 1.0.989; the same list on 1.0.988: 14 pass / 21 fail (the faults reproduced).
- State Mileage: the test data has no state mileage rows, so only its small odometer table was checked there.
  The big State Mileage table uses the same header code as Report and Purchases.
- Start-up smoke check: clean.
- Not run: full regression gate, Supabase test branch.

## Later checks on the same build
- Delete-truck checks from 1.0.988: 23 pass / 0 fail.
- Row-menu checks: 24 pass; 2 differ only because the menu has the extra Delete truck item (intended, same as on 1.0.988).
- Truck-window unsaved-changes checks: 6 pass / 0 fail.

## Published
Live files on main replaced with 1.0.989 (restored lines 42/42, release notes 480 -> 481, served file identical to the built file). No database or server change.
