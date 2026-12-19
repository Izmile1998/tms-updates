# 1.1.12 (test build) - Penske Special Invoice read short

Reported: a Penske Special Invoice with a total of $47.00 was imported as $12.00.

## Cause
In the "Rental Unit Detail" section only the first charge row of a unit carries the unit number. Further rows of the
same unit start with the date. The reader only accepted rows that start with a unit number, so those rows were skipped.

## Change (`p48_penske1112.py`)
A row that starts with a date and follows a unit row is read as a further charge on the same unit.

| Same file | 1.1.11 | 1.1.12 |
|---|---|---|
| Charge rows read | 1 | 2 |
| Sum of rows | $12.00 | $47.00 |
| Invoice total printed on the file | $47.00 | $47.00 |

## Tests (stand-in server; the owner's file is kept private, not in this repository)
- The file read through the reader and through the real upload window: 1.1.11 gives one row ($12.00), 1.1.12 gives two ($47.00).
- A synthetic toll invoice (unit rows with toll detail rows) gives the identical result on both builds.
- Smoke load of the build: no errors.

Not run: the full regression gate; no other real Penske special invoices were available to compare. Not published.

## Published
1.1.12 published to live (main 577efe0); served file checksum equals `live/version.json`. Rollback: restore `live/` from 325cc35 (1.1.11).
