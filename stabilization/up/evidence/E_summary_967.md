# Stage E — Modern Compact look: 1.0.967 (on top of 1.0.966)

Build: `up/TMS_v1.0.967.html`, sha256 `7ea7f76d5efc447d4581f167097f80cf61914000f5c8fa51ddb733e8f747eaec`
(rebuilds exactly from `upbuild.py` + stages p1…p13). **Not published.**

Screenshots: local test copy with test data, headless Chromium 1600×950 on Linux (fonts differ slightly from a Windows
PC). Per-user tests: the real isolated test branch, real sign-ins through the app's sign-in screen, separate browser
contexts = separate computers.

## What changed (p13_stageE.py)
1. **Settings (gear) › Theme › Look: Classic / Modern Compact.** Shown for the Classic design only. Classic is the
   default and stays exactly as it was. The choice is saved per user like the other theme settings (this browser + the
   company data), so it follows the user to another computer; "Reset to defaults" goes back to Classic.
2. **Modern Compact** = the existing Compact density + 6 px rounded buttons and fields with a focus ring, light table
   headers, row lines without the vertical grid, row hover, quieter section titles, rounded windows with a soft shadow,
   thin scrollbars. Same fonts and font sizes; no button or window layout changes. In dark mode only the shapes and
   spacing change (dark colours kept). No effects or seasonal modes (no Pride mode) are involved.
3. **Printing is unchanged.** The new rules are screen-only, and while the page is being printed (Print buttons or
   Ctrl+P) the look steps aside. Found by the print test: Modern Compact borrows the Compact density classes, whose rules
   (since 1.0.811) also applied to print — the first E build printed tighter; fixed and re-tested.
4. **Fix found by these tests (same on 965/966):** a window that reached past the edge of the desktop grew by 2 px on
   every browser resize (the window size was measured with its border and set without it). Changing Look or Compact
   sends one resize, which is how it showed up. Now the window keeps its size.

## Results (all on the frozen build above)
| Suite | Result |
|---|---|
| `real/tE_user.py` per user, real test branch (`tE_user_b967.json`) | **8/8 PASS** — Wade (never chose) = Classic; Wade picks Modern Compact with the mouse → on at once and saved; Damon on another computer = Classic; Wade on a 3rd computer (empty browser) = Modern Compact; same computer sign-out → Damon = Classic, back to Wade = Modern Compact; Reset to defaults → Classic, also on a 4th computer; no page errors. Wade left on Classic (test data clean). |
| `tools/tEprint.py` print, both looks (`tEprint_b967.json`, `shotsE/print_b967/`) | **11/12 PASS, 1 Not Tested.** Each window's own Print button pressed in Classic and in Modern Compact; what would go to the printer rendered as print: pixel-identical (2 print documents, 9 in-page prints incl. Estimates via Ctrl+P); look restored after printing. Not Tested: AAA Lease Reports prints a PDF made from the data with jsPDF (no page styles, so the look cannot affect it); jsPDF does not load in the offline test copy. The printed clock time is blanked in both before comparing. |
| `tools/tEmisc.py` side effects (`tEmisc_b967.json`) | **8/8 PASS** — only the two look classes change; only the "look" setting changes; Atmosphere effect stays Off, same canvases and animations; back to Classic: same classes, same computed style for all 153 elements of the Trucks window, identical pixels*; Minimal design not affected (no Look control there); back to Classic design restores the choice; window-growth fix (M7); no page errors. |
| Same M7 on 1.0.966 (`tEmisc_b966.json`) | FAIL as expected (the bug): width 1302 → 1304 after one resize → 1322 after 10; bottom 2 px past the desktop. 967: 1302 every time, inside the desktop. |
| Classic unchanged, 12 windows × light/dark (`shotsE/classic_966_vs_967.json`) | **22/24 window crops pixel-identical** to 1.0.966; the other 2 (AAA Lease Reports, light and dark) differ only in its "Updated 10:19 PM" clock (two runs of 966 itself differ the same way). |
| Layout, 12 windows × 4 (Classic/Modern Compact × light/dark) (`shotsE/*/layout.json`) | 0 controls outside any window. The Drivers (HR) header cells report 13 "wider than the cell" in **every** build and look (966 Classic included); the headers read in full in the screenshots — counted from the column resize handles. |
| Regression gate, 9 suites (`gate_b967_summary.txt`) | **same as 964/965/966**: tsafety 17, tsyncaudit 15, tsyncaudit2 2, tinv 0 failures, trepro2 3, tsave2 13, tmulti_estimates 33, t963 16/16, t964 15/15 |

\* Right after switching back, Chromium can keep its cached drawing of the two right-hand rounded window corners
(14 anti-aliased pixels, ≤ 8 colour levels); the existing Compact density switch does the same. The next repaint gives
identical pixels; the test repaints and records both.

## Screenshots
* `shotsE/side_by_side/` — Classic | Modern Compact for each of the 12 windows, light and dark (24 images).
* `shotsE/c966*`, `c967*`, `m967*` — window crops, home and the settings panel (Theme › Look), per build/look/mode.
* `shotsE/print_b967/` — what each window prints, Classic and Modern Compact.

## Open / limits
* Screenshots are from headless Chromium on Linux, not from the office PCs; a look at it on Wade's/Damon's screens
  belongs in the pilot.
* Modern Compact styles the MDI windows (the 12 checked here and all others share the same classes); pop-up dialogs
  outside the windows were not part of the screenshot set.
* A user who turns on the existing "Compact density" (not Modern Compact) still gets tighter printing, as since 1.0.811
  — not changed here.
