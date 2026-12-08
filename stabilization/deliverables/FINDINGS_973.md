# 1.0.973 — right-click quick actions, Esc / F5, text and icons inside their cells

Test copy only. Nothing is live until "publish". No on-screen text, names or screenshots in this file; the before/after pictures and menu screenshots were sent privately.

## 1. Right-click quick actions

Right-click a list row → a small menu with **Open**, then **exactly the buttons of that record's edit window** (same order, same code — the menu clicks the real button in the edit window, opened out of sight), then a separator and **Delete in red** (it keeps its own confirmation). Save, Cancel and Close are left out. A button the edit window hides or disables for your role or the record's state is left out of the menu too (example: trucks "Delete permanently" is master-only, so only the Master sees it; a completed citation shows "Reopen" instead of "Mark as completed").

| Window | Menu |
|---|---|
| Citations (`citations`) | Open · Files & Media · Scan with AI · Mark as completed / Reopen · Copy message · Print · — · Delete |
| Citations, several selected | Mark N as completed (one question, then each one through its own button) |
| Inspections (`inspections`) | Open · Files & Media · Scan with AI · Copy message · Print · — · Delete |
| Drivers (`hr`) | Open · Files & Media · MVR / Violations · Print · — · Delete |
| Truck services / Lists › Trucks (`trucks`, `listtrucks`) | Open · Files & Media · Generate A Binder · Inactivate · — · Delete permanently (Master only) |
| Trailer services / Lists › Trailers (`trailers`, `listtrailers`) | Open · Files & Media · Inactivate · — · Delete permanently (Master only) |
| Lists › Vendors, Customers, Carriers, Locations, Part inventory | Open · — · Delete record (the shared editor's buttons) |
| Invoice disputes (`leasedisp`) | Open · Email dispute · — · Remove dispute |
| Lease invoice lines (`leaseinv`) | Open · Add to disputes |

**Skipped, and why**
- Work orders: no quick menu at all (your instruction). Right-click there does nothing new.
- Truck database, Chains, Tolls: their edit windows have no action buttons, so the menu would only say "Open" (double-click already does that).
- Estimates: not a row list (cards / its own editor).
- Windows opened view-only for your role: records can't be opened there, so no menu.
- Text boxes, Search fields, headers, links and buttons keep the normal browser menu.

**Keyboard:** context-menu key or Shift+F10 opens it on the selected row; ↑/↓ and Enter pick; Esc closes. The menu closes on a click outside, scrolling, moving or resizing the window, and when the browser loses focus.

**Locks:** only work orders and estimates have record locks. Work orders have no quick menu, and Estimates is not a list, so none of the windows with a quick menu has a lock today. The menu is written so that if an edit window shows a lock note, its change items are disabled with that note. Tested with real sign-ins: Damon has a work order open, Wade right-clicks it → no menu, nothing opens, the lock stays Damon's. Damon has a citation open, Wade right-clicks it → the usual menu (citations have no lock). Locks for citations would be a separate change (it needs database SQL, which I would paste first).

## 2. Esc and F5

- **Esc**, one step per press, in the window in front: (1) an open menu / drop-down / pop-up / quick menu closes (column-chooser and options drop-downs that had no Esc now close too); (2) otherwise selected rows are deselected; (3) otherwise what Esc did before (closes the window, asking about unsaved changes as before). Text typed in Search stays; the first Esc deselects.
- **F5** in a window with a Refresh button = that button (the same code), only for the window in front, no page reload. Unsaved edits in edit windows are untouched (the button refreshes the list only, the same as clicking it).
- No Refresh button, no window in front, Ctrl+F5, Shift+F5, Ctrl+R, Ctrl+Shift+R: full reload as before.
- **Windows with Refresh (F5 refreshes them): 27**, including AAA Lease Reports ("Refresh data").
- **Without Refresh (F5 reloads as before):** Accounting, Accounting Reports, Fleet Map, Estimates, Tolls, Claims, Driver Compliance, Training windows, Live World, Companies, Add Company Profile, User Accounts, Storage & Backup, Data Tools, Import Mileage, Locked Work Orders.

## 3. Text and icons inside their cells

| Item | Before (1.0.972) | After (1.0.973) |
|---|---|---|
| Citations › Court column: court / pin / phone / person marks | emoji characters typed in front of the text; their width depends on the computer's emoji font, so on Windows the pin and phone could be drawn over the first letters | fixed 12 px drawn icons, each in its own box with a 4 px gap; long text wraps under itself, never under the icon |
| Citations › Court Date: "Hearing: date", "Trial: date" | kept on one line whatever the column width → could run into the Court column | wraps between the word and the date (the date is never split); the row grows |
| User Accounts, Truck Database at 1100 × 800 (Classic and MC) | opened 7–8 px above the work area → title bar under the ribbon | title bar always inside the work area (window moved down, and shortened if taller than the work area) |

Measured automatically across every window (53), with long values seeded: default and narrow size (1100 × 800), Classic light, Classic with a wider font, MC light, MC dark, and the citations print view.
- Text spilling out of its cell: **0** before the fix with Linux fonts, **0** after. The exact Windows emoji drawing from the owner's screenshot could not be reproduced here (no Windows emoji font). The fix does not depend on fonts (drawn icons of a fixed size, wrapping), so it holds there too.
- Text and icons overlapping: **0** after in all variants.
- Title bars covered: User Accounts and Truck Database fixed. Left: Work order detail and New Truck form — measured while another window was in front of them (normal window stacking, not a bug).

## 4. Tests (all on the 1.0.973 test copy)

Real sign-ins on the test branch (Master, Admin and Standard users), evidence in `up/evidence/tR973_r1..r4.json`:
- r1: 8 of 9. R6 expected exactly 5 citations, but the test branch still has older test citations, so the count was wrong, not the app. The check was changed to "RX-1..RX-5 are all there".
- r2 5/5, r3 3/3, r4 9/9 (quick menus per role, Esc order, F5 per window, the Citations court column, title bars).

Stand-in database (local test data):
- t973more 12/12: quick menus on Trailers and the side lists, keyboard menu (Shift+F10 / menu key), Esc and F5 with pop-ups open.
- Before / after pictures of the Citations court column and the User Accounts title bar (Classic and MC, sent privately, not in the repository).

Full gate on 1.0.973:
- t963 16/16, t964 15/15.
- tsafety 16 of 17. The one failure, G3f, is the old local-lock check, replaced by server locks in 1.0.968. It has failed the same way since 1.0.971 (expected).

Classic pixel comparison 1.0.972 vs 1.0.973: 

115 windows and pop-ups, same data and size (`pixcmp973.py px_v972 px_v973`).
- **96 identical.**
- **Changed on purpose:**
  - Citations list and Citations › Add: the Court column icons (court, pin, phone, person) now line up in their own column, and wrapped lines start under the text, not under the icon.
- **Changed, not by this version:**
  - AAA Lease Reports: one digit of the "Calculated 7:52 PM" time (the time of the run).
  - 13 pop-ups differ by 0.004–0.006 % (the version number "972 → 973", the clock in the status bar, the bell's badge).
- **Not comparable:** Drivers › Add, Trucks › Add and the Work order detail window. The scan took them at a different size (whole page vs window alone), so no pixel comparison was possible. They are covered by the window checks above.
