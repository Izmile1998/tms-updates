# 1.0.986 — published

Fuel › Report: the summary band and the financial details panel are restyled in dark mode only.
Fuel window: driver names are shown in capital letters (display only).

## What changed (dark mode only)

| Part | Before (1.0.985) | After (1.0.986) |
|---|---|---|
| Band background | yellow label row, white value row | same dark colour as the table rows |
| Band outline | 1px strong yellow, 3px corners | 1px gold, 8px corners |
| Dividers | yellow | same dark divider colour as the table |
| Labels | dark text on yellow | soft gold text on dark |
| Values | dark text on white | white; Discount green, Discounted price blue, Price / gal red (brighter dark-mode shades) |
| Arrow in Discount % | pale box with border | plain gold chevron, faint highlight on hover |
| Financial details panel | white with yellow outline | dark with gold outline, dark tiles |
| Sizes, spacing, order, numbers | – | identical |

Light mode: unchanged. Print: unchanged.

Only style rules were added, all limited to dark mode. No program logic, data or database change.

## Checks (real runs in the test build)

- Light mode: every measured style, position and size of the band and the open panel is identical to 1.0.985,
  and the screenshots are pixel-identical (closed and open).
- Print: the print document is byte-identical to 1.0.985, both when printed from light and from dark mode,
  and still contains the light (yellow) band.
- Dark mode: positions, sizes, fonts, padding, border widths and all texts are identical to 1.0.985;
  band background equals the table row colour; no light fill anywhere in the band or panel;
  1px gold outline; labels gold (contrast 9.1); values contrast 7.7 or better; panel text contrast 4.5 or better;
  arrow has no box and gets a faint highlight on hover; the narrow 4-column layout uses the dark divider too.
- No script errors.
- Existing suites on 1.0.986: 1.0.982 suite 56 pass / 0 fail; right-click menu and delete suite 26 pass / 0 fail;
  print suite 6 pass / 0 fail; sign-in smoke test clean.

## Driver names in capitals

| | Before (1.0.985) | After (1.0.986) |
|---|---|---|
| Names typed in mixed case | shown as typed | shown in capitals |
| Where | – | Report, Purchases, State Mileage, right-click menu, review and truck windows, printed report |
| Saved names, search, sorting, matching to HR | – | unchanged |

Checks: every name on the Report tab is shown in capitals while the stored names stay as they were;
"+ driver" and "Inactive" keep their normal text; search by a lowercase name still finds the driver;
row order identical to 1.0.985; printed report, right-click menu header, truck window and Purchases tab
show capitals; nothing is written to the cloud by the change; no script errors.

## Truck window: false "unsaved changes" question

| Action in the truck window | Before (1.0.985) | After (1.0.986) |
|---|---|---|
| Pick a reason, un-pick it, close | asks about unsaved changes | closes, no question |
| Pick two reasons, remove both, close | asks | closes, no question |
| Type a note, delete it, close | asks | closes, no question |
| Reopen a saved reason + note, change and put back, close | asks | closes, no question |
| Real change (reason picked, note typed, saved reason removed) | asks | still asks |

Cause: the window marked itself "changed" on any click or key press. It now compares the reasons and the
note with what the window opened with. Checks: 8 pass / 0 fail on 1.0.986; the same script on 1.0.985
reproduces the problem (3 of the cases ask).

## Not run

- Full regression gate and the Supabase test branch (style-only change).

## Published

Published to live on Dec 11 on the owner's instruction. Publish checks: 42/42 protected lines restored, name set unchanged,
release notes 477 → 478 with the old entries untouched, sign-in smoke test clean, served file identical to the built file.
The owner chose to publish without waiting for the final full run of the Fuel suites on the last rebuild.

## Fuel suites on the final build (finished after publishing)

- 1.0.982 suite: 55 pass, 1 differs (the check expects a driver's name in title case in the review window; it now shows capitals, as requested).
- Right-click menu and delete suite: 26 pass / 0 fail. Print suite: 6 pass / 0 fail.
- Unsaved-changes checks: 8 pass / 0 fail. Capital-names checks: 9 pass, 1 test-script mistake (truck window confirmed in capitals by a direct check).
- Summary band: light mode identical to 1.0.985, dark mode identical to the earlier measurement. Sign-in smoke test clean, no script errors.
