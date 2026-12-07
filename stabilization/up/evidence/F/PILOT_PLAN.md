# Pilot plan — Wade's and Damon's computers (after you say "publish")

Build: 1.0.967 (includes 964–966). Nothing below starts until you say "publish".

## Before
1. You choose how the pilot gets the new build:
   * **(a) Pilot copy:** 1.0.967 published at a separate address that only Wade and Damon use; everyone else stays on
     the current build (1.0.962). 962 and 967 working on the same data at the same time was tested (`tF_mixed`, 4/4).
   * **(b) Everyone at once:** publish over the current build; Wade and Damon are the first to check.
2. Read-only snapshot of production query statistics just before publishing (same query as
   `prod_query_stats_2026-12-07.json`).
3. Both computers: everything saved (the sync status shows nothing waiting) before the first start on 967.

## Day 1 on each computer (about 15 minutes, with Wade/Damon)
- [ ] Opens; sign in; the status shows the right company; "What's new" lists 1.0.967.
- [ ] Work Orders: open, scroll to the end, open a work order with Enter and with a double-click, arrow keys, Home/End.
- [ ] Edit and save one work order; it appears on the other computer within a few seconds.
- [ ] Both open the same work order: the second gets "open … Read-Only"; after the first closes it, the second can edit.
- [ ] Invoices: select a line, press Refresh; the line stays selected.
- [ ] Penske invoice: the AAA Lease Report for November shows 585512 $4,896.92 and the four-truck total $17,186.61.
- [ ] **Exports on Windows (not tested so far):** Excel export and PDF from Invoice Reports, AAA Lease Reports and
      Work Orders open in Excel / the PDF viewer with the right numbers.
- [ ] Print one work-order list and one invoice: same as before.
- [ ] Optional: Settings › Theme › Look › Modern Compact on one computer; the other stays Classic; screen readable at
      their usual size; switch back works.
- [ ] Unplug the network for a minute, make an edit, plug back in: saved, nothing to review.

## Days 2–5
- Normal work. Report: anything slower, any "needs review" item, any message they don't understand.
- Daily (read-only, 2 minutes): production query statistics compared with the snapshot — the full-resync statement
  must not grow; saves should track actual work.

## Stop and roll back if
- A save is lost or shows on the wrong record, totals differ from the old build, or the app does not open.
- Roll back: point the computer(s) back to 1.0.962. Going back from 967 to 962 with a change waiting was tested
  (RB4 re-run with 962/967: the waiting change is sent and shown). Database changes C1 are already on production and are independent of the app build.

## Done when
- Five working days on both computers with no stop item; exports checked on Windows; statistics normal.
  Then everyone moves to 1.0.967 (if option (a)).
