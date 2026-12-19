# 1.1.15 (test build) - Invoices: the dispute email starts from the dispute you opened

**Problem in 1.1.14.** Opening the email on a dispute filled it from the best-matching saved email. The owner's saved
emails are write-ups of one specific case, so another dispute's charge name and story appeared on an unrelated dispute.
Separately, the standard email named the charge from the raw invoice line, not from the dispute's Charge Description.

**Fix (`up/p51_dmail1115.py`).**
- Opening the email never copies a saved email in on its own. It is the standard email built from this dispute (or the text saved with "Save for this dispute").
- Saved emails are applied only with My emails > Use. A grey strip says how many are saved and has "Use a saved email".
- The charge named in the email is the dispute's Charge Description when the user typed one. The pre-filled audit reason is not treated as typed; then the invoice line text is used as before.
- No storage change. Saved emails and disputes are untouched.

| | 1.1.14 | 1.1.15 |
|---|---|---|
| Open email on a dispute, other emails in memory | another dispute's text copied in | this dispute's own standard email |
| Charge name | invoice line text (or the saved email's) | typed Charge Description, else invoice line text |
| Saved emails | applied automatically | applied only on "Use" |

**Real test on the stand-in.** `t1115`: 24 pass / 0 fail. Dispute-window test (1.1.13): 9 pass / 0 fail. Smoke: no errors.
Long regression not run (owner's request). Not published.

**Separate finding, not fixed here.** On live the AI button answers "The AI did not return a filter". That sentence is
not in the app; it comes from the AI helper (Cloudflare worker), also when the request is sent the old way. The worker
source is not in this repository.

**Published** as 1.1.15 (main 2acdf09, sha256 22e6f7b3…c4b3). Publish checks: 42/42 production lines restored, build marker correct, 0 test strings, only the production database host, smoke clean, served checksum matches version.json.
