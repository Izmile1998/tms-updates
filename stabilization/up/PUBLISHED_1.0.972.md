# Published 1.0.972 (includes 1.0.971)

- `main` commit 8a852b5, files `live/index.html`, `live/version.json`, `live/notes.json`.
- `version.json`: build `1.0.972`, sha256 `4855d90f6f7cc32ee1985749735f5cc9a9efdd8ef36715e8a6a50f88541e8752`.
- Made with `tools/mklive.py` from the tested build `TMS_v1.0.972.html` (production lines restored: 42 of 42;
  fleet starter list shipped empty).
- Checked after the push: the served `version.json`, `index.html` (same sha256) and `notes.json` (1.0.972, 1.0.971 on top);
  the served page opens to Sign In with no errors (outside network blocked during the check).
- Production database change for this release (approved before publishing): `kv_take_backup()` also backs up
  estimate templates, price lists, estimate settings and invoice disputes.

## Rollback
Republish the previous production file as 1.0.973 (never re-use a lower build number, or the app will not offer it):
`git show bd028fe:live/index.html > live/index.html`, change the version line in it to 1.0.973, set `version.json`
to build `1.0.973` + the new sha256, add a short 1.0.973 entry to `notes.json`, commit and push to `main`.
Data written by 1.0.972 (notes with `nid`, per-entry dates) is read by the old build as ordinary notes.
