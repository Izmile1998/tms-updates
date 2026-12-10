# Published 1.0.975, 10 Dec 2026 (owner: "publish if all is good")

| Step | When (UTC) | Result |
|---|---|---|
| `main` f604656: `live/index.html`, `live/version.json`, `live/notes.json` | 14:25 | build `1.0.975`, sha256 `9ca6cc324442507f1b3405ae5475bb074cf9ec002cc0671cfe5bcff67db9bd40` |
| Production file | before push | `tools/mklive.py` from the tested `TMS_v1.0.975.html`; production lines restored 42 of 42; fleet starter list empty; no names that were not already in 1.0.974 |
| Served copy checked | 14:26 | `version.json`, `index.html` (same sha256) and `notes.json` (1.0.975 on top) served from `main`; the page opens to Sign In with no errors |

No database change in this release. Files uploaded before 1.0.975 keep their names.

## Rollback
Republish the previous production file as 1.0.976 (never re-use a lower build number):
`git show acf748d:live/index.html > live/index.html`, change `APP_BUILD` in it to `1.0.976`, set `version.json` to build
`1.0.976` + the new sha256, add a short 1.0.976 entry to `notes.json`, commit and push to `main`.
Files added with 1.0.975 keep their new names; 1.0.974 shows them normally (it ignores the extra `doc` / `orig` fields).
