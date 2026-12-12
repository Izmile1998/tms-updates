# 1.1.5 – Stage G: speed (test build, not published)

Measured on the real test data (November: 1,781 purchase lines; Oct 1 – Dec 11: 4,177 lines), median of 5, same machine.

| | 1.1.4 | 1.1.5 |
|---|---|---|
| Monthly Purchases, drawn | 1,101 ms (1,246 ms until painted) | 45 ms (60 ms) |
| Search / sort in Purchases | 1,056 / 1,090 ms | 40 / 41 ms |
| All 4,177 lines (custom period) | 2,507 ms | 138 ms |
| Rows in the page / page elements | 1,781 / 31,088 | 67 / 1,196 |
| Selecting a row | 4.0 ms | 1.4 ms |
| Monthly calculation | 12.5 ms | 13 ms |
| Monthly Report | 55 ms | 52 ms |
| Reading all Fuel lists | 310 ms | 316 ms (now skipped when only notes, conditions, history or driver links changed elsewhere) |
| Memory in use | 120 MB | 104 MB |
| Scrolling at mouse-wheel speed (100 rows / s) | 60 fps, worst frame 29 ms | 58 fps, worst frame 45 ms |
| Dragging the scroll bar through the whole month in 2.5 s | 60 fps | 32 fps, worst frame 88 ms |

## What changed
1. The Purchases table draws only the rows around the visible part (two spacer rows keep the scroll bar, the row
   striping and the column layout exactly as before). Filter, sort, search and every total run over all lines.
   Printing writes all rows.
2. A loop that looked up every purchase for every row after each draw (about 40 % of the time) is gone; the
   "Not ours" tag is written with the row.
3. Number and date formatting uses formatters made once (same text as before).
4. When another computer changes only conditions / notes / history / driver links, this window refreshes those lists
   and keeps purchases and miles in memory (no full reload). A changed truck link or any purchase / mile list still
   reloads everything.

## Same behaviour (tG, old build vs new build, real data)
* Text of all 1,781 rows identical (hash of ids + every cell). Rows on screen at four scroll positions: same rows,
  same text, same stripe colour, same pixel position. Scroll height identical. Column widths identical (wide and
  narrow window).
* Search, product filter, sort (first = highest, last = lowest), empty message, row selection, double-click (opens
  the purchase), right-click menu, hidden column, resized column: same results.
* Selection and scroll position survive scrolling away and back, a redraw, and a change arriving from another
  computer (0 full reloads, 1 light refresh).
* Stage D (32/32) and Stage E (19/19) pass on 1.1.5.

## Differences to know
* A row that has keyboard focus and is scrolled far out of view is no longer in the page; the focus moves to the list
  so the arrow keys keep scrolling. The selected row stays selected.
* Very fast scroll-bar dragging is less smooth than before (rows are drawn while moving); normal scrolling is not.
* The browser's own "find in page" sees only the drawn rows; the Fuel search box searches all lines.
* Report and State Mileage tables are small (under 100 rows / one row per truck) and are drawn as before.
