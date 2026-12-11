# 1.0.982 test build (not published)

Fuel only. Nothing in the production database or on the server was changed.

## What changed
| Area | Before (1.0.981) | Now (1.0.982 test build) |
|---|---|---|
| Condition column | filled coloured drop-down | dot + coloured text + faint arrow; own list with check mark and "Reset to automatic"; keyboard: Enter/Space, arrows, Enter, Esc |
| Inactive driver cell | red box | plain grey text |
| MPG out of range | amber number on tinted cell | amber number, no tint |
| Week in progress | MPG and cost-per-mile limits applied, so most trucks were "High MPG" | limits (and "Drove, but no fuel") wait until the week has ended and its fuel is imported; MPG grey with "so far" |
| Automatic "Inactive" | no purchases and under 100 miles | only when the truck is marked inactive in the truck list and has no miles and no purchases |
| Between toolbar and table | import bar, yellow bar, notes line | one row of chips; import result is a short message bottom right with Undo |
| Needs review | pop-up that dimmed Fuel; count frozen at import time | normal window; one list feeds the chip, the badge and the rows; suggestion for mistyped truck numbers and driver names; Use / Add / Pick / Not ours / Ignore / Skip; Undo |
| Truck detail | side pop-up with check boxes | normal window: header, four tiles, Overview / Purchases / History, reason chips, saved per truck per period with who and when |
| Row selection | selected and hovered row had the same colour | selected row is clearly darker; clicking again clears it |
| Truck without driver | empty cell | "+ driver": choose from HR or add a new one (stored on the truck in Lists › Trucks) |
| Reconciliation difference | always shown | inside the financial details, only when $1.00 or more |

## Tests (stand-in cloud, real card files kept private)
- New suite t982: 56 pass, 0 fail.
- 981 suite on 982: 44 pass, 1 differs (the old review pop-up no longer exists).
- 980 suite on 982 (adapted to the new condition control): 42 pass, 9 differ - all intended
  (no permanent import bar, grey "Inactive", new chip wording, and the six band-format ones known from 981).
- Real PDF suite: 6 pass. Smoke test of the built file: sign-in page, no errors.
- Not run: the full regression gate and the Supabase test branch.

## Known limits
- "Fix line" opens the manual purchase form; the values of an unreadable line are not stored, so they cannot be pre-filled.
- "Add all N as new trucks" covers only numbers that have no close match in the truck list.
- Purchases under an unknown truck or driver are counted in the totals already; the footer of Needs review says so.
- Only the window in front accepts dropped files (existing app rule).

## 1.0.981
Published to live on Dec 11 (main 27b0750).

## Published
Published to live on Dec 11 (main 86f06c4).
