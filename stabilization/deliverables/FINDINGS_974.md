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

Automatic pass (`a974_layer.py`, Classic light, same data). It opens every ribbon window, clicks each button that opens a pop-up,
then brings another window in front of it, clicks back, and presses Esc. Pop-ups it found:

| Window › opened from | 1.0.973 | 1.0.974 |
|---|---|---|
| Citations › a row's notes | on the page, not in the window; another window in front was **covered by the note** (36 of 36 test points); one Esc closed the note **and** the window | inside the window; the window in front covers it (0 of 36 points show the note); Esc closes only the note |
| Inspections › "Click for notes" | same as Citations (36 of 36 on top; Esc closed both) | same as Citations (0 of 36; Esc closes only the note) |
| Invoices › "Invoice:" list | on the page (outside the window), opening upward | inside the window |
| Truck Database › "All▾" filter, AAA Lease Reports › "Copy picture" and "Choose columns" | close when another window comes in front; Esc closes only the pop-up | unchanged |
| Accounting › "Generate Driver Pay", Fleet Map › "Update now", Data Tools › "Recover…", Logs › "Copy full log" | no pop-up of their own; Esc leaves the window open | unchanged |

The other pop-ups (filter lists, quick menu, zoom, month picker and so on) are covered by the targeted test `t974layer` (section 6).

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

## 5. Notes: coloured day headers, pinned subject, hand-typed notes converted (part 2)

Source: `up/p24_notes974b.py`; the one-time conversion: `up/conv974_notes.py` (no data in the repo).

- **Day headers:** in every notes log (Citations, Inspections, Invoice disputes, Work orders) the "Update mm/dd/yyyy" headers alternate green and purple, light and dark mode.
- **Invoice disputes:** the dispute's subject ("DISPUTE | Unit# … | Invoice# …") is pinned at the top of its notes and stays visible while they scroll.
- **Date-only entries:** an entry with a date but no time (from a typed block without a time line) shows the date only.
- **Citations:** a note that already starts with "-" no longer shows a second dash.
- **Inspections:** on the highlighted row, "NO VIOLATION" and its 0 points are white (they were dark green on blue).

**The one-time conversion** (hand-typed "━━━ / Update date / ━━━" blocks → real dated entries) runs once on the database,
not on each computer. Dry run on the live data, read only:

| Company | Window | Records | New dated entries | Could not convert |
|---|---|---|---|---|
| Westmore | Citations | 2 | 18 | 0 |
| Westmore | Invoice disputes | 6 | 17 + 6 subjects | 0 |
| Westmore | Inspections, Work orders, Trucks, Trailers, Drivers, others | 0 | 0 | 0 |
| Straight2it | all | 0 | 0 | 0 |

Word-by-word check: every word of the 8 notes is in the new entries the same number of times; every typed date and
time matches; only the divider lines are gone and "Unite#" became "Unit#". The converted data uses two new fields
(`subj`, `nt`) that 1.0.962 cannot show, so the conversion is applied **after** this version is published.

**Sync:** the conversion replaces the notes on the server; the three-way notes merge (1.0.972) then drops the old
entries on every computer unless that computer changed them itself. Tested with three computers (below), including one
that was offline with the old notes and added a note meanwhile: it took the conversion and kept its own note.

## 6. Tests

All tests ran on the final 1.0.974 build (`h/v974.html`, including part 2), with test data only. Looks: Classic and Modern Compact, light and dark.

| Suite | What it checks | Result |
|---|---|---|
| t974notes | note pop-up: opens inside its window under/above its row, size, Esc, draft kept, date picker, writing row | 88 / 88 (22 × 4 looks) |
| t974pick | Invoice list: pencil, red X, Esc, click outside, empty search; Estimates list red X | 40 / 40 (10 × 4) |
| t974ro | view-only windows: note opens to read, no writing row, no pencil | 20 / 20 (5 × 4) |
| t974layer | pop-ups covered by a window in front, whole again when theirs comes back, move, minimize, close | 100 / 100 (25 × 4) |
| t975vis | part 2 on screen: pinned dispute subject, green/purple headers in all 4 logs, single dash, date-only entries, white NO VIOLATION on the highlighted row, other rows still green, no page errors | 24 / 24 (6 × 4) |
| t975conv | the conversion with 3 computers (one offline that added a note): all take the new entries, none writes the old text back, the offline note is kept, new notes still sync | 12 / 12 |
| a974_layer | automatic pass over every ribbon window (table in section 3) | 12 pop-ups, 0 on top of another window (1.0.973: 2) |
| Classic pixel check, 1.0.973 vs 1.0.974 | 115 windows and pop-ups, same data and size | 93 identical; the rest is the version number, the new notes writing row in Work orders, and the removed bottom pencil in Invoices; 4 taken at a different size (not comparable) |
| Full gate (`run_gate.py b974b`) | sync, saves, estimates, locks, older suites | all pass except G3f and S16, the old local-lock checks replaced by server locks in 1.0.968 (same since 1.0.971, expected) |

## 7. Not done / open
- Trucks, Trailers, Drivers, Vendors, Customers, Ready units and Chains keep a single Notes text (your decision).
- View-only Invoices: switching the invoice is blocked, the same as in 1.0.973 (your decision).
