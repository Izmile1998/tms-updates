# 1.0.980 – Fuel: automatic import, live weekly report, yellow band, A4 print preview, "not in PCS"

Test build only. Not published. No production database or server change. The owner's real files and every figure
from them are kept outside this repository.

## What changed

| Area | Before (1.0.979) | Now (1.0.980) |
|---|---|---|
| Import | One file at a time, preview to approve | Drop or choose one or many files: saved at once, one result line ("N new · N already imported · N need review") |
| Week of a purchase | Relay work date (time at the station) | The purchase's own date and time in US Eastern; week = Monday–Sunday Eastern |
| Weekly report | Opened on the last period used | Opens on the current week; always summed live from purchases and Samsara miles in the dates shown |
| Layouts read | Relay "All Transactions" CSV, per-product report.csv | The same two (matched by column name) plus the Relay PDF "Transaction Report"; a CSV replaces the same purchase from a PDF |
| Report header | Grey strip with seven figures | One yellow band with eight sections; "–" and an Import button when there are no purchases; ▲/▼ with Compare |
| Report table | Grey header, status label | Header in the window's title-bar colour, coloured Condition choice per row (saved and synced), "Inactive" on light red, Fuel cost = diesel + DEF |
| Unknown truck / driver | One "Unmatched" row with "?" | Own row, red dashed underline, double-click = quick add (the app's own HR quick-add card for drivers), "Not my truck" |
| Print (Report) | Menu, landscape Letter page | A4 print preview: Portrait / Landscape, page arrows, Print, red X, Esc; header and footer on every page |
| Card and phone data | All source columns kept | Only the last four digits of a card; phone and e-mail columns are not stored; driver ids kept as a one-way code + last four |
| Purchases tab | Read-only ledger | "Undo last import"; "Delete this line" in the details panel |

## Tests (stand-in cloud, real files read from private storage)

| Suite | Result |
|---|---|
| t980 (import, Eastern weeks, band, conditions, print preview, real PDFs A4 + Letter, not in PCS, undo, delete) | 51 pass / 0 fail |
| tpdf980 (Relay PDF report, PDF then CSV, CSV then PDF, privacy) | 6 pass / 0 fail |
| t976 (older Fuel suite, sanity only) | 32 pass / 1 fail, then stops at a step that no longer exists – both are intended changes, see below |

The owner's expected totals for the checked week are met to the cent and to the thousandth of a gallon, and the
difference from the older spreadsheet is explained by purchases made after midnight Eastern on the Monday.

Intended differences seen in the older suite:
* check 29 expected the window to reopen on the last period used; it now opens on the current week (requested);
* the old step "Print › Weekly report – spreadsheet layout" on the Report tab: Print now opens the A4 preview; the
  spreadsheet layout is one click further, on the "Spreadsheet layout" button inside the preview.

## Not run / limits

* No full regression gate and no screenshots this time (owner's instruction).
* The older Relay suite (trelay) and the 978/979 suites were not re-run; their import steps expect the old preview
  dialog and need updating to the automatic import.
* Tested on the isolated stand-in, not on the Supabase test branch.
* The stand-in has no Samsara odometer history, so miles, MPG and the "Normal" condition were not exercised with real
  miles; the band's Total mileage showed "–" there.
* The app's existing mark for a driver who is not in the system is a light red highlight, not an underline; the Fuel
  window uses the red dashed underline that was asked for.
* The HR quick-add card has no truck field; the truck from the fuel file is shown on the card for information only.
* Records imported with an earlier version keep their saved copy as it is; phone columns in those copies are hidden
  when read but not rewritten in storage.
* The print dialog of the operating system after "Print" is outside the tests; PDFs were produced by the browser's own
  print-to-PDF from the previewed document.

## Published

1.0.980 was published to `main` on the owner's instruction ("please publish that version"). The served file is identical to the tested build; the sign-in page loads with no script errors.
