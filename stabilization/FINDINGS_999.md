# 1.0.999 — Fuel: text in the Fuel window can no longer be highlighted (published)

## What changed
| | Before (1.0.998) | Now (1.0.999) |
|---|---|---|
| Drag the mouse across the Fuel window | text gets highlighted | nothing is highlighted |
| Drag / Ctrl+A inside the truck pop-up | text gets highlighted | nothing is highlighted |
| Fields you type in (search box, note box) | text can be selected | text can be selected (unchanged) |
| Other windows of the app | — | unchanged |
| Data, totals, sync | — | unchanged (style-only change, Fuel window and its pop-ups) |

## Real test (private copy, same data and same mouse movements on both builds)
| Check | 1.0.998 | 1.0.999 |
|---|---|---|
| Characters highlighted after dragging across the Report | 934 | 0 |
| Characters highlighted after dragging inside the truck pop-up | 119 | 0 |
| Characters highlighted after Ctrl+A inside the truck pop-up | 5,536 | 0 |
| Search box: select typed text | works | works |
| Note box in the truck pop-up: select typed text | works | works |
| Page errors | none | none |

Start-up smoke test: no errors. No older regression suites were run.

## Published
Live on main as 1.0.999 (commit e943be4). Live file checked byte for byte against the built file; 42 of 42 protected lines restored; release notes 490 → 491.
