# 1.0.974 — one note pop-up, pop-ups that belong to their window, the Invoice list

Built on 1.0.973. Not published. Source changes: `up/p21_notes974.py` (note pop-up), `up/p22_picker974.py` (picker lists),
`up/p23_layer974.py` (pop-ups layered with their window). Build: `h/v974.html`.

## 1. Esc with a note open

Before: with a Citations note open, one Esc closed the note **and** the Citations window. The 1.0.973 Esc order
(close a pop-up first) stopped early when it saw the note, but the note had no Esc of its own, so the window's Esc ran.

After: one Esc closes only the note; the next Esc does what it did before (deselect, then close the window).
Text typed but not added is kept as a draft for that record and is back when the note opens again (until the app closes).
Esc inside the date picker closes only the date picker.

## 2. One note pop-up

Windows with a dated notes log, and what they use now:

| Window | Before | After |
|---|---|---|
| Citations | own pop-up (`#v80Pop`), on the page above every window | shared note pop-up, inside the Citations window |
| Inspections | the same pop-up as Citations | shared note pop-up, inside the Inspections window |
| Disputes (Invoices) | its own pop-up (`.li-notep`), on the page, not attached to the row | shared note pop-up, inside the Disputes window, under its row |
| Work orders (work order detail) | log inside the window, old writing row | same writing row (box, date button, Add) and the same day groups |

Windows whose Notes is a single text field (not a dated log), unchanged: Trucks, Trailers, Drivers, Vendors, Customers,
Ready units, Chains. Chains shows that text in its Notes column. Turning these into dated logs is a separate decision for you.

The pop-up:
- **Header:** the record's name and number, and a clear X.
- **Notes:** grouped by date ("Update 10/27/2026"), newest first, each with its time and author.
- **Empty:** a centred "No notes yet" with "Add the first note below".
- **Writing row:** one row, all 36 px high with the same rounding:
  - a box that grows from 1 to 5 lines with no scroll arrows (it scrolls only past 5 lines), hint "Write a note…", and the tip line under it;
  - a date button showing "Today", which opens a date and time picker ("Today (now)", "Use"); the chosen date is saved with that entry (the 1.0.972 date rules), and the button goes back to Today;
  - Add, disabled until there is text.
- **Keys:** Enter = new line, Ctrl+Enter = add, Esc = close.
- **Placement** (Citations is the model):
  - under the selected row, fully inside its window;
  - above the row when there is no room below;
  - made smaller to fit a small window (down to 160 px high).
  - It can be resized; its size is remembered.
- **View-only windows:** the note opens to read; the writing row is replaced by "View only". Its X and Esc still close it.
  **Change:** before, the note sat outside the window, so a view-only user could still add notes. Now adding a note there is blocked like every other edit.

## 3. Pop-ups belong to their window

Every pop-up was checked with an automatic pass over all ribbon windows and their buttons (`a974_layer.py`, 1.0.973 and 1.0.974), plus targeted tests.

LAYER_TABLE

How it works now:
- **Note pop-up and Invoice list:** live inside their window. They are layered, moved, minimized, maximized and closed with it, and kept inside its area.
- **Every other small pop-up opened from a window** (filter lists, quick menu, zoom, "show on card", month picker, export choices, autocomplete lists, details and confirmation panels that are not full-screen) is tied to the window it was opened from:
  - a window brought in front of its window covers it (the covered part is cut away and clicks there go to that window);
  - when its window comes back to the front, it shows whole again;
  - it is kept inside its window, moves with it, and is hidden while the window is minimized or after it closes.

  Nothing in these pop-ups' own code changed (placement, closing, Esc).
- **Stay above every window:** app-wide dialogs (sign-in, System Message, Sync details), full-screen dialogs (they block every window anyway), messages at the bottom, and pop-ups opened from outside any window (title-bar menus, the bell).
- **Clicking outside** a menu still closes it, as before. So a window brought to the front with a click closes the menu; the covering above matters when a window comes forward without a click (keyboard, or a window that opens itself).

## 4. Invoice list ("Invoice:" at the bottom right of Invoices)

- **Top row:** "Search invoices", then:
  - a pencil, "Edit or delete invoice": the same "Edit invoices" dialog and questions as the old bottom pencil, with the highlighted invoice already ticked;
  - a red X, "Close": closes the list; the selected invoice stays.

  All three are 30 px high and aligned.
- The pencil at the bottom right is gone.
- **Closing:** Esc closes the list first, then the window as before. Clicking outside closes it. It always opens with an empty search.
- **Pencil visibility:** the pencil follows the old pencil's rule (not in a view-only window).
  In a view-only Invoices window the "Invoice:" button itself was already blocked in 1.0.973 (checked on both builds), so the list cannot be opened there.
  That is unchanged: say if view-only users should be able to switch the invoice they are looking at.
- **Other searchable lists:**

  | List | Esc | Click outside | Red X | Search cleared on close |
  |---|---|---|---|---|
  | Estimates › "Search invoice types…" | already | already | **added** | already |
  | Title-bar search (Ctrl K) | already | already | already had a Close X | already |
  | Work order unit and service boxes | the browser's own suggestion list (not drawn by the app); no change possible | | | |

## 5. Tests

TESTS

## 6. Not done / open
- Trucks, Trailers, Drivers, Vendors, Customers, Ready units and Chains keep a single Notes text (your decision).
- View-only Invoices: switching the invoice is blocked, the same as in 1.0.973 (your decision).
