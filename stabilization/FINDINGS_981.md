# 1.0.981 (test build, not published)

Sanitized build sha256 starts `c3114d409e615102`.

## What changed

| Area | Before (1.0.980) | Now (1.0.981) |
|---|---|---|
| Fuel › Metric guide | Fixed pop-up, could not be moved, long text, Close button | Normal window: title bar, minimize, maximize, red X, taskbar tab, resize, Esc. Search box (150 px) and the Fuel print button. Money / Efficiency / Condition, one line per term. Limits read from the report's own settings. One A4 page when printed |
| Fuel search box | Second row, wide | Tab row after State Mileage, 170 px, shrinks to 110 px before the icons wrap. One box for the three tabs, text kept when switching tabs, Ctrl+F, Esc clears first |
| Fuel › Report money details | "Financial Details" button and pop-up | Arrow in the Discount % cell opens a white panel under the yellow band: tiles, paid/saved bar, card billed line. Remembered per user. Esc closes |
| Yellow band | Diesel + DEF mixed, three decimals | Diesel only, two decimals (DEF and fees are in the panel) |
| Report print preview | No option | Tick box "Include financial details" (starts as the panel is on screen); panel on page 1 only |
| Report print | Last row of a page could touch the footer line | Last row stays clear of the footer |
| Pop-ups | Confirm, notice, prompt, quick-add cards and Fuel import / review boxes could not be moved | All move by their title bar; they open centred again next time |

## Tests (isolated stand-in, real card files kept private)

| Suite | Result |
|---|---|
| New 981 checks (search row, panel, print, guide window, pop-up drag) | 45 pass, 0 fail |
| 980 suite on the 981 build | 45 pass, 6 differ — all six are the intended yellow-band change (diesel only, two decimals) |
| PDF import suite | 6 pass, 0 fail |
| Start-up smoke | Sign In shown, no script errors |

Pop-ups moved by a real mouse drag in the test: confirmation box, notice box, text prompt, Quick add to HR,
Quick add to Truck list, Fuel import box, Fuel review list. Other dimmed pop-up layers use the same rule but were
not opened one by one in the test.

## Limits

* The stand-in has no Samsara odometer history, so miles, MPG and the "more miles / MPG" reasons on the spending
  tile were not exercised with real miles; without miles the reason falls back to gallons and every fuelled truck
  counts as "to check".
* Not run: full regression gate, Supabase test branch.
* Old labels still shown elsewhere: "DPPU", "PM", "Expected net cost", "Expected incl. fees",
  "Recorded − expected" remain in the old "Spreadsheet layout" print only. "N/A" was replaced by a dash.
