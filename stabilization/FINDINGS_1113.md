# 1.1.13 (test build) - Invoices: New Dispute window no longer opens again and again

**Cause.** Every press of the flag button on an invoice line (and of "New dispute") created a
brand-new blank dispute with its own id, so the "already open" check never matched and each press
opened one more "New Dispute" window.

**Fix (`up/p49_dispute1113.py`).** In `LI.newD`:
- if an unsaved New Dispute window for the same invoice line (or the blank one) is already open, it is brought to the front;
- if that charge already has a saved dispute (same invoice, unit and amount), that dispute is opened instead of a second one;
- otherwise a New Dispute window opens as before.

**Real test on the stand-in (uploaded invoice, real buttons).**

| Check | 1.1.12 | 1.1.13 |
|---|---|---|
| Flag pressed 3 times on one charge | 3 windows | 1 window, in front |
| Different charge on the same unit | - | own window |
| Save, then flag again | - | opens the saved dispute, still 1 saved |
| "New dispute" pressed 3 times | - | 1 blank window; opens again after closing |
| Script errors | - | none |

Result: 9 pass / 0 fail. Smoke test: no errors. Long regression not run (owner's request).
Not published.

**Published** as 1.1.13 on Dec 19 (live checksum verified). Rollback: restore `live/` from commit 577efe0.
