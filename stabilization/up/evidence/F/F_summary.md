# Stage F — Financial, multi-user and traffic checks (build 1.0.967)

Nothing was changed on production. Production was only read (two read-only queries, below). Multi-user and traffic
tests ran on the real isolated test branch with real sign-ins (izzy, wade, damon test accounts), separate browser
contexts = separate computers.

## 1. Financial regression — Penske November invoice (number withheld in this public repo)
The invoice PDF is not on this machine, so the PDF *reading* step could not be run. Instead, the invoice **exactly as
production stores it** (read-only: 10 lines, stored total $30,746.69, 2 substitute lines) was put into a test copy
with the AAA test setup used by `tools/tpk2.py`, and the same money checks were run on 1.0.965 and 1.0.967.
The test script and the stored copy (driver names and customer number removed) are kept in the private folder,
not in this repo.

| Check | Expected | 1.0.965 | 1.0.967 |
|---|---|---|---|
| Unit 585512 line | $3,582.58 | 3,582.58 | **3,582.58** |
| Substitutes of 585512 (2 lines) | $1,314.34 | 1,314.34 | **1,314.34** |
| 585512 allocated (AAA) | $4,896.92 | 4,896.92 | **4,896.92** |
| 585615 / 588187 / 587198 | 4,074.82 / 4,174.20 / 4,040.67 | same | **same** |
| AAA four-truck total | $17,186.61 | 17,186.61 | **17,186.61** |
| Only the four AAA trucks charged (non-AAA not counted) | 17,186.61 | yes | **yes** |
| Invoice lines total | $30,746.69 | 30,746.69 | **30,746.69** |
| Substitute label, tooltip (2 subs $1,314.34), note wording | as in 1.0.950+ | yes | **yes** |
| Invoice Reports (AAA on/off, unit and line views, 588295 = 2,460.48) | as before | yes | **yes** |
| **Result** | | **22/22** | **22/22** |

**Not Tested:** reading the PDF itself (upload → parsed lines) and the duplicate re-upload check — they need the PDF
file. They were tested in earlier stages (t950/tpk2) and 1.0.966/967 did not change the PDF reader.

## 2. Multi-user scenarios (real test branch)
| Suite | Result |
|---|---|
| `real/treal_a.py` RA1–RA10 on 1.0.967 (`treal_a_b967.json`) | **10/10 PASS**: different records at once; same record, different fields (offline); older offline edit after a newer one; same field after seeing the other change; same invoice total on two computers (review item); list deleted while offline; old delete-all from an earlier version; same account on two computers; connection drop and return; "Use my change". |
| `real/tF_multi.py` F1 three users, three work orders at the same moment | **PASS** — all three on the server and on all three computers, nothing to review |
| F2 three users, three fields of the same work order at the same moment | **PASS** — all three kept everywhere |
| F3 work-order lock across computers (`tF_multi_b967_r2.json`) | **PASS** — Damon: "Work Order #W1 is open by wade… Read-Only"; cannot change; Wade closes → released on Damon's computer in 0.5 s, he can edit. (First run marked FAIL only because the test missed the notice text; `tF_multi_b967.json`.) |
| F4 lock left by a computer that dropped off and closed | **PASS** — lock expired by itself after 59.6 s; Damon can edit |
| F5b Damon has W3 open and saves; Wade presses Delete on W3 | **PASS** — Wade told it is open by Damon; nothing deleted; Damon's change kept |
| F6 both offline, same field (odometer) different values | **PASS** — one value everywhere; the other value kept for review with both values |
| F5 raw race: delete and save of the same work order in the same second, **without** the work order open | **FAIL — existing behaviour (same on 1.0.962 = production, 2 runs, and 1.0.963, 3 runs)**: the delete wins; Damon's change is not kept; sometimes he gets a "deleted" review item, sometimes nothing. Through the app this needs the work order to be edited without its window open (the lock in F5b prevents it in the normal path). Open item; not changed without your decision. |
| `real/tF_mixed.py` **1.0.962 (production) and 1.0.967 used at the same time** (`tF_mixed_b962_967.json`) | **4/4 PASS** — different records; same record different fields; offline edit + reconnect; no page errors. Supports a pilot where only some computers run 967. (Also 4/4 with 963: `tF_mixed_b963_967.json`.) |
| `real/tF_rb.py` (RB3/RB4 of Release B, re-run with 962 ↔ 967; `treal_b_F_962_967.json`) | **2/2 PASS** — a computer on 962 with a change waiting opens 967: data moved (4 moved, 4 verified, 0 failed), change saved, "All changes saved". Rollback: 967 with a change waiting goes back to 962: 962 sends it and shows it. |

## 3. Traffic
* **Production, read-only** (`prod_query_stats_2026-12-07.json`, statistics since 28 Nov): the old full-resync
  statement is still at **14,805 calls — it has not run since the baseline**. Production runs 1.0.962, so
  the after-publish comparison is a follow-up (same query, compare with this snapshot; in the pilot plan).
* **Test branch, same scripted 6-minute two-computer session** (`traffic_test_branch.json`):
  **1.0.962 (production) 77 queries (~87 ms DB time) → 1.0.967 66 queries (~76 ms)**, 11 fewer (−14%), mostly fewer
  single-key reads (27 → 20) and fewer repeated saves (18 → 14). (1.0.963, a test build: 69.) No build here sends the
  old full-resync query. Absolute numbers depend on how busy the session is; the comparison is like for like.

## 4. Windows exports (Excel/PDF on a real Windows PC)
**Not Tested** — no computer use was granted. Covered by the pilot checklist.

## 5. Pilot
`PILOT_PLAN.md`.
