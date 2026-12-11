# 1.0.985

Fuel › Report: new right-click menu on a row, and "Delete purchases…".

| | Before (1.0.984) | Now (1.0.985) |
|---|---|---|
| Menu look | six plain text lines | header with unit and driver, icon per item, key hints, dividers, rounded corners |
| Items | Open fuel audit, Explain / add note…, MPG history, Show purchases, Show state mileage, Copy unit number | Open details, Add reason or note, Show purchases, MPG history, Show state mileage, Copy unit number, Delete purchases… |
| Keyboard | none | menu key and Shift+F10 open it, arrows and Enter work, Del asks to delete, Ctrl+C copies the unit |
| Delete a truck's purchases for a period | not possible from the report | confirmation with count and amount, Undo for 10 seconds, entry in the history |

What Delete does: it marks that truck's purchases inside the period shown as deleted (the same mechanism as deleting one line on the Purchases tab).
It does not touch the truck, the driver, mileage or other periods. Importing the same file again brings the purchases back.
"N fuel purchases" counts receipts; a receipt with diesel and DEF is one purchase with two lines.
Purchases that arrive through the live Relay connection are not deleted by this (same as on the Purchases tab).

Each existing item calls the same code the old menu called. The two new buttons carry the app's existing opt-out mark so the app's general
"Delete?" question is not asked on top of the new confirmation.

Tests (stand-in cloud): new suite t985 26 pass, 0 fail; 982 Fuel suite 56 pass, 0 fail; real PDF suite 6 pass; smoke test clean.
The test accounts in the stand-in can all change fuel data, so "hidden for others" was tested by switching the permission off in the page.
Not run: the full regression gate and the Supabase test branch.

## Published
Published to live on Dec 11.
