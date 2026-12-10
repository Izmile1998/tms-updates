# 1.0.975: Inspections documents named for you

Built on 1.0.974. Not published. Source: `up/p25_inspdocs975.py`. Build: `h/v975.html`.
Mockup approved by the owner (10 Dec): Citation added to the list, files already uploaded left as they are.

## 1. Inspections › Files & Media: Add Document

| | 1.0.974 | 1.0.975 |
|---|---|---|
| Add button | opens the computer's file picker | opens **Add Document** inside the Files & Media window (the same dialog as HR › Drivers › Files & Media): pick the document, then the file(s) |
| Inspection report | keeps its own name (`scan_20261209_0931.pdf`) | **`Dver# NC6939998-8.pdf`** |
| Citation | keeps its own name | **`Citation# 3331843-7.pdf`** |
| Other documents | keep their own names | **`<document> - Dver# <DVER #>`**, e.g. `DataQs Request - Dver# NC6939998-8.pdf` |
| The list | File Name, Type | **Document**, File Name |

Documents in the list: Inspection Report, Citation, DataQs Request, DataQs Decision, Court Papers, Repair Receipt, Photo, Custom… (a name you type).

Rules:
- The dialog shows the name before you add ("Saved as: …").
- The file's own extension is kept (`.pdf`, `.PDF`, `.jpg` …).
- A name already used on this inspection gets ` (2)`, ` (3)` …; nothing is overwritten. Several files at once each get their own number.
- **Citation #:**
  - one citation in Citations with the same DVER #: its number is filled in;
  - several: the box starts empty and lists them to pick from;
  - none: the box is empty and the number is typed;
  - in each case Add stays off until there is a number, and the number can be changed.
- Characters a file name cannot hold (`\ / : * ? " < > |`) are removed from typed names.
- **No DVER # on the inspection:** the file keeps its own name and the dialog says so.
- The original file name is kept on record with the file (not shown).
- **Files uploaded before 1.0.975 keep their names** (owner's decision); their Document shows "—".
- View, Download (saves under the new name), Rename and Delete work as before.

## 2. Esc with an Add Document dialog open

Before: in HR › Drivers › Files & Media, Esc with the Add Document dialog open closed the **whole Files & Media window**
(checked on 1.0.974). The app-wide Esc did not know about a dialog that sits inside a window.
Now Esc closes only the dialog, in HR and in Inspections; the next Esc closes the window as before.

## 3. Sync and data

| | Before | After |
|---|---|---|
| What is saved for a new file | name, type, size, content | the same, plus `doc` (the document) and `orig` (the name it had) |
| Name of a new file | the computer's file name | the name built from the document and the inspection |
| Files already saved | unchanged | unchanged |
| Database change | none | none |

Older versions (1.0.974 and before) show these files with their new names and ignore the two extra fields.

## 4. Tests

All on the test build `h/v975.html`, with test data only. Looks: Classic and Modern Compact, light and dark.

| Suite | What it checks | Result |
|---|---|---|
| t975docs (new) | D1 button and dialog inside the window, with the list · D2 Esc closes only the dialog · D3 Inspection Report → `Dver# …` (name shown first, original kept on record) · D4 a second one → ` (2)`, own extension kept · D5 Citation # filled in from Citations → `Citation# …` · D6 other types and two photos at once · D7 Custom, characters removed · D8 old file unchanged, Document column · D9 Download uses the new name · D10 no citation: typed, Add off until then · D11 two citations: box empty, both offered · D12 no DVER #: own name kept · D13 the server and a second computer have the same files and names · D14 no page errors · H1 HR: Esc closes only its Add Document dialog | 60 / 60 (15 × 4 looks) |
| HR Esc on 1.0.974 (check of the "before") | Esc with HR's Add Document open | closed the whole Files & Media window (1.0.975: only the dialog) |
| t974notes, t974pick, t974ro, t974layer (1.0.974 suites, again) | note pop-up, Invoice list, view-only windows, pop-ups with their window | 88 / 88, 40 / 40, 20 / 20, 100 / 100 (unchanged) |
| Full gate (`run_gate.py b975`) | sync, saves, estimates, locks, older suites | all pass except G3f and S16, the old local-lock checks replaced by server locks in 1.0.968 (same since 1.0.971, expected) |

## 5. Not done / open
- Citations › Files & Media and other windows with files keep the old upload (not asked).
