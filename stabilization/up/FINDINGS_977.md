# 1.0.977 (test build, NOT published) – Samsara history in the Mileage reports, Ask AI mileage data, audit

## What changed
| Area | 1.0.976 | 1.0.977 |
|---|---|---|
| Mileage › Distance, truck without a saved reading on a boundary day | N/A | miles from Samsara's own odometer history (both readings from Samsara), row marked **S** |
| Mileage › Distance, truck with two saved readings | saved readings | unchanged |
| Fuel › Report, fuelled truck without a saved reading on a boundary day | Miles N/A, no MPG, no cost per mile, finding "mileage not available" | miles from the same Samsara fill (whole miles, marked **S**), MPG and cost per mile worked out; the open window fills in by itself when the answer arrives |
| Fuel › Report, truck with miles from saved readings, a weekly report or mileage records | those miles | unchanged |
| Mileage › By State | only entered / imported records | plus Samsara's state-mileage report for calendar months that have ended |
| Ask AI | no mileage report data | five read-only data sets: miles driven by day / week / month, odometer readings, miles by state |
| Saved mileage history, trucks, Fuel store | – | not written by any of this |

## How it works
```
PCS (signed-in user) --> server function "samsara-mileage" (checks the session, active account)
                              |  token from the server's secrets, never sent to the browser
                              v
                         Samsara API (read-only):  vehicle stats at a moment  |  IFTA vehicle report (month)
```
* Files: `p28_samsara977.py` (app), `samsara977/index.ts` + `samsara977/core.js` (server function).
* The app asks only when a view needs it (a period with N/A rows, or a month for By State), once; answers are kept
  in a separate browser database (`pcsSamCache`), not in the storage PCS uses for its data.
* A truck is matched to its Samsara vehicle with the same rule as the live map (stored Samsara id, then the unit
  number in the vehicle name) but nothing is stored or linked by these views.
* A truck that has its own entered or imported state records in a month keeps those; Samsara fills the others.
* Samsara publishes the state miles of a month only after the month has ended; weeks and custom ranges show a hint
  instead of an estimate.
* Without the function or the token the views behave exactly as in 1.0.976.

## Server side
* Function deployed on the isolated test database and tested there (no session: refused; anonymous key: refused;
  signed-in active user: answered). Deployed to production with the owner's approval on Dec 11 (additive, read-only; no database change). The app that calls it (1.0.977) is not published.
* Secret needed on the production server: `SAMSARA_TOKEN` (read-only token: Read Vehicle Statistics, Read IFTA (US)).
  Other companies: `SAMSARA_TOKEN_<COMPANY>`.
* No database change. Rollback: delete the function and the secret; the app falls back to 1.0.976 behaviour.

## Tests (real Samsara answers; PCS data in the isolated stand-in; expected values computed separately)
| Suite | Result |
|---|---|
| `tsam` – Distance fill, unchanged rows, By State month / quarter / open month / week, entered records win, exports, Ask AI data sets, history and trucks untouched, asked once, kept after reload, three failure modes, two looks, no script errors | 24 of 24 |
| `tfsam` – Fuel report: N/A without the service as in 976; with it every fuelled truck filled without a click and equal to the separate calculation and to Mileage › Distance; MPG worked out; S marks; rows with saved readings unchanged; history and fuel records byte-identical; service down / error keeps N/A; recovery; a note being typed is not redrawn over; no script errors | 12 of 12 |
| Matching against the production truck list (read-only copy) | all state rows matched; Distance values equal the separate calculation |
| Real app + real sign-in + deployed function on the test database | function reached, "not switched on" shown to an admin, no errors |
| Work-order locks on the real test database (`tL968`, build 976) | 13 of 13 |

## Audit notes
* Work-order lock: the two failing stand-in tests (S16, G3f) fail because the stand-in server has no lock functions;
  on the real server the same scenarios pass (L1, L13). No app change needed.
* Same odometer reading saved on two computers: a later save replaces an earlier one; only two saves from the same
  starting point at the same moment keep the higher reading. No change.
* Found and fixed before release: the Samsara answer cache first used the browser storage PCS keeps its own data in;
  moved to a separate database so it can never crowd PCS data.

## Limits
* Fuel report: a truck whose saved reading did not change although fuel was bought stays N/A (not replaced from Samsara).
* Ask AI's conversation service could not be reached from the test environment; its data sets and queries were
  tested directly.

## Published
1.0.977 published to `main` on Dec 11 with the owner's "publish" (commit a5e14bb). Served file verified identical to the tested publish file; version file fingerprint matches.
