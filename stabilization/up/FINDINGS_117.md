# 1.1.7 – Work Order: Add Service list and Payment Method; Maintenance Reports: Payments (test build, not published)

Built on 1.1.6. One new patch, `p43_woservice117.py`, which adds `v117_woservice.js` and `v117_woservice.css` at the
very end of the app. No older patch was edited. No database change.

## What changed
1. **Add Service, service box.** Opens a grouped list instead of the browser's plain suggestion list:
   Custom Service (pinned on top), then Maintenance, Tire Services, Brake & Drivetrain, Engine & Systems,
   Other Services. Each group opens a sub-list; every service has a small drawn icon. Typing still filters, and a
   name that is not in the list is saved as a custom service exactly as before. Arrow keys, Enter, Esc and a click
   outside work. The grouping is display only: the 25 stored service names are the same.
2. **Add Service, Payment Method** (work orders created with this build or later). A box next to Service Date:
   N/A, Comcheck, Zelle, Credit Card, Custom… (with a text box). It is always empty when the panel opens and is
   cleared after a service is added and when the panel is closed.
   - Line total (Qty × Unit Cost) above $0: N/A is not offered; a method must be chosen or the service is not added
     (red border, "Choose a payment method.", focus on the box). Custom needs text.
   - Line total $0: nothing has to be chosen; the line is saved as N/A.
   - Cost changed back to zero clears the choice.
3. **Services table** on those work orders: Service | Details | Qty | Cost Each | **Payment Method** | Line Total.
   Click a payment cell to change it. A line edited to $0 becomes N/A; a line edited from $0 to a cost shows a red
   "Choose…" and the work order cannot be saved until a method is chosen. The read-only work order view shows a
   Payment column too. Printouts show the payment as text, without icons.
4. **Maintenance Reports, new fourth tab "Payments".** One row per paid service line (WO #, date, unit, shop,
   service, payment method, amount, work order status), read directly from the work orders. Five boxes show the amount and
   count for All, Comcheck, Zelle, Credit Card and Other (every custom method); clicking a box shows only that
   method. Search, period, copy table, copy picture, refresh and print. Expenses, Mileage and Maintenance are
   unchanged.

## Storage and safety
| | Before | 1.1.7 |
|---|---|---|
| Service line | code, service, description, qty, rate, dates | the same + one optional text field `payMethod` |
| Work order | as before | the same + marker `payV: 1` on work orders created with this build or later |
| Existing work orders and lines | – | not read for change, not rewritten, not backfilled |
| Database | – | no migration, no mass update, no new table, column or function |
| Sync, locks, conflict handling, permissions | – | unchanged (the new code only adds a field to the line the user is adding) |
| A computer still on 1.1.6 saves such a work order | – | both fields are kept (lines and the record are copied whole) |

A work order counts as "new" when it has the marker, or a line with a payment method. Older work orders show no
Payment Method box and no column, and print exactly as in 1.1.6.

## Limits and notes
- The Payments tab lists paid lines of every saved work order (open or completed), because a payment can be made
  before the work order is closed. Expenses still lists completed work orders only, so the two totals can differ.
- A paid line added to a new work order by a computer still on 1.1.6 has no method. On 1.1.7 it shows a red
  "Choose…" and must be given a method the next time that work order is saved there.
- The test database has a company on the main storage only (the same storage production uses). The separate
  one-row-per-work-order storage is switched off for it and was not exercised; it keeps service lines whole, but it
  has no column for the work order marker, which is why a line's payment method also marks a work order as new.
- Icons are drawn for this build; they follow the owner's sketch but are not identical to it.

## Test results (real test app and isolated test database)
See `evidence/tW_1107.json`. Screenshots and the test work orders stay private.

## Published
Live on main as 1.1.7 (commit 827bcb9), Dec 14. This publish takes live from 1.0.999 to 1.1.7, so it also carries builds 1.1.0 – 1.1.6.
Live file checked byte for byte against the built file; 42 of 42 protected lines restored; release notes 491 → 499. No database change.

Regression run on 1.1.7 before the push: multi-PC 33/33, save 13/13, sync audit 15 pass, data-safety 16 of 17 (same known item as earlier
builds), windows/notes/pickers/read-only/documents 25/25, 22/22, 10/10, 5/5, 15/15 in both looks, Fuel stand-in checks same as 1.1.6.
Mileage suite: it was hard-wired to the 977 test page, so it was re-run against 1.1.6 and 1.1.7 directly: identical result on every check
(28 pass, 6 fail, then the suite stops; it was written for the older mileage screen). Not run: the two Samsara stand-in suites (stand-in
not available) and the three Fuel checks that need the test database emptied.
Rollback: commit e943be4 on main holds 1.0.999.
