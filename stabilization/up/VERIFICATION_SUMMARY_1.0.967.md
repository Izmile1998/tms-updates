# PCS TMS stabilization — verification summary (build 1.0.967)

**Nothing in this package is published.** Production runs **1.0.962** (`live/version.json`). Builds 1.0.963–1.0.967
go live only when the owner says "publish".

Builds (sanitized copies in `builds/`; `SHA256SUMS.txt`): 1.0.962 (production, reference), 1.0.963, 1.0.964,
1.0.965, 1.0.966, **1.0.967** = everything below. Each build rebuilds exactly from `source/upbuild.py`, `base954.html`
and the stage modules (`source/BUILD_96x.txt`). Release notes: `RELEASE_NOTES.md`.

Test environments: (1) local test copy with a stand-in database ("mock", headless Chromium); (2) the isolated
Supabase test branch with real sign-ins (izzy/wade/damon/stranger @pcs.test), the real client library, real live
updates, real row-level security. Production was only read, except the SQL the owner approved (section C).

## Done (tested, passed)
| Stage | What | Evidence |
|---|---|---|
| 0 Baseline | Production 1.0.962 copied and reproduced; read-only database checks; isolated test branch set up | `evidence/baseline/BASELINE.md` |
| A — 1.0.963 sync safety | Shared lists can no longer be deleted by a computer missing them; last-made change wins by the database clock; older offline edits kept for reference; plain status texts | gate suites `tsafety`, `tsyncaudit`, `trepro2`, `tsave2`, `tmulti_estimates`, `t963` (16/16); real branch RA1–RA10 |
| B — 1.0.964 storage | Large data moved to the app's local database, verified before the old copy is removed; full-storage handling; going back to an older version keeps waiting changes | `t964` 15/15; real branch RB1b–RB4 |
| C — server security | U5 hotfix, S1/P1 hotfix v2 and C1 round 2 **applied to production 7 Dec with the owner's approval** (and tested on the test branch first, with rollbacks). C2 (server work-order locks) tested 12/12 on the test branch, **not on production** | `sql/`, `evidence/releaseC/` |
| 1.0.965 Trucks | Inactivate/Delete work; 273006 one truck everywhere; Google-Sheet re-adds stopped; last row visible | T1–T9 PASS on the real branch (T1–T4, T6 fail on 964); gate 9/9 |
| D — 1.0.966 performance | Virtual Work Orders list (5,000 rows: open 640 → 250 ms, DOM nodes 93,053 → 4,187, printing still all rows); I4 selection kept on Refresh; our `unload` listener removed; list keyboard fixes; no growth in 7 windows × 30 cycles and 50 real sign-in/company-switch cycles | `evidence/D_summary_966.md` |
| E — 1.0.967 Modern Compact | Optional per-user look; Classic pixel-identical to 966 (22/24 window crops; the other 2 differ only in a clock); print identical in both looks (11/12, 1 Not Tested); per-user save on the real branch 8/8; side effects 8/8; window-growth bug fixed | `evidence/E_summary_967.md`, `evidence/shotsE/side_by_side/` |
| F — financial | Penske November invoice (as stored in production): 585512 $3,582.58; substitutes $1,314.34; allocated $4,896.92; AAA four $17,186.61; invoice $30,746.69 — 22/22 on 965 and 967 | `evidence/F/F_summary.md` §1 |
| F — multi-user | RA1–RA10 10/10 on 967; F1–F4, F5b, F6 pass (three users at once, same record three fields, cross-computer lock and its expiry, Delete refused while another user has it open, same field offline on two computers); **962 + 967 side by side 4/4**; **upgrade 962 → 967 and rollback 967 → 962 with a change waiting 2/2** | `evidence/F/` |
| F — traffic | Same 6-min two-computer session: 962 → 967 **77 → 66 queries** (−14%); old full-resync query: 0 in 962/963/967; on production still at the 14,805 baseline (has not run since) | `evidence/F/traffic_test_branch.json`, `prod_query_stats_2026-12-07.json` |
| Regression gate | 9 suites on every build 964–967, same results each time (tsafety 17, tsyncaudit 15, tsyncaudit2 2, tinv 0 failures, trepro2 3, tsave2 13, tmulti_estimates 33, t963 16, t964 15) | `evidence/gate_b96x_summary.txt` |

## Not Tested
* **Windows exports** (Excel / PDF opened on a real Windows PC): no computer use granted → in the pilot checklist.
* **Reading the Penske invoice PDF** (upload → lines) and its duplicate re-upload: the PDF is not on this machine;
  the money checks ran on the invoice as stored in production. The PDF reader code is identical in 962 (production) and 967; no stage module touches it.
* **AAA Lease Reports printing in Modern Compact**: it prints a PDF made from the data (no page styles); the PDF
  library does not load in the offline test copy.
* **Production traffic after publishing**: production runs 962; compare with the 7 Dec snapshot after publish.
* Screens on the office PCs (fonts/scaling): headless Chromium on Linux only → pilot.

## Open (known, not changed)
* **Delete vs. save in the same second without the work order open** (F5): the delete wins and the saver's change is
  not kept (sometimes a "deleted" review item, sometimes none). Same on 962 (production). The normal path is protected
  by the lock (F5b). In `BACKLOG.md`, needs a decision.
* Invoice table is not virtualized (1,000 lines: ~100 ms open, ~300 ms redraw).
* Browser Find (Ctrl+F) only finds Work Orders rows in view; the list's own search covers all.
* Ctrl+click does not add a line to an invoice selection (all builds).
* Users who turn on the existing "Compact density" still print tighter (since 1.0.811).
* C2 (server locks) stays off production until the app uses server locks. Cross-company dropdown app change: later
  build (`BACKLOG.md`). K1 not fixed (owner's decision). Public sign-up stays on (owner's decision).
* Data: rows "273006 SUB"/"SUBUNIT 273006" should be removed or renamed in the Google Sheet; odometer conflict for
  273006 (451,833 vs 570,338) to be confirmed; the 489872 variants were not merged.

## Not in this package (on purpose)
Credentials and the test password; served test copies; the security analysis and its scripts; the U5 and S1/P1 hotfix
SQL (security fixes, kept private; their texts were given to the owner in chat); the production invoice copy and the
financial test script that uses it; names, customer numbers and invoice numbers. In the packaged copies of the test
scripts and notes, the Penske invoice number, the customer number, the test-branch ID, one driver name and the company
e-mail address are replaced by placeholders (`tools/pack967.py`, which also scans every text file before writing).
