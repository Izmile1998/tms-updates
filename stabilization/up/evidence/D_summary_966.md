# Stage D — Performance and leaks: 1.0.966 (on top of 1.0.965)

Build: `up/TMS_v1.0.966.html`, sha256 `fdb930538377f91abd9c6d9fa54a8156c46a08b022900a0fd7b3c77f16a40f3c`
(rebuilds exactly from `upbuild.py` + stages p1…p12). **Not published.**

All numbers below were measured by the scripts named next to them. Big-table numbers: local test copy with test data,
headless Chromium on a Linux container (absolute times on an office PC will differ; the 965 vs 966 comparison was run
alternately under the same conditions). Sign-in cycles: the real isolated test branch with real sign-ins.

## What changed (p12_stageD.py)
1. **Work Orders list — true virtual rendering.** Only the rows in view (+40 above/below) are in the page; spacer rows
   keep the scrollbar the size of the whole list. Under 200 rows the list is drawn whole, as before. The rows also skip
   the five wrapper layers that rebuild the toolbar (each parsed the whole table into a DOM and back).
2. **I4.** Two causes. (a) The invoice's Refresh button emptied the selection: it now keeps the selected lines that are
   still the same line after the reload (line keys follow the line's position, so a line that changed is dropped).
   (b) A plain click on one row of a multi-row selection (after Ctrl+A or a drag) left *nothing* selected; it now
   selects that row. Clicking the only selected row still unselects it.
3. **"unload is not allowed" console message** — ours: the work-order lock code also listened to `unload`. Removed;
   the same locks are released on `pagehide` and `beforeunload` (registered on the same line).
4. **Sign-out** also closes the work-orders live channel (`cloud.wochan`) — latent (that channel is only used when live
   work orders are enabled; on the test branch it was never open, see the cycle numbers).
5. **Keyboard in lists (found by these tests; same on 965):** every move re-set "the current row" 200 ms later to the
   row of *that* move, so every second Down was lost and fast repeats went backwards; and Enter opened the row last
   clicked, not the selected one. Both fixed (newer move wins; focus follows the selection when it is on a row).
6. A closed Work Orders window's virtual list is released when the window closes.

## Before / after — Work Orders list, 5,000 records (`tools/tDtables.py`, runs r3 + r4, medians)
| | 1.0.965 | 1.0.966 |
|---|---|---|
| Open the window (synchronous part incl. layout) | 649 / 632 ms | 239 / 256 ms |
| Redraw at the top | 640 ms | 223 ms |
| Redraw scrolled to the end (as after a sync) | 1,026 ms | 200 ms |
| Rows in the page | 5,018 | 79 |
| DOM nodes after opening | 93,053 | 4,187 |
| JS heap (excludes DOM) | 11.1 MB | 13.3 MB (rows kept as text) |
| Rows in the page while printing | 5,018 | 5,018 |
| Invoice 1,000 lines: open / redraw scrolled | 112 / 280 ms | 94 / 301 ms (not changed; see Open) |

## Functional checks
| Suite | 1.0.965 | 1.0.966 |
|---|---|---|
| `tDfunc` Work Orders 5,000 (records, order, scrolling, selection, keyboard, Enter, double-click, filter, search, print, redraw while scrolled, live add, column widths, taller window, open/close ×30) | 12/15 (V6 Enter opens the wrong row; V8 list still being drawn 0.9 s after clearing the filter; E unload message) | **15/15** |
| `tDinv` invoice clicks and Refresh | 4/6 (J4, J5: Refresh empties the selection) | **6/6** |
| `t961` (1.0.961 large-table checks; W1 now counts the rows a virtual list holds) | 7/9 (I4; E unload) | **8/9** (E: only the 404 of the Penske test PDF, which is not on this machine) |
| Regression gate (9 suites, `gate_b966_summary.txt`) | same as 964 | **same as 964 and 965** (t964 15/15, t963 16/16, tsafety 17, tsyncaudit 15, tmulti_estimates 33, …) |

## Leaks
* **Windows** (`tools/tleak2.py`, 7 windows × 30 open/close, forced GC): **0.0 nodes and 0.0 listeners per cycle** for
  every window, on 965 and 966 (`tDleak_b965.json`, `tDleak_b966.json`).
* **Sign in / sign out / switch company ×50 in one page** (`real/tDcycles.py`, real test branch, westmore ↔
  straight2it, paced 12 s): after the first sign-in (one-time setup) nodes, listeners, intervals (33–35) and realtime
  channels stay flat from cycle 10 to 50; heap 10.0 → 10.2 MB; one channel while signed in, **none after sign-out**;
  no failed sign-ins, no page errors. 965 and 966 the same (`tDcycles_b965.json`, `tDcycles_b966.json`).
* Work Orders with 1,000 records opened, scrolled and closed ×30 (tDfunc V14): flat from 10 to 30; nothing held after close.

## Open / limits
* The invoice table keeps the 1.0.961 batched drawing (not virtual): its selection features (drag, Shift ranges,
  per-row status pickers, fit) read the rows in the page; virtualizing it is a larger change. At 1,000 lines it opens in
  ~100 ms and redraws in ~300 ms.
* Browser Find (Ctrl+F) only finds Work Orders rows that are in view; the list's own search box searches all of them.
* Ctrl+click does not add a line to an invoice selection (965 and 966 alike; not changed).
* Penske invoice PDF (0034531196) is not on this machine; needed for stage F's financial check.
