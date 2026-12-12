# 1.0.993 (published)

## What changed (Fuel: Condition)
The owner's decision: the Condition changes only when a person changes it, it starts as what each truck shows now,
and a value set by hand stays until it is changed again.

1. **The Condition is a saved value of the truck**, the same in every week and month. Importing files or miles, a new
   audit finding, or a truck going quiet no longer changes it.
2. **First value.** A truck without a saved Condition shows what the earlier rule gave and gets exactly that saved once
   (one history entry). This happens only when the computer is connected and has nothing waiting to upload, so it
   never writes over a value set on another computer. A Condition set by hand for the shown period under the old
   rule is taken over.
3. **By hand.** Choosing a Condition saves it with who and when. "Reset to automatic" is removed from the list.
   With several rows selected the choice still applies to all of them, with Undo.
4. Audit Finding, miles, MPG and totals are calculated exactly as before.

| | 1.0.992 | 1.0.993 |
|---|---|---|
| Miles or fuel imported for a truck | Condition could flip (Inactive -> Normal / Need to check) | Condition stays |
| Condition set by hand | that week or month only | every period, until changed |
| Condition list | Normal, Need to check, Inactive, Reset to automatic | Normal, Need to check, Inactive |

## Checks (real runs, fixture data)
- New Condition suite: 11 pass, 0 fail. On 1.0.992 the same miles import flips 3 inactive trucks to "Need to check" (reproduced).
- Import suite 18/0, window/hover suite 11/0, 1.0.989 suite 39/0, 1.0.988 suite 23/0, Samsara re-read 7/0.
- 1.0.990 multi-select suite 21/0 after its "Reset to automatic" steps were changed (removed by design).
- Start-up smoke: no script errors.
- Not run: full regression gate, Supabase test branch.

## Published
Live on main as 1.0.993 (commit d5ba881). Served file compared byte for byte with the prepared file: same.
