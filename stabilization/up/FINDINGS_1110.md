# 1.1.10 – a fuel save refused by the database

## What happened on production (read-only investigation, nothing changed)

| Step | Result |
|---|---|
| Relay's one-row-per-product report imported earlier | Its lines were stored under Relay purchase identities, labelled "Other card", with gallons to 2 decimals |
| The "All Transactions" file for the same purchases imported on 1.1.9 | 1.1.9 saw 3-decimal gallons and rewrote those lines in place ("corrected by Relay") |
| Save to the database | The fuel guard refuses any change to the amounts of an existing purchase line. The week could not be saved |
| App | Showed "Cannot reach the database / Offline" and retried every few seconds |

The in-place correction added in 1.1.9 had only been tested against the stand-in backend, which did not contain the
fuel guard. The stand-in now enforces the same rule (`fuel_guard` option: `old` = production today, `new` = proposed).

## Changes

| # | Change | Where |
|---|---|---|
| 1 | A save the database refuses (a protection rule or a permission) is not treated as a lost connection. No "Offline", no automatic retry. It is tried once, then waits for "Try again" | `p46_sync1110.py` (save loop, `v1110Refusal`) |
| 2 | Status line: "1 change was refused by the database — click for details" | `p46_sync1110.py` (`cloudStatusPaint`) |
| 3 | Sync details: connection stays "Live"; the list is shown under "Changes that need you" in plain words (for example "Fuel purchases · week of Dec 7 – 13, 2026") with the server's reason, the line count, "Try again" and "Copy details". Copy diagnostics has a `refused` list | `p46_sync1110.py` (`v1110Cards`, `v1110Name`) |
| 4 | Fuel notice after an import says the database refused the save when that is the case | `fuel976.js` (`Store.commit`) |
| 5 | Undo of an import that corrected lines is itself a logged correction: the undone version joins the line's history | `fuel976.js` (`undoBatch`) |
| 6 | Relay's one-row-per-product report is labelled "Relay" | `fuel976.js` (`buildPreview` wrapper) |
| 7 | Database change (applied to production on Dec 15 after the owner's approval; changes no data): the guard accepts an amount change only when the line's earlier history is untouched and exactly one history entry is added that holds the replaced amounts, the import they came from, who and when. Everything else in the guard is unchanged | private SQL + rollback, shown to the owner |

A real connection failure behaves as before (kept on the computer, retried by itself, shown as "Cannot reach the database").

## Tests

Results are in the report to the owner and in `evidence/t1110_1110.json` (check names only).

- Stand-in backend with the production guard: the incident is reproduced on 1.1.9 (several attempts in 40 s, "Offline") and checked on 1.1.10.
- Isolated test database with the proposed guard: direct checks as a signed-in test user, every check rolled back.
- Existing Fuel suite (`t119`) on 1.1.10 with the proposed guard.

## Not verified

- The full regression gate was not run.
- The exact 51 production lines with their local values: the local copy exists only on the owner's PC.

## Applied on production (Dec 15, owner approved)

| | Before | After |
|---|---|---|
| Fuel guard function | refuses every amount change of an existing line | accepts a logged correction; otherwise identical (same definition as on the test database, compared by checksum) |
| The stuck week | 355 lines on the server, save refused | saved by the owner's own PC: 446 lines, 51 corrected lines each with one history entry |
| Week totals on the server against the owner's Relay figures | – | gallons, retail, discount, billed, DEF and total all equal to the cent |

No record was edited by hand. A rollback script for the function is kept privately.

## Published

1.1.10 was published to live on Dec 15 after the owner's "publish". The served file matches the tested build's live file (checksum in `live/version.json`). Rollback: restore `live/` from the 1.1.9 publish commit.
