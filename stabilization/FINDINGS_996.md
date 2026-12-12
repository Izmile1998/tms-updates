# 1.0.996 (published)

## What changed (Fuel: miles import message, several files at once)
1. Truck count = different trucks across all files dropped together.
2. Total miles = each truck and day counted once, even when two files contain the same day.
3. With more than one file the summary starts with the number of files.
4. Each warning names its file: "<file>: total is X mi higher than its rows. A truck may be missing.", amber, with a warning icon. The warning lines were grey before; they are amber now.
5. What is stored did not change.

| | 1.0.995 | 1.0.996 |
|---|---|---|
| Truck count for several files | counts of the files added together | different trucks, once each |
| Total miles for several files | totals of the files added together | each truck-day once |
| Warning | "file total is X higher than its rows", no file name | names the file, new wording, icon |

## Checks (real runs, fixture files)
- Message suite: 7 pass, 0 fail (two overlapping files, dropped twice, then one file alone; stored records and batches unchanged).
- Start-up smoke: no script errors.
- Not run, by the owner's decision: regression suites.

## Published
Live on `main` (commit 3384451). Live file check: 42 of 42 production lines restored, notes 487 -> 488, start-up smoke clean, served file identical to the built file.
