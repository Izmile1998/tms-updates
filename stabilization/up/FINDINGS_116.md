# 1.1.6 – Stage H: compact look (test build, not published)

Look and layout only. No figure, record, save path or sync rule was changed; every total is the same as in 1.1.5.

## What changed
1. **Summary at the top of the Report.** On screen it is a neutral light or dark surface with a slim yellow line on
   top. It shows the same eight figures as before plus **Total billed**, placed next to **Net diesel cost** (both are
   lightly highlighted). Total billed is the figure the Purchases tab and Financial Details already show for the period.
   In a narrow window the nine figures wrap into two rows.
2. **Printing.** The printed Report keeps its yellow summary with eight cells and the blue table header. The
   spreadsheet layout keeps its yellow summary, blue headers and green unit cells.
3. **One print preview.** Report, "This view" (Purchases, State Mileage) and the spreadsheet layout now open in the
   same preview inside the Fuel window (Portrait / Landscape, Print, Close). The Report keeps its A4 pages, page
   arrows and "Include financial details". The other documents are the same markup and style rules as before on a
   Letter sheet. A table wider than the sheet is scaled to fit; before it was cut off at the right edge (the Purchases
   print lost its last column).
4. **Toolbar.** Same icons, same sizes (36 × 32 buttons, 24 px icons), same order, Print last, transparent
   backgrounds. The filter row is 3 px lower.
5. **Empty period.** A week or month with no purchases and no miles shows one short message with "Import a file",
   "Go to latest data" and "Show truck list" instead of a long list of dashes.
6. **Less repeated text.** The line under the chips about missing miles is now the tip of the "No miles file" chip.
   The State Mileage sub-title and the long footers are shortened; the `*` and `°` legends appear only when a line
   on screen carries that mark.
7. **Import check screen.** The counts and totals are one compact strip (zero counts are greyed). Dates, the
   "I checked…" box, the row list and the locked Confirm button are unchanged.
8. **Smallest window.** The Fuel window no longer shrinks below 640 × 400. At that size every toolbar icon is
   reachable and the last row scrolls fully into view on all three tabs.

Not changed: Report, Purchases and State Mileage tabs; condition dots; Financial Details content; the truck window
with Overview, Purchases and History; selection, filters and scroll position through resize and refresh.

## Checks (real test data, build 1.1.6): 21 of 21 pass
Figures (eight original figures in the same order, Total billed equals the Purchases period total); toolbar order,
sizes and backgrounds; selection and filter kept after resize and refresh; smallest size on three tabs; truck window
tabs; Report print (8 yellow cells, blue header, all trucks, 3 pages); spreadsheet layout, Purchases and State
Mileage in the same preview with every row and nothing cut off; the PCS print window is not opened by Fuel any more;
empty week; import check keeps Confirm locked until the box is ticked; no script errors.

## Known limits
- State Mileage for a whole month has about 50 state columns. On one Letter sheet it is complete but small.
  Choosing one unit, or printing from the exported file, gives a readable sheet.
- "This view" and the spreadsheet layout scroll as one sheet in the preview (no page arrows); the printer splits
  the pages as before.

## Rollback
1.1.5 is the fallback. Nothing stored differs between 1.1.5 and 1.1.6, so either build can open the same data.
