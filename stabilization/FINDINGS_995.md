# 1.0.995 (published)

## What changed
Fuel: the message after importing a miles file shows the exact miles with decimals (same format as the Miles column) instead of a number rounded to whole miles. Nothing else changed.

| | 1.0.994 | 1.0.995 |
|---|---|---|
| Miles in the import message | rounded to whole miles | exact, with decimals |

## Checks (real runs)
- Miles suite 32 pass, 0 fail; fixture suite 7 pass, 0 fail; start-up smoke: no script errors.
- Not run: the older Fuel suites (the change is one number format in the message), full regression gate.

## Published
Live on `main` (commit ee9c161). Live file check: 42 of 42 production lines restored, notes 486 -> 487, start-up smoke clean, served file identical to the built file.
