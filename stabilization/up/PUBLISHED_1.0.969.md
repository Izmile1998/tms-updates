# 1.0.969 published — 8 Dec 2026 (owner said "publish")

| Step | When (UTC) | Result |
|---|---|---|
| Precheck (read-only) | 12:36 | prerequisites present (is_active, is_master, tms_known_company); no lock tables; guards kv_guard_global, kv_guard_mass_delete |
| C4_backup_before_969.sql | 12:37 | kv_backup_969: 17 keys (westmore 10, straight2it 7), identical to live data, RLS on, no policies |
| C3_wo_lock_persistent.sql | 12:37 | 14 lock functions identical (md5 of each function body) to the tested file; trigger kv_guard_wo_lock; anon has no access; helpers not callable |
| main bd028fe: live/index.html, version.json, notes.json | 12:38 | raw.githubusercontent serves build 1.0.969, sha256 fb86cf4d…fbb1 matches |
| Published file opened headless | 12:39 | sign-in screen, no page errors, no truck numbers held |

Rollback: PUBLISH_CHECKLIST_1.0.969.md (publish 1.0.962 code as 1.0.970, then C3_rollback.sql; C4_restore_trucks.sql only to undo the truck merge).
