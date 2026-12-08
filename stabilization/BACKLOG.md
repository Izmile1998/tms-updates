# Backlog (owner-approved items for later builds; not in the current work)

## Cross-company dropdown for non-master users (owner's request, Dec 7, 2026) - later build, not now
Goal: a user listed in Westmore only can pick Straight2IT in the sign-in dropdown and open it (and the reverse).
- Today the app refuses at sign-in: "This account belongs to ... It cannot open ..." (sign-in handler, the check after
  "each company has its own users"; the same rule is in the live app).
- Change: drop that refusal for active users; keep the disabled-account check (status Disabled in the chosen company,
  or in every company the person is listed in).
- To decide/check first: which role the user has in a company they are not listed in (proposed: Standard, read/write
  as today), what the user list / Admin screens show for them there, and the "remember my user name" per company.
- Server: no change needed - records and files are already open to every active user (S1 v2 keeps only "known
  company folder + active user").
- Tests: real-app D1 (Westmore-only user picks Straight2IT) changes from "refused" to "opens, files work"; D2/D3 and the
  whole gate unchanged.

## Found in stage F (1.0.967) — needs a decision
- Delete vs. save of the same work order in the same second, when the saver does NOT have the work order open (so no
  lock): the delete wins and the saver's change is not kept; sometimes a "deleted" review item, sometimes none. Same on
  1.0.962 (production) and 1.0.963. In the normal path the lock prevents it (F5b). Options: always give the saver a review item with their
  values, or keep the deleted record when a newer change to it arrives. Evidence: up/evidence/F/F_summary.md (F5).

## Version numbering (owner, 8 Dec 2026)
After 1.0.999 the next build is 1.1.0 (never 1.0.1000); then 1.1.1 … 1.1.999, 1.2.0, and so on. The app compares
builds part by part (1.1.0 is newer than 1.0.999); upbuild.py does the same and refuses a third part above 999.
