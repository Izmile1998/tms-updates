# 1.0.991 (published)

## What changed
1. **Fuel window opens wide enough.** Each time the Fuel window opens it is widened once so its table needs no
   sideways scroll (never past the work area, never when maximized). If you make it narrower afterwards it stays
   as you set it until the next time it is opened.
2. **Selected rows: Condition text stays white** when pointed at (light and dark).
3. **"Fuelled, no miles" count no longer flickers.** For a week that includes today, the end odometer reading of a
   truck without a saved reading is re-read from Samsara every 10 minutes. Until the answer arrived, that truck
   counted as "no miles" for a second or two (1 -> 2 -> 1). Now the last answer of the same day stays in use until
   the new one arrives. Read-only: nothing saved, no extra Samsara calls, saved odometer history untouched.

| | 1.0.990 | 1.0.991 |
|---|---|---|
| Fuel window reopened after being left 850 px wide | opens 852 px, table cut by 170 px (sideways scroll) | opens 1026 px, nothing cut |
| Miles during the 10-minute Samsara re-read | "not available" until the answer arrives | previous miles stay, then the newer value |
| Samsara calls in that test | 2 | 2 |

## Checks (real runs on the test build)
- Window fit / hover: 11 pass, 0 fail (on 1.0.990 the narrow reopen is reproduced).
- Samsara re-read: 7 pass, 0 fail (on 1.0.990: 6 pass, 1 fail = the flicker).
- Earlier Fuel suites on 1.0.991: 1.0.990 suite 20/0, 1.0.989 suite 39/0, 1.0.988 suite 23/0.
- Start-up smoke: no script errors.
- Not run: full regression gate, Supabase test branch, the suites that need live Samsara answers.

## Published
Live on main as 1.0.991 (commit 5f8a33b). Served file compared byte for byte with the prepared file: same.
