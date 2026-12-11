# 1.0.988 - Fuel: delete a truck from the truck list (published)

## What changed
- Fuel > Report: the right-click menu on a truck row has a new red item "Delete truck N…" (last item).
- The truck window (double-click on a row) has a "Delete truck…" button next to Save.
- Both ask first (Cancel has the focus), then show a message with Undo for 10 seconds, and write a history-log entry.
- Rule is the same as in the Trucks window: a truck that is on a load or a work order is refused ("mark it inactive instead").
- Only the truck-list entry is removed. Fuel purchases, saved mileage history and last readings are never touched.
- Shown only to users who may edit fuel data.

| | Before | Now |
|---|---|---|
| Truck in the list by mistake, no purchases | could not be removed from Fuel ("Delete purchases…" greyed out) | "Delete truck N…" in the menu and in the truck window |
| Truck on a load / work order | - | refused with a clear message |
| Truck with purchases | - | truck removed, purchases stay and show as "not in the truck list" |
| Mileage history | - | unchanged (checked byte for byte) |

## Tests (test build, stand-in cloud)
- New delete-truck checks: 23 pass / 0 fail (menu item, question, Cancel/Esc, delete, nothing else changed, history log, Undo restores same place and details, window button, linked truck refused, truck with purchases keeps them, second PC sync, delete while second PC open, read-only user sees nothing, no script errors).
- Earlier row-menu checks: all pass except 2 that compare the exact menu item list (it now has one more item - intended).
- Truck-window unsaved-changes checks: 6 pass / 0 fail.
- Start-up smoke check: clean.
- Not run: full regression gate, Supabase test branch.

## Published
Live files on main replaced with 1.0.988 (restored lines 42/42, release notes 479 -> 480, served file identical to the built file). No database or server change.
