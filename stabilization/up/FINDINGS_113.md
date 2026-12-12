# 1.1.3 – Stage D: calculation and audit (test build, not published)

No purchase, mile record, note or saved decision is changed by this build. The eight reference totals and the
per-truck allocation of October and November are identical to 1.1.2 (compared record by record on the test database).

| # | Point | Before (1.1.2) | Now (1.1.3) |
|---|-------|----------------|-------------|
| 1 | Truck vs fleet mileage coverage | "Miles through <day>" was true as soon as any truck had a record that day | Each truck is counted on its own: the chip shows "N of M trucks"; a truck with miles on only some uploaded days gets "Miles recorded on x of y uploaded days" and no MPG / $ per mile finding |
| 2 | Fuel coverage | newest purchase date | date range of every imported card file, per provider; a hole of more than two days between files is "not imported". Hand-typed lines without a file range count by their own dates |
| 3 | Missing vs zero | both shown as a dash | no record = dash (with a tip); covered by the files and nothing there = 0 / $0.00 |
| 4 | Trucks without data | "Normal" | "No data" |
| 5, 9 | v993freeze | wrote a condition for every truck to the shared data 4 s after a report was opened | switched off: opening a report writes nothing |
| 6 | Three separate things | one saved value per truck | activity (truck list / "Inactive" set by a person), calculated condition of the period (never saved), a person's decision (saved for the period, with the findings it covered) |
| 7 | Saved "Normal" hiding later findings | the saved value applied to every period | a decision applies to its period. A truck-wide "Normal" saved by 1.0.993–1.1.2 covers the periods that had started when it was saved; later periods are calculated again. A new finding in the same period shows again |
| 8 | Notes and decisions | – | nothing is rewritten or removed when reading. Conditions the app saved by itself (no name) are simply not used; they stay in the data |
| 10 | MPG wording | "Low MPG … (normal is …)", "What's wrong", "… of fuel may be wrong" | "purchase MPG … gallons bought ÷ miles of the same days, not measured consumption", "To check", "… billed on these trucks" |
| 11 | Provider coverage | not shown | red chip per provider with the days no file covers |
| 12–15 | Labels | Retail price, Discount, Discounted price, Price / gal, Gallons, Fuel cost | Diesel retail, Diesel discount, Net diesel cost, Net $ / gal, Diesel gallons, Total billed (diesel + DEF + other). $/mi in the table = total billed ÷ miles; diesel-only $/mi is in the truck window |
| 13 | Flagged purchases | stay in every total | unchanged (verified) |
| 16 | Truck identity | see below | see below |
| 17 | Weekly-report import | selectable | switched off (WEEKLY_ON = false) |

## D16 – truck identity (review)
* A Fuel record belongs to the truck NUMBER printed on the statement or miles file. It never follows the current name
  of a truck record: renumbering a truck in PCS leaves its earlier purchases under the old number (shown as "not in
  the truck list", visible, totals unchanged).
* A person can link a statement number to a truck ("alias"); that is a recorded decision and applies to all dates.
* The one silent case: a number that is given to a different physical truck. PCS trucks have no permanent id, so the
  module now notes, with each import, the last 8 characters of the VIN the number had (only if a VIN is entered).
  If the VIN in the truck list later differs, a red chip "Truck number reused" appears. Not retroactive: it starts
  with the first import made by this build.

## D17 – summaryPlan() (review; the feature stays off)
1. `rem = max(0, summary − itemised)`: when the itemised purchases of a week exceed the weekly report, the excess is
   silently ignored; the difference is only visible in the "dates look wrong" check.
2. Overlap: two summaries with the same dates → the newest wins; summaries whose dates overlap differently → the later
   one is dropped completely (`clash`), without a message. A summary that only partly overlaps the selected period is
   left out of the totals.
3. Fees: for the not-itemised remainder retail, discount and fees are unknown (null). The remainder is added to the
   card total, so "diesel + DEF + fees = total" cannot be reconciled for such a period.
4. Summary miles are no longer used since 1.0.994 (miles come only from the daily files).
The production data holds no weekly summaries. Before switching it on again: rules for 1–3 have to be decided.

## Tests (real isolated database, owner's dataset; trucks placed in the page's memory only)
* tD: 32 of 32 pass on 1.1.3 (on 1.1.2 the same steps show every truck "Normal").
* Reference totals: 2,456 / 268,221.164 gal / $1,633,799.28 / $204,137.03 / $1,429,662.25 / $1,488,539.14 / 4,698 / 2,124,425.2 – equal.
* Earlier suites (t997, t998, t999): same output as 1.1.2 except the new labels, chips and the removed import option.

## Known limits
* A PC still on 1.1.2 or older keeps showing its truck-wide saved value and still saves one per truck; 1.1.3 ignores those.
* Fuel coverage is as good as the file ranges: a file's range is its first and last purchase date.
* Rollback: publish the previous build. Decisions made in 1.1.3 are stored under per-period keys that older builds read only when no truck-wide value exists.
