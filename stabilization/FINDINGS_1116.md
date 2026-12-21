# 1.1.16 (test build) - Fuel: miles from Samsara, preview stage

**Proof first.** Samsara trips (`/trips/stream`, `finalDistanceMeters`, whole trip on the US Eastern day it ended)
against the owner's Truck Mileage file for one week: total within 0.2 miles (0.0001%), all 56 trucks within 0.1 mile.

**What this build adds (app, `up/p52_automiles1116.py`, `up/v1116_auto.js`).**
- Fuel settings (gear button, Master only): switch "Get miles from Samsara automatically" (locked off until saving is
  switched on at the server), "Fetch now" for a date range, and **Preview**.
- Preview asks the server, shows trucks, days, miles, what would be added / changed / kept from an uploaded file, and
  vehicles that match no PCS truck. It saves nothing.
- Miles chip: "· auto" when the period's miles came from the automatic run (hover: last update, truck count); amber
  "Samsara not reached · Retry" when the switch is on and the last run failed or is older than 30 hours. The chip reads
  stored marks only - the window makes no server call when it opens or redraws.
- A dropped Truck Mileage file always wins over an automatic figure for the same truck and day (also when the figure is
  equal), the automatic figure stays in the day's history, and Undo of the file brings it back.
- Truck of an automatic record: Samsara vehicle ID first, then the unit. Unmatched vehicles go to Needs review and stay
  out of the totals. No new storage: the same weekly day-record lists an uploaded file uses.

**Server (`up/samsara_v3/`, NOT deployed).** `samsara-mileage` version 3 = version 2 + `miles.js` and one block in
`index.ts`: question `miles` with `preview: true`, signed-in Master only, reads Samsara and the stored day records,
writes nothing. `run` and non-preview answer "saving is not switched on". Saving, the web-call add-on and the daily
schedule are a later, separately approved step.

| | Before | After (this stage) |
|---|---|---|
| Where miles come from | dropped Truck Mileage file | the same; plus a preview of what Samsara would give |
| Server writes | none | none |
| Fuel window calls Samsara on open | no | no |

**Real tests.** Server plan against the real week of trips and the file's stored records: 20 pass / 0 fail (file week:
all 392 truck-days "kept from file", total equal to the file). Browser test on the stand-in: 43 pass / 0 fail.
Dispute email test 24/0, dispute window test 9/0, smoke clean. Long regression not run (owner's request).
Not published; function version 3 not deployed.

**Deployed and published.** `samsara-mileage` version 3 is live (preview only; without sign-in 401, server key cannot ask for miles, the trips question still works). App published as 1.1.16: 42/42 production lines restored, build marker correct, 0 test strings, only the production database host, smoke clean, served checksum matches version.json. Version 2 source stays in `up/samsara_v2/` for rollback. Saving, pg_net and the schedule are not enabled.
