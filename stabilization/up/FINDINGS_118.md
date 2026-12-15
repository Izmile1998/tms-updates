# 1.1.8 – Fuel: simpler header, idle trucks hidden, Metric guide updated (published Dec 15)

Built on 1.1.7. The Fuel module source (`fuel976.js`, `fuel976.css`) is edited in place and one new patch,
`p44_fuel118.py`, rewrites the content of the Metric guide window. No database change. No formula, stored record,
import, integration or other PCS module is changed.

## What changed
1. **Report header.** Six figures in one row, each with a small icon and one short line under it:
   Miles driven · Total billed · Total saved · Diesel gallons · Diesel price / gal · Saved / gal.
   A **Details** button opens a compact panel: Billed breakdown (Diesel, DEF, Fees with their share), Diesel savings
   (before discount, diesel cost, saved %), and "Compared to <period before>" (Total billed, Miles, price per gallon).
   Details is closed on first use; the choice is remembered per user (same preference record as before).
   Opening and closing is a short height animation; with "reduce motion" it switches at once.
2. **No cause is assumed.** The old "… more miles" explanation of a higher bill is gone. The comparison only lists
   the differences.
3. **Amber \*.** Next to a miles comparison when the trucks that report miles are not the same trucks in the two
   periods (truck IDs are compared, not counts). The totals stay as recorded; the tooltip gives the counts.
4. **Idle trucks.** A truck is hidden only when all of these hold: nothing bought on a card, a miles record of
   exactly 0, no note, no exception, and it is not "Need to check". A truck that bought fuel, drove any miles, has
   no miles record, or needs checking is always listed. "Show idle trucks · N hidden" in the chip row lists them
   again (per session). Search always finds a hidden truck. Totals never depend on the switch.
5. **Wording**, the same on the screen, in the Metric guide and in print: Miles driven, Diesel before discount,
   Total saved, Diesel cost, Diesel price / gal, Saved / gal, Diesel savings %, Billed breakdown. Total billed is kept.
6. **Colors.** Green for savings and a lower price; amber (not red) for a higher price; a higher bill or more miles
   is not colored.
7. **Metric guide.** Rewritten in the order of the screen: Header figures, Details, Coverage and switches, Truck
   table, Condition, Audit findings (all twelve, read from the app's own list), Toolbar. Each table shows a copy
   icon when the mouse is over it (same icon as the work order description); one click copies the table as text
   and as a table, then a green tick shows for a moment. Copy icons are not printed.

## Calculations and storage
| | 1.1.7 | 1.1.8 |
|---|---|---|
| Every header figure, fleet MPG and $/mi, every truck row, 11 weeks of the owner's test files | – | identical, value by value |
| Total billed | diesel + DEF + fees | the same (shown split under the figure) |
| Weekly miles comparison | this week − last week | the same number, plus the amber * when the trucks differ |
| Calls from Fuel to storage and to the host app (kinds and counts in the source) | – | identical |
| Saved user preference | `…, fin` | the same fields |
| Idle switch | – | kept in memory only, nothing saved |
| Database | – | no migration, no new table, column or function |

## Differences from the approved picture
- "Compared to last week" shows the change of **Total billed** (what the cards charged); the picture used the
  diesel-cost change.
- In Compare mode the percentage chips of the three figures that moved into Details are no longer in the header.
- Narrow window: the header takes two rows of three with a smaller type; the list keeps the height it had in 1.1.7
  within 3 px (Details closed) and is taller than in 1.1.7 with Details open.
- At about 1000 px wide the line under Total billed is shortened with "…"; the full split is in the tooltip and
  in Details.

## Tests
See `evidence/t118_1108.json` (check names and pass/fail only; the figures stay private).
| Suite | 1.1.7 | 1.1.8 |
|---|---|---|
| Fuel 1.1.8 suite (figures of 11 weeks against 1.1.7, header, amber *, Details, idle rule on 4 weeks, wording on screen and in print, Metric guide and copy, 6 window sizes, 4 looks, other tabs, backend writes) | – | 57 of 57 |
| Two computers (tmulti) | 33 / 33 | 33 / 33 |
| Saving (tsave2) | 13 / 13 | 13 / 13 |
| Sync audit | 15 pass | 15 pass |
| Sync audit 2 | 1 pass, 1 known item | the same |
| Same-computer tabs (trepro2) | 3 pass | 3 pass |
| Data safety (tsafety) | 16 pass, 1 known item (G3f) | the same |
| Pop-up layers, pickers, notes, read-only, inspection documents; classic light and compact dark | 25, 10, 22, 5, 15 each | the same |
| Older Fuel suites (t997, t998, t999) | – | same output; only the new chip and the new words differ |
| Sign-in smoke of the built file | clean | clean |

Render time of the Report (median of 12 redraws, same data): 42–77 ms on 1.1.7 and 42–84 ms on 1.1.8 across
runs on a shared test machine; no difference outside that noise.

Backend writes: four clicks on the idle switch send nothing; opening and closing Details writes no fuel record.

Found and fixed during testing: the first build hid trucks with 0 miles that 1.1.7 marks "Need to check"
(miles recorded on only some days). Such trucks are now always listed.

## Not covered
- Run against the stand-in backend with the owner's private test files; not run against the real test database
  (the change touches no saved record).
- The Samsara stand-in suites cannot run (stand-in missing), as in 1.1.6 and 1.1.7.
- The old mileage suite is tied to an older build and does not test this build.
- The regression suites ran on the build before the last release-note wording change; the two builds differ in
  that one line. The Fuel suite and the smoke ran on the final file.

## Published
Dec 15: published to live `main` as commit f0ddc1e. `live/version.json` = build 1.1.8, sha256 3020a708…a4d85a.
The live file is the tested build with the 42 production lines restored from the previous live file (43 lines differ
from the tested file, each identical to a line of the previous live file). Sign-in smoke clean, no test settings in
the file, release notes 499 → 500. The file served from `main` was downloaded and is byte-identical.
No database change. Rollback: restore `live/` from commit 827bcb9 (1.1.7).
