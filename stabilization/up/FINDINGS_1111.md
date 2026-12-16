# 1.1.11 (test build) - Work Order: Truck <-> Trailer switch, Complete and unsaved changes

Reported: on a saved work order a service was added, Save was not available, Complete was pressed and the work
order was completed without the service.

## Cause (reproduced on 1.1.10 with test data)
| Step | 1.1.10 |
|---|---|
| Unit No holds a number that is not in the list for the Unit Type (a trailer number on a Truck work order) | Save is switched off; the reason is only a tooltip on the Save button |
| Unit Type on a saved work order | locked, so the mismatch cannot be fixed by changing the type |
| Complete pressed | only checked whether the Save button was lit; with Save off it completed the last saved copy and the unsaved service was dropped |

## Change (`p47_wotype1111.py`, `v1111_wotype.js`)
| | 1.1.10 | 1.1.11 |
|---|---|---|
| Complete with unsaved changes in the window | completes the saved copy | refuses, says nothing was completed |
| Unit Type on a saved, open work order | locked | can be changed; PCS asks first, then empties Unit No; the list shows only units of the new type |
| Save off because of Unit No | tooltip only | a "Not saved yet" line in the window with the reason |
| Completed work orders | read-only | unchanged |
| New work order with no unit yet | type switches freely | unchanged (no question, nothing to clear) |

No storage or database change: the work order keeps its existing `unitType` and `unit` fields, written by Save.

## Tests
Stand-in server, test data only. `evidence/t1111_1111.json` lists the 36 checks that passed (0 failed): the reported
case, Truck -> Trailer, Trailer -> Truck, answering No, closing without saving, completed work order, the normal
save-then-complete flow, new work orders, no script errors. Smoke load of the build: no errors.

Not run: the full regression gate (owner's instruction). Not published.

## Published
1.1.11 published to live (main 325cc35); served file checksum equals `live/version.json`. Rollback: restore `live/` from de248e5 (1.1.10).
