# 1.0.979 – Fuel toolbar and printing, Maintenance Reports icon size (test build)

| # | Report | Cause | Change |
|---|--------|-------|--------|
| 1 | "Financial Details" text can be selected | The Fuel window allows text selection everywhere so figures can be copied; buttons were not excluded. | Buttons and the tab row cannot be selected. Figures in the report still can. |
| 2 | "?" much smaller than the other icons | It was a letter in a 20 px circle next to 24 px pictures. | A drawn icon, same 36×32 button and 24 px picture as the others. |
| 3 | Remove the words Add and Import | – | Icons only; the names are the hover text. |
| 4 | Tabs should look like Maintenance Reports | Fuel used filled "pill" tabs. | Plain text, thin dividers, blue line under the open tab, same lettering. |
| 5 | Maintenance Reports icons smaller than Fuel's | 28×28 buttons with 20 px pictures. | 36×32 buttons with 24 px pictures on all three tabs. |
| 6 | Ask AI button and Period-and-filters button in Fuel | – | Clock button hides/shows the period row (remembered per user; a label shows the period, filter and search in use while hidden). Ask AI opens the shared AI panel with two read-only data sets: the report on screen and the saved purchases. |
| 7 | Printing the weekly sheet took four clicks and the preview was empty | The print style sheet hides everything in the page except the sheet's own frame – and the printed copy was built without that frame, so the whole page was hidden. The menu choice also opened an in-between window first. | The printed copy has the frame, and the menu choice goes straight to the print preview. |
| 8 | Print menu ugly, not under the button, choices swap places | An older app-wide rule moves any button with "Print" in its name to the far right of its row. It treated "Print this view" inside the menu as such a button and moved it below the other choice, right-aligned. The menu also had a fixed position. | The menu is laid out so that rule does not apply, opens under the Print button, and its choices are full-width and fixed. Same positioning for Choose columns. |

| 9 | A printed Fuel page came out empty on 1.0.978 (PDF sent by the owner) | Same cause as 7: it is the spreadsheet layout. Reproduced: 1.0.978 hands the printer one empty landscape page. | Fixed by 7. The test now makes real PDFs from the Print… button and reads them. |

## Tests (stand-in cloud only)

| Suite | Result |
|---|---|
| New 979 suite, Classic light and Modern Compact dark | 21 of 21 in both |
| Real PDFs from Print… (new) | 1.0.978: spreadsheet layout = 1 empty page (the reported fault), This view = 3 pages, all 82 trucks. 1.0.979: both = 3 pages, all 82 trucks, landscape; nothing of the print copy left in the app |
| 978 suite, Fuel + Samsara, Samsara mileage, Relay, Fuel 976, Fuel windows | 20, 13, 24, 44, 38, 12 pass – 0 fail (one step of the Fuel 976 suite was changed: it no longer presses the removed in-between "Print this sheet" button) |
| Sync audit, saves, multi-user | 15, 13, 3, 33 pass – 0 fail |
| Notes / pickers / layers / read-only / inspection documents, both looks | all pass |
| Mileage suite | 54 pass, 4 fail (M01, M08, M27g, M32 – hard-wired to Dec 10, as before) |
| Lock checks on the stand-in | S16 and G3f fail – the stand-in has no lock functions, as before |

Not changed: fuel records, mileage history, sync, database. No server or database change.

Limits: Ask AI's answers cannot be tested from the build environment (the AI service is not reachable there); the
button, the panel and the data handed to it are tested. The system print dialog itself (after "Print…") is the
computer's own and is not part of the test.

## Published

Published as 1.0.979 on the owner's instruction. The served file equals the tested file (fingerprint in `live/version.json`).
