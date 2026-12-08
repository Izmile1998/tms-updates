# 1.0.972 — note dates and repeated uploads (not published)

## 1. Lists uploaded every few seconds with nothing changed
**Cause.** The database returns each record's fields in its own order. Records created on a computer keep the
app's field order there. After an upload the app kept the database's text as its "last synced" copy, but left the
computer's copy alone because the content was the same. On every later save (truck positions, mileage — every few
seconds) it compared the two copies **as text**, saw a difference and uploaded the whole list again, without end.
It only affected lists with records created on that computer (here: Citations and Estimate templates).

**Fix.** When the two texts differ but have the same length, the content is compared; same content = no upload.
After an upload that changed nothing, the computer's own text is kept as the synced copy.

**Before / after, 10 minutes, one computer, background saves every 8 s, nothing changed**
(test stand-in that orders fields the way the real database does):

| Build | Citations uploads | Estimate template uploads | Truck positions (real changes) |
|---|---|---|---|
| 1.0.969 | 150 | 149 | 149 |
| 1.0.972 | 0 | 0 | 149 |

Per minute, 1.0.969: 15, 14, 16, 14, 16, 14, 16, 14, 16, 15. 1.0.972: 0 every minute.

**Same cause, found by the gate: Estimates.** Each estimate (and each shared template / price) was compared with its
stored copy as text. With the database's field order, every save rewrote every such estimate; the other computer
then asked "Estimate #… was also changed on another computer — which version should be kept?" although nobody
changed it, and a refresh right after typing could reopen without the change. The 1.0.969/971 builds fail these two
gate tests (tmulti estimates, tsave2) as soon as the test stand-in orders fields like the real database; 1.0.972
passes them with both orders.

## 2. Note dates
Windows with dated notes, checked one by one:

| Window | Before | Fixed in 1.0.972 |
|---|---|---|
| Citations (also inspections and truck chain notes shown with the same note board) | Entries sorted as text (old imported entries without a time zone landed in the wrong place); Last update used the UTC day (evening entries showed the next day); a new entry was always "now"; only a whole day could be re-dated; two computers editing the same notes: one list replaced the other | Sorted by real time; Last update = local day of the newest entry; optional date for a new entry; one entry can be re-dated on its own (calendar button); notes merged entry by entry |
| Invoice disputes | Same as Citations | Same fixes |
| Work orders | Entries already kept their own date and time; a new entry was always "now"; two computers adding at the same moment: the newer save replaced the whole notes text (by design of the old merge; not reproduced in a test) | Optional date for a new entry; entries added on two computers at once are both kept |
| Drivers, Trucks (history) | System history written by the app, not editable notes | No change needed |

Rules now: every entry stores its own full date and time; adding never changes other entries; a typed date is kept;
groups newest first; entries newest first inside a day.

## 3. Deletions reported in the sync log
All were made with Delete in the app on the owner's computer; the owner confirmed they were intentional.
Nothing restored.

## 4. Backups (production, approved)
`kv_take_backup()` now also backs up estimate templates, price lists, estimate settings and invoice disputes
(before: no backup existed for these).

## Tests (final build)
- Notes, Citations, two computers + a third signing in (t972notes): **17 of 17**. The owner's steps (group date,
  entry with a typed date, entry without a date), invalid date refused, one entry re-dated alone, real-time order with
  mixed stored formats, Last update = local day, two computers editing the same notes at once (both kept on A, B and the
  server), 60 s idle = 0 citation uploads, app opened again on the same computer, another computer.
  1.0.969: 6 of 17 (repeated uploads: 7 in 60 s; most other failures are because the date box and per-entry date did
  not exist there, so it is not a like-for-like comparison of the concurrent-edit case).
- Work orders and Invoice disputes (t972ui): **7 of 7** (date box, typed date saved, dispute entry re-dated alone,
  groups, Last update).
- Merge / date unit checks: **11 of 11**.
- 10-minute upload counts: table in section 1.
- Full regression gate, with the test stand-in ordering fields like the real database:
  tsafety 16 pass + G3f (expected, old local-lock check); tsyncaudit 15/15; tsyncaudit2 S16 (expected, same);
  tinv, trepro2 pass; tsave2 13/13; Estimates two computers 33/33; t963 16/16; t964 14 + M4 failed once under load,
  then 3 of 3 alone (with both field orders; t964 always tests the fixed 1.0.964 copy).
  The first gate run found two problems in 1.0.972 that were fixed before this run: work-order notes typed by hand on
  two computers were combined instead of flagged as a conflict (now only stamped entries are combined), and the
  Estimates text comparison (section 1).
