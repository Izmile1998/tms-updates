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
