# Fuel miles from Samsara - investigation (no app change)

**Question.** Which Samsara call returns the same per-truck, per-day miles as the Vehicle Activity report (the source of
the uploaded Truck Mileage file)?

**Answer.** `GET /trips/stream` (`queryBy=tripStartTime`), field `finalDistanceMeters` (GPS distance of a finished trip).
Each trip's whole distance goes to the US Eastern day on which the trip **ended**. No odometer differences are used.

| Rule tried for a trip that crosses midnight | Result against the owner's file (one week, 56 trucks) |
|---|---|
| Whole trip on the day it started | total 0.70% off, 27 trucks more than 5 miles off |
| Split by time across the two days | total 0.32% off, 23 trucks more than 5 miles off |
| **Whole trip on the day it ended** | **total within 0.2 miles, every truck and every truck-day within 0.1 mile** |

To catch trips that started before the first day, the fetch starts one day earlier. Trips still in progress have no
final distance yet and are counted on the day they end.

**Server function `samsara-mileage` version 2** (`up/samsara_v2/`, owner-approved): adds the read-only question
`op: "trips"` in `trips.js`; `core.js` is unchanged from version 1 (`up/samsara977/`). It is reachable only with a
server-only key, of which the code holds just the SHA-256. Checked on the deployed function: wrong key 403; no key and
no sign-in 401; key with any other question 400. Nothing is written anywhere. Rollback: redeploy `up/samsara977/`.

**Schedule.** The database already runs a scheduled job (pg_cron). A daily run needs: `pg_net` enabled, the server key
in the vault, and a save path in the function. Not built.
