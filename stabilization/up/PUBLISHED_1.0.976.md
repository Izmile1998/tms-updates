# Published 1.0.976, 10 Dec 2026 (owner: "complete all requests and publish")

| Step | When (UTC) | Result |
|---|---|---|
| `main` 033028b: `live/index.html`, `live/version.json`, `live/notes.json` | 20:59 | build `1.0.976`, sha256 `1720f911c81bbc70782bf48501a182bb0390fb98975ca24201fab37b7a32a7ca` |
| Production file | before push | `tools/mklive.py` from the tested `TMS_v1.0.976.html`; production lines restored 42 of 42; fleet starter list empty; no names that were not already in 1.0.975. The published build differs from the tested one by the release-note date only (Dec 11 → Dec 10, one character) |
| Served copy checked | 21:00 | `version.json`, `index.html` (same sha256) and `notes.json` (1.0.976 on top) served from `main`; the page opens to Sign In with no errors |

In this release: the one Fuel window (Report / Purchases / State Mileage, Relay files, driver links) and the Mileage
reports (Odometer / Distance / By State). See `FINDINGS_976.md`.

No database change. No fuel file was imported into production by this release: the first import is done in the app
(Fuel → Import), with its preview and Undo.

## Rollback
Republish the previous production file as 1.0.977 (never re-use a lower build number):
`git show f604656:live/index.html > live/index.html`, change `APP_BUILD` in it to `1.0.977`, set `version.json` to build
`1.0.977` + the new sha256, add a short 1.0.977 entry to `notes.json`, commit and push to `main`.
Tested for 1.0.975 on 1.0.976 data: the new fuel lists stay untouched in the cloud and are back when the new version is
opened again. The saved odometer history is not changed by either version's Mileage views.
