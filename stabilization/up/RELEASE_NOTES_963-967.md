# Release notes 1.0.963 – 1.0.967 (not published; production runs 1.0.962)

## 1.0.967 — New optional look: Modern Compact
- **New:** Settings > Theme > Look: choose Classic or Modern Compact. Modern Compact has tighter spacing and a cleaner finish for buttons, fields and tables. Classic stays the default, and your choice is saved for you only.
- **Fixed:** A window that reached past the edge of the screen area no longer grows a little every time the browser window is resized.

## 1.0.966 — Faster Work Orders list, Refresh keeps your selection
- **Improved:** Long Work Orders lists open, scroll and refresh faster: only the rows you can see are drawn. Selection, double-click, Enter, the arrow keys, Home / End and printing work as before.
- **Fixed:** Invoices: the Refresh button keeps the lines you had selected (if they are still in the invoice).
- **Fixed:** Removed the cause of the 'unload is not allowed' message in the browser console.
- **Fixed:** Signing out also stops the live work-orders updates.

## 1.0.965 — Trucks: one truck per number, Inactivate and Delete work
- **Fixed:** Inactivate and Delete in a truck's or trailer's window work again (they had stopped responding, or Delete did something else).
- **Fixed:** Truck 273006 is one truck everywhere: "273006 SUB" and "SUBUNIT 273006" are merged into it in the Trucks list, the Truck Database, PTI, work orders and the odometer history. If the Google Sheet or an Excel import still uses those names, they are read as 273006.
- **Fixed:** With the Google Sheet linked, a truck you inactivate or delete in the app no longer comes back at the next sync. The sync message says which sheet rows were left out, so you can remove them from the sheet.
- **Fixed:** The last row of the Trucks list is no longer cut off at the bottom of the window.

## 1.0.964 — More room on each computer
- **Fixed:** Computers whose browser storage was full ("Computer storage is full") have room again: large data (records, the local safety copy, the sync log and the review list) now lives in the app's own local database, which holds far more. It is moved over automatically the first time this version opens, and each item is checked before the old copy is removed.
- **Improved:** Changes waiting to upload stay where older versions can read them, so going back to an earlier version never loses them.
- **Improved:** If this computer cannot store data, the status bar and Sync details say so, and your changes still go to the database.
- **Improved:** If this computer's storage is completely full, the app keeps a limited amount of extra settings in its local database instead of growing without limit, says "Computer storage is full" in red, and still keeps every change that has not reached the database yet.
- **Fixed:** Estimate changes made while offline (or left in a window that closed) are now sent to the database as soon as Estimates opens again, instead of waiting for the next edit.
- **Fixed:** When this computer's storage is full, work-order locks, notifications and unsaved estimate changes keep working across all open windows of the app, and changes left in an Estimates window that was just closed are picked up straight away.

## 1.0.963 — Safer, smarter syncing
- **Fixed:** A shared list (invoices, work orders, trucks and so on) can never be deleted because it is missing on one computer. The computer gets the newest copy from the database instead.
- **Improved:** When two people change the same thing, the change that was actually made last is kept, using the database's own clock. An older change typed while offline can no longer overwrite a newer saved one; it is kept for reference instead. Different fields of the same record are always combined.
- **Improved:** Sync details only asks you about real problems. Choices you make there are confirmed with the database before they are marked done.
- **Improved:** Plain status messages: 'All changes saved', 'Uploading 1 change…', 'No internet connection', '1 change could not be saved'.
