# 1.1.14 (test build) - Invoices: dispute emails can be saved and remembered

**What is new (`up/p50_dmail1114.py`, `up/v1114_dmail.js`).**
- After the email text is edited or pasted, a strip appears with **Save for this dispute** and **Add to memory**.
- *Save for this dispute* keeps the subject and text on that dispute (`mailSubj`, `mailBody`), so reopening the email shows it instead of a fresh draft. "Back to standard" removes it.
- *Add to memory* stores the text as a named example in a new list `db.dispMail`; the greeting, charge, amount, invoice, unit, date and lessor are swapped for placeholders. New drafts are written from the best-matching example (same kind of charge, then same lessor, then newest) with each dispute's own details; the strip says which example was used and offers "Use standard".
- **My emails (n)** lists the examples with Use and Remove (asks first).
- The AI button sends up to three examples with the request. If the helper refuses that request it is sent again the old way, so the button keeps working.
- Paste from Outlook keeps bold and red and drops fonts, classes, images and scripts (the pasted page is read without being attached to the app).
- Also fixed: with several charges on one unit, the email named the first charge instead of the disputed one.

**Storage.** No database structure change. One new saved list (`db:dispMail`) is created by the app the first time an email is added to memory. The production save rules were read (read-only): they only guard fuel, users, work orders and mass deletes of named lists, so the new list is accepted.

**Real test on the stand-in (uploaded invoice, real buttons, simulated Outlook paste, simulated AI helper).**
`t1114`: 23 pass / 0 fail. Dispute-window test from 1.1.13 re-run on this build: 9 pass / 0 fail. Smoke: no errors.

| | 1.1.13 | 1.1.14 |
|---|---|---|
| Edited email after closing the window | lost, fresh draft | kept if saved for the dispute |
| Own wording for future disputes | not possible | saved examples, used automatically |
| AI button | fixed request | request includes saved examples |
| Email for 2nd charge on the same unit | named the 1st charge | names the right charge |

**Not verified.** Whether the Cloudflare AI helper actually follows the examples (its code is not in this repo; the app sends them inside the question text, which it most likely passes on). Long regression not run (owner's request). Not published.

**Published** as 1.1.14 on Dec 19 (live checksum verified). Rollback: restore `live/` from commit 1f3483b.
