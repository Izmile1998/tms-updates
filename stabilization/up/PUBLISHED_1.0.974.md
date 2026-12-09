# Published 1.0.974 (includes 1.0.973), 9 Dec 2026 (owner: "finish everything and publish")

| Step | When (UTC) | Result |
|---|---|---|
| `main` acf748d: `live/index.html`, `live/version.json`, `live/notes.json` | 10:24 | build `1.0.974`, sha256 `f7e553981c26cb97c4de940b79474ab8b47876d2619011a396c3ee23bdf13afa` |
| Production file | before push | made with `tools/mklive.py` from the tested `TMS_v1.0.974.html`; production lines restored 42 of 42; fleet starter list empty; no names that were not already in 1.0.972 |
| Served copy checked | 10:25 | `version.json`, `index.html` (same sha256) and `notes.json` (1.0.974 on top) served from `main`; the page opens to Sign In with no errors |
| Notes conversion (Westmore, `conv974_notes.py` output) | after the publish | backup of `db:citations` and `db:leaseDisp` first; 2 citations (18 dated entries) and 6 disputes (17 entries + 6 subjects) converted; every converted record matches the dry run exactly; list sizes unchanged (45 / 33); 0 other records changed |
| Correction | right after | one entry's 11 non-breaking spaces (between the icons and the text of a signature) had become plain spaces when the SQL was sent; restored, so the entry matches the original exactly |

Production database changes in this release: only the notes conversion above (and, the day before, Straight2it: 47 inspections loaded and notes on 4 of them).

## Rollback
1. App: republish the previous production file as 1.0.975 (never re-use a lower build number):
   `git show 8a852b5:live/index.html > live/index.html`, change `APP_BUILD` in it to `1.0.975`, set `version.json`
   to build `1.0.975` + the new sha256, add a short 1.0.975 entry to `notes.json`, commit and push to `main`.
   1.0.972 reads the converted notes as ordinary dated notes; only the pinned dispute subject (`subj`) is not shown.
2. Notes (only if the conversion itself must be undone): restore `db:citations` and `db:leaseDisp` for westmore from
   the `kv_backups` rows taken just before the conversion on 9 Dec. Notes added after it are lost for those two keys.
