# 1.0.971 — readability fixes and windows that open fresh

Test copy only. Nothing is live until "publish". No on-screen text or screenshots in this file (they may show sample names); those were sent privately.

## 1. Contrast and readability (all four looks)

Scanned every window, pop-up and editor in Classic and Modern Compact, light and dark, with the 1.0.969 build as "before".
- Items found on 1.0.969: **489** (window × element × kind); fixed item×look combinations: **931**.
- Left: **236** item×look, all in **Dashboard Simulator** (unlit dashboard lamps drawn dim on purpose — they look off because they are off). No new problems after the change.
- Rules: text ≥ 4.5:1 (large text ≥ 3:1), icons, buttons and close buttons ≥ 3:1; buttons that look disabled but work (and the reverse); "(s)" plurals; storage in MB/GB; thousands separators.
- Sync details: one background, readable in dark, visible ✕, "Copy diagnostics" looks like a button, "Last background check" fixed, storage in MB/GB, no "(s)".

## 2. Closed windows open fresh

On close (✕, Esc or any other close, sign-out included) the window forgets its search text, selected row, filter dropdowns and scroll position. Kept: column widths and order, sort, window size and position (per user, kept inside the screen, not saved while maximized), look and theme. Minimize keeps everything. Edit windows opened from a list are not changed.

| Window | Reset on close | 1.0.969 leftover | 1.0.971 |
|---|---|---|---|
| Vendors (`vendorslist`) | selection | — | fresh ✔ |
| Locations (`locationslist`) | selection | selection kept (targeted test) | fresh ✔ |
| Trucks (`listtrucks`) | search, filters, selection | search, filters kept | fresh ✔ |
| Trailers (`listtrailers`) | search, filters | search, filters kept | fresh ✔ |
| WorkOrders (`workorders`) | Truck/Trailer and Open/Completed filters | filters kept (targeted test) | fresh ✔ |
| TruckServices (`trucks`) | search, filters, selection | search, filters kept | fresh ✔ |
| TrailerServices (`trailers`) | search, filters | search, filters kept | fresh ✔ |
| MaintenanceReports (`maintreports`) | search | search, filters kept | fresh ✔ |
| TruckDatabase (`fleetdb`) | search, status, selection | selection, search kept | fresh ✔ |
| PTI (`pti`) | search, filters | search, filters kept | fresh ✔ |
| Chains (`chains`) | search, filters, selection | selection, search, filters kept | fresh ✔ |
| ReadyUnits (`readyunits`) | search | search kept | fresh ✔ |
| Invoices (`leaseinv`) | search, filters, selection | selection, search, filters kept | fresh ✔ |
| InvoiceReports (`invreports`) | search, filters, selection | search, filters kept | fresh ✔ |
| Disputes (`leasedisp`) | search, filters, selection | selection, search, filters kept | fresh ✔ |
| Tolls (`tolls`) | search, selection | search kept | fresh ✔ |
| TollReports (`tollreports`) | search, selection | search kept | fresh ✔ |
| FuelReports (`fuelreports`) | period and dates | period kept (targeted test) | fresh ✔ |
| Citations (`citations`) | search, filter, selection, scroll | selection, search, filters, scroll kept | fresh ✔ |
| Inspections (`inspections`) | search, filter, selection, scroll | selection, search, filters, scroll kept | fresh ✔ |
| Claims (`claims`) | selection | selection kept (targeted test) | fresh ✔ |
| SafetyReports (`safetyreports`) | report filters | filters kept | fresh ✔ |
| 👥Drivers (`hr`) | search, filters, type | search, filters kept | fresh ✔ |
| HRReports (`hrreports`) | report filters | filters kept | fresh ✔ |
| Logs (`mgmt_logs`) | Flagged/All, Today/Week/All, device/all-users filters | filters kept (targeted test) | fresh ✔ |

Windows with no search, filter or selectable list (nothing to reset): DataTools, DriverCompliance, ImportMileage, LiveWorld, QuickReference, TeamProgress, Training, ⛽FuelPurchases, ＋AddCompany, ＋NewUser, 🔒LockedWork Orders, 🗄Storage& Backup.

Targeted tests (1.0.969 → 1.0.971):

| Test | 1.0.969 | 1.0.971 |
|---|---|---|
| Locations selection resets on close | FAIL | PASS |
| Claims selection resets on close | FAIL | PASS |
| Logs filters reset on close | FAIL | PASS |
| Logs filters kept on minimize | PASS | PASS |
| Fuel Reports period resets on close | FAIL | PASS |
| Work Orders type/status filters reset on close | FAIL | PASS |
| Work Orders filters kept on minimize | PASS | PASS |
| Citations sort order kept after close | PASS | PASS |
| Citations column widths kept after close | PASS | PASS |
| Citations window size kept after close | FAIL | PASS |
| Citations window position kept after close | FAIL | PASS |
| Maximized window is not stored as its size | FAIL | PASS |
| Remembered size fits a smaller browser window | PASS | PASS |
| Sign out and in: Citations opens fresh | FAIL | PASS |

Full sweep: 51 ribbon windows, 35 with search/filter/list tested (select + scroll, search + filters, minimize): no leftovers, minimize keeps state everywhere, column widths kept.

## 3. Classic pixel comparison (1.0.969 → 1.0.971)

- classic-light: 115 windows, 52 identical; the rest differ only on the fixed spots (title-bar buttons, faint captions, chips, icons, Companies inactive card, Add-user header, Sync details). 5 pop-ups were captured at a different size in the two runs (not compared).
- classic-dark: 115 windows, 58 identical; the rest differ only on the fixed spots (title-bar buttons, faint captions, chips, icons, Companies inactive card, Add-user header, Sync details). 5 pop-ups were captured at a different size in the two runs (not compared).

## 4. Regression gate

| Suite | 1.0.969 | 1.0.971 |
|---|---|---|
| tsafety | 16 pass, FAIL: G3f | 16 pass, FAIL: G3f |
| tsyncaudit | 15 pass | 15 pass |
| tsyncaudit2 | 1 pass, FAIL: S16 | 1 pass, FAIL: S16 |
| tinv | 0 pass | 0 pass |
| trepro2 | 3 pass | 3 pass |
| tsave2 | 13 pass | 13 pass |
| tmulti_estimates | 33 pass | 33 pass |
| t963 | 15 pass, FAIL: R2 | 16 pass |
| t964 | 15 pass | 14 pass, FAIL: M13 |

G3f and S16 are the old local-lock checks (replaced by server locks in 1.0.968, expected). t963 R2 passes on 1.0.971. t964 M13 failed once while the readability scan was running in parallel; re-run alone 3 times: PASS, PASS, PASS (that test always loads the fixed 1.0.964 copy, so the 1.0.971 changes are not involved).

## 5. Every item, by window

### AAA Lease Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `i` | C·L,MC·L | 4.06 | fixed |
| text | `span.aaa-z` | C·L,C·D,MC·L,MC·D | 2.18–2.91 | fixed |
| text | `a.aaa-rv` | C·D,MC·D | 3.24 | fixed |

### Accounting

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `td.dept-empty` | C·L,MC·L | 3.54 | fixed |
| text | `div.dept-empty` | C·L,MC·L | 3.54 | fixed |
| text | `div.dept-empty` | C·L,MC·L | 3.54 | fixed |
| text | `div.dept-empty` | C·L,MC·L | 3.54 | fixed |

### Accounting Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Add Company Profile

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `button` | C·L,C·D,MC·L,MC·D | 2.64 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |

### Add User Account

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| icon | `div#v91Av.v91-av` | C·L,C·D,MC·L,MC·D | 2.20 | fixed |
| text | `b#v91Nm` | C·L,C·D,MC·L,MC·D | 2.79 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 2.42 | fixed |
| text | `label.v91d` | C·L,C·D,MC·L,MC·D | 2.29 | fixed |
| text | `em` | C·L,MC·L | 2.88 | fixed |
| text | `small` | C·L,MC·L | 4.37 | fixed |
| text | `small` | C·L,MC·L | 4.37 | fixed |
| text | `small` | C·L,MC·L | 3.83 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 3.37–4.24 | fixed |
| text | `button.v91-s` | C·L,C·D,MC·L,MC·D | 3.12–3.68 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 3.37–4.24 | fixed |

### Add to Ready Units

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Chains

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v92-cnt` | C·L,MC·L | 3.85 | fixed |
| wording | `span.v92-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `b` | C·L,MC·L | 2.99 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 2.47–4.20 | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 2.15–2.47 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `span.v92-mu` | C·L,C·D,MC·L,MC·D | 3.83–4.44 | fixed |

### Citation Glossary

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 4.22 | fixed |
| text | `span` | C·L,C·D,MC·L,MC·D | 3.52 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 2.93 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.00 | fixed |

### Citations

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span#v80Count.v80-count` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| looks-disabled | `button.v5-ctrl.v82-q` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `div.v80-out.v80-o-pending` | C·L,MC·L | 3.66 | fixed |
| text | `td.v80-c.v80-cd` | C·L,MC·L | 4.03 | fixed |

### Citations › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `label.cr-x` | C·D,MC·D | 2.67 | fixed |

### Citations › Glossary — citations, court results, points and CD (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 4.22 | fixed |
| text | `span` | C·L,C·D,MC·L,MC·D | 3.52 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 2.93 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.00 | fixed |

### Claims

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Claims › New Claim (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Companies

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,C·D,MC·L,MC·D | 2.28–4.05 | fixed |
| text | `p` | C·L,C·D,MC·L,MC·D | 2.72–4.38 | fixed |
| text | `span.v89-cnt` | C·L,C·D,MC·L,MC·D | 2.72–4.38 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 1.83–2.17 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 1.83–2.17 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 1.83–2.17 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 1.83–2.17 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 1.83–2.17 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.10–4.42 | fixed |
| text | `i.v89-role.r-Off` | C·L,C·D,MC·L,MC·D | 2.33 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.45–4.26 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.45–4.26 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.45–4.26 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.45–4.26 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 1.83–2.17 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.45–4.26 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 3.45–4.26 | fixed |
| text | `button.v89-ed` | C·L,C·D,MC·L,MC·D | 2.47–3.81 | fixed |
| looks-disabled | `button.v89-ed` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `b` | C·D,MC·D | 2.17 | fixed |
| text | `b` | C·D,MC·D | 2.23 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |

### Companies › ＋ Add company (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `button` | C·L,MC·L,MC·D | 2.64 | fixed |
| looks-disabled | `button` | C·L,MC·L,MC·D |  | fixed |

### Confirm dialog

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `button#v11ConfirmYes` | C·L,C·D,MC·L,MC·D | 4.12 | fixed |

### Dashboard Simulator — Cascadia

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.15 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.35 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.31 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.31 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.49 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.49 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.31 | left by design (unlit simulator lamp) |
| text | `text` | C·L,C·D,MC·L,MC·D | 1.31 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.31 | left by design (unlit simulator lamp) |
| looks-disabled | `button.ftt` | C·L,C·D,MC·L,MC·D |  | left by design (unlit simulator lamp) |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 1.26 | left by design (unlit simulator lamp) |
| text | `button.on` | C·L,C·D,MC·L,MC·D | 4.14 | left by design (unlit simulator lamp) |
| text | `button.on` | C·L,C·D,MC·L,MC·D | 4.14 | left by design (unlit simulator lamp) |
| text | `button.on` | C·L,C·D,MC·L,MC·D | 4.14 | left by design (unlit simulator lamp) |
| text | `button.tg.on` | C·L,C·D,MC·L,MC·D | 4.14 | left by design (unlit simulator lamp) |

### Data Tools

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `button.v47-danger` | C·L,MC·L | 4.38 | fixed |

### Data Tools › Recover from this computer (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `button#v13NoticeOk` | C·L,C·D,MC·L,MC·D | 4.12 | fixed |

### Disputes

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v92-cnt` | C·L,MC·L | 4.02 | fixed |
| wording | `span.v92-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Disputes › New dispute (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label.wd` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |

### Driver Compliance

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span` | C·L,MC·L | 3.85 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 2.46–2.94 | fixed |
| icon | `b` | C·D,MC·D | 2.34 | fixed |

### Drivers

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span#v87Count.v80-count` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Drivers › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | MC·L | 4.05 | fixed |

### Estimates

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span` | C·L,MC·L | 4.25 | fixed |

### Fault Code Lookup (SPN / FMI)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `summary` | C·L,C·D,MC·L,MC·D | 3.90–4.14 | fixed |

### Fleet Map

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `button#fmLive.fm-live.on` | C·L,MC·L | 3.84 | fixed |
| text | `div.fm-empty` | C·L,C·D,MC·L,MC·D | 2.44–2.87 | fixed |
| text | `div.fm-err` | C·D,MC·D | 2.44 | fixed |

### Fuel Purchases / State Mileage

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Fuel Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span` | C·L,MC·L | 3.75 | fixed |
| text | `div.v33-empty` | C·L,MC·L | 2.84 | fixed |
| text | `b` | C·L,MC·L | 2.84 | fixed |
| icon | `svg` | C·D,MC·D | 1.33 | fixed |

### Google Sheet sync

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `div.s3` | C·L,C·D,MC·L,MC·D | 3.48–4.32 | fixed |
| text | `div.s3` | C·D,MC·D | 2.35 | fixed |

### HR Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span` | C·L,MC·L | 3.75 | fixed |
| text | `div.v33-empty` | C·L,MC·L | 2.84 | fixed |
| text | `b` | C·L,MC·L | 2.84 | fixed |
| icon | `svg` | C·D,MC·D | 1.33 | fixed |

### Import Mileage

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.hint` | C·L,MC·L | 3.75 | fixed |
| text | `b` | C·L,MC·L | 3.75 | fixed |
| text | `b` | C·L,MC·L | 3.75 | fixed |
| text | `div.v65-empty` | C·L,MC·L | 2.87 | fixed |

### Inspection Glossary

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 4.22 | fixed |
| text | `span` | C·L,C·D,MC·L,MC·D | 3.52 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 2.93 | fixed |
| text | `span` | C·L,MC·L | 2.93 | fixed |
| text | `span` | C·L,MC·L | 3.00 | fixed |
| text | `span` | C·D,MC·D | 2.81 | fixed |
| text | `span` | C·D,MC·D | 3.03 | fixed |

### Inspections

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span#v82Count.v80-count` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| looks-disabled | `button.v5-ctrl.v82-q` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `b` | C·L,MC·L | 4.45 | fixed |
| text | `span.v82-pt` | C·L,MC·L | 4.45 | fixed |

### Inspections › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `small` | C·L,MC·L | 3.59 | fixed |
| text | `span.v91-hint` | C·L,C·D,MC·L | 3.52–4.44 | fixed |
| text | `small.v82-hint` | C·D | 3.42 | fixed |

### Inspections › Glossary — quick guide to the codes and CSA points (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 4.22 | fixed |
| text | `span` | C·L,C·D,MC·L,MC·D | 3.52 | fixed |
| text | `b` | C·L,C·D,MC·L,MC·D | 2.93 | fixed |
| text | `span` | C·L,MC·L | 2.93 | fixed |
| text | `span` | C·L,MC·L | 3.00 | fixed |
| text | `span` | C·D,MC·D | 2.81 | fixed |
| text | `span` | C·D,MC·D | 3.03 | fixed |

### Invoice Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Invoices

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v92-cnt` | C·L,MC·L | 4.02 | fixed |
| wording | `span.v92-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| icon | `i` | C·D,MC·D | 2.91 | fixed |

### Invoices › Add invoice (PDF) (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| icon | `svg` | C·D,MC·D | 2.74 | fixed |

### Live World

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Locations

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Locations › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Locked Work Orders

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Logs

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v59-sub` | C·L,C·D,MC·L,MC·D | 3.11–3.82 | fixed |
| text | `span.v59-sub` | C·L,C·D,MC·L,MC·D | 3.11–3.82 | fixed |
| text | `b.v59-t` | C·D,MC·D | 1.55 | fixed |
| text | `b.v59-t` | C·D,MC·D | 1.55 | fixed |

### MVR / Violations

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `td.v98-em` | C·L,C·D,MC·L,MC·D | 3.65–4.22 | fixed |

### MVR / Violations › Add the inspection violations of each driver to th (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `button#v13NoticeOk` | C·L,C·D,MC·L,MC·D | 4.12 | fixed |

### Main window (ribbon, title bar, status bar)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span#appCompanyTitle` | C·L,MC·L | 4.05 | fixed |
| text | `span#appVer` | C·L,MC·L | 3.69 | fixed |
| text | `div.v5-hero-note` | C·L,MC·L | 4.29 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.n` | C·L,MC·L | 4.44 | fixed |
| text | `span.v46-chip.n` | C·L,C·D,MC·L,MC·D | 2.98 | fixed |
| text | `td.v46-st.n` | C·L,MC·L | 3.62 | fixed |
| text | `span.v46-none` | C·L,MC·L | 3.62 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| looks-disabled | `button.v85-cal.v85-prd` | C·D,MC·D |  | fixed |
| icon | `svg` | C·D,MC·D | 2.49 | fixed |
| looks-disabled | `button.v85-cal` | C·D,MC·D |  | fixed |
| looks-disabled | `button.v85-cal.v91-eyeb` | C·D,MC·D |  | fixed |
| icon | `svg` | C·D,MC·D | 2.56 | fixed |
| looks-disabled | `button.v46-add` | C·D,MC·D |  | fixed |
| icon | `svg` | C·D,MC·D | 1.73 | fixed |
| looks-disabled | `button.v46-add` | C·D,MC·D |  | fixed |
| icon | `svg` | C·D,MC·D | 1.73 | fixed |

### Maintenance Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `td.v33m-no` | C·L,MC·L | 2.97 | fixed |

### New Citation

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `label.cr-x` | C·D,MC·D | 2.67 | fixed |

### New Dispute

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label.wd` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |
| text | `label` | C·L,MC·L | 4.49 | fixed |

### New Driver

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### New Inspection

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `small` | C·L,MC·L | 3.59 | fixed |
| text | `span.v91-hint` | C·L,C·D,MC·L,MC·D | 3.52–4.44 | fixed |
| text | `small.v82-hint` | C·D,MC·D | 3.42 | fixed |

### New Locations

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### New Safety Record

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### New Trailer

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### New Truck

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### New Vendors

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### New Work Order # 403

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `div.v30-empty` | C·L,MC·L | 3.54 | fixed |
| text | `td.dept-empty` | C·L,MC·L | 3.54 | fixed |

### Notice

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `button#v13NoticeOk` | C·L,C·D,MC·L,MC·D | 4.12 | fixed |

### PTI

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v92-cnt` | C·L,MC·L | 3.85 | fixed |
| wording | `span.v92-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `b` | C·L,MC·L | 2.99 | fixed |

### PTI › Add truck to this week (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `button.v92-pa` | C·D,MC·D | 4.47 | fixed |

### Quick Reference

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| icon | `svg` | C·L,MC·L | 2.52 | fixed |
| icon | `svg` | C·L,MC·L | 2.52 | fixed |
| text | `button.on` | C·L,C·D,MC·L,MC·D | 3.51–4.14 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 2.36–2.79 | fixed |

### Ready Units

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v92-cnt` | C·L,MC·L | 3.85 | fixed |
| wording | `span.v92-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Ready Units › Add unit (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Ribbon fleet

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| icon | `svg` | C·L,MC·L | 2.73 | fixed |
| icon | `svg` | C·L,MC·L | 2.73 | fixed |
| icon | `svg` | C·D,MC·D | 1.88 | fixed |

### Safety Overview

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `i` | C·L,MC·L | 3.08 | fixed |
| text | `div.v84-fine` | C·L,MC·L | 3.08 | fixed |
| text | `em` | C·L,MC·L | 3.00 | fixed |
| icon | `b` | C·L,MC·L | 2.06 | fixed |
| text | `div.v84-fine` | C·L,MC·L | 3.08 | fixed |
| text | `span` | C·D,MC·D | 3.22 | fixed |
| text | `span` | C·D,MC·D | 3.22 | fixed |
| text | `span` | C·D,MC·D | 3.22 | fixed |
| text | `span` | C·D,MC·D | 3.22 | fixed |
| text | `span` | C·D,MC·D | 3.22 | fixed |
| text | `span` | C·D,MC·D | 3.22 | fixed |

### Safety Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span` | C·L,MC·L | 3.75 | fixed |
| text | `div.v33-empty` | C·L,MC·L | 2.84 | fixed |
| text | `b` | C·L,MC·L | 2.84 | fixed |
| icon | `svg` | C·D,MC·D | 1.33 | fixed |

### Storage & Backup

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `div.v55-load` | C·L,MC·L | 4.08 | fixed |

### Sync details

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `em.v963-chip.g` | C·L,C·D,MC·L,MC·D | 4.39 | fixed |
| text | `em.v963-chip.g` | C·L,C·D,MC·L,MC·D | 4.39 | fixed |
| wording | `span.v963-est` | C·L,C·D,MC·L,MC·D | storage not in GB/MB format | fixed |
| text | `em.v963-chip.g` | C·L,C·D,MC·L,MC·D | 4.39 | fixed |
| text | `span` | C·L,C·D,MC·L,MC·D | 3.55 | fixed |
| close | `button.dd-x.v963-x` | C·D,MC·D | 1.12 | fixed |
| looks-disabled | `button.dd-x.v963-x` | C·D,MC·D |  | fixed |
| text | `div.v963-sec` | C·D,MC·D | 1.27 | fixed |
| text | `em` | C·D,MC·D | 1.23 | fixed |
| text | `div.v963-none` | C·D,MC·D | 3.39 | fixed |
| text | `summary` | C·D,MC·D | 1.64 | fixed |
| text | `b` | C·D,MC·D | 1.23 | fixed |
| text | `button.v963-btn` | C·D,MC·D | 1.18 | fixed |
| looks-disabled | `button.v963-btn` | C·D,MC·D |  | fixed |

### Team Training Progress

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Toll Reports

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `button.v33-chip.on` | C·D,MC·D | 4.45 | fixed |

### Tolls

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.tl-cnt` | C·L,C·D,MC·L,MC·D | 3.43–4.32 | fixed |
| wording | `span.tl-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `td.tl-y` | C·L,MC·L | 4.36 | fixed |
| text | `td.tl-y` | C·L,MC·L | 4.36 | fixed |
| wording | `td` | C·L,C·D,MC·L,MC·D | number without thousands separator | fixed |
| wording | `td` | C·L,C·D,MC·L,MC·D | number without thousands separator | fixed |

### Top / status bar › Reminders (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| looks-disabled | `button.v811-px` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `div.v65-grp` | C·L,MC·L | 4.26 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `div.dt` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `div.dt` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `div.dt` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `div.dt` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `div.dt` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |
| text | `div.dt` | C·L,MC·L | 4.28 | fixed |
| text | `span` | C·L,MC·L | 4.28 | fixed |

### Trailer Services

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span.v71-rc` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Trailer Services › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Trailers

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span.v71-rc` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Trailers › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Training Center

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| icon | `svg` | C·L,C·D,MC·L,MC·D | 2.93 | fixed |
| text | `span` | C·L,C·D,MC·L,MC·D | 3.51–4.14 | fixed |
| icon | `svg` | C·L,MC·L | 2.52 | fixed |
| icon | `svg` | C·L,MC·L | 2.70 | fixed |
| icon | `svg` | C·D,MC·D | 2.68 | fixed |
| icon | `svg` | C·D,MC·D | 2.93 | fixed |
| icon | `svg` | C·D,MC·D | 2.82 | fixed |
| icon | `svg` | C·D,MC·D | 2.68 | fixed |
| icon | `svg` | C·D,MC·D | 1.81 | fixed |
| icon | `svg` | C·D,MC·D | 2.99 | fixed |

### Truck 3D — Tractor & 53' Dry Van

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `button.on` | C·L,C·D,MC·L,MC·D | 4.14 | fixed |

### Truck Database

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `span.v92-cnt` | C·L,MC·L | 3.85 | fixed |
| wording | `span.v92-cnt` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `span.v92-mu` | C·L,C·D,MC·L,MC·D | 3.83–4.44 | fixed |

### Truck Database › Google Sheet sync (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `div.s3` | C·L,C·D,MC·L,MC·D | 3.48–4.32 | fixed |
| text | `div.s3` | C·D,MC·D | 2.35 | fixed |

### Truck Services

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span.v71-rc` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Truck Services › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Truck form (Lists › Trucks › Add)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| wording | `span.v71-rc` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Truck form (Lists › Trucks › Add) — editor

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Truck form (Lists › Trucks › Add) — listtrucks

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| wording | `span.v71-rc` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Trucks

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span.v71-rc` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Trucks › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### User Accounts

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `p` | C·L,C·D,MC·L,MC·D | 2.72–4.38 | fixed |
| text | `span.v89-cnt` | C·L,C·D,MC·L,MC·D | 2.72–4.38 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| text | `span` | C·L,MC·L | 4.39 | fixed |
| text | `div.v89-av` | C·L,C·D,MC·L,MC·D | 3.86 | fixed |
| text | `small` | C·L,C·D,MC·L,MC·D | 3.38–3.95 | fixed |
| text | `b` | C·D,MC·D | 2.23 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `b` | C·D,MC·D | 2.81 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `span` | C·D,MC·D | 2.28 | fixed |
| text | `small` | C·D,MC·D | 2.78 | fixed |

### User Accounts › ＋ Add user (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| icon | `div#v91Av.v91-av` | C·L,C·D,MC·L | 2.20 | fixed |
| text | `b#v91Nm` | C·L,C·D,MC·L | 2.79 | fixed |
| text | `small` | C·L,C·D,MC·L | 2.42 | fixed |
| text | `label.v91d` | C·L,C·D,MC·L | 2.29 | fixed |
| text | `em` | C·L,MC·L | 2.88 | fixed |
| text | `small` | C·L,MC·L | 4.37 | fixed |
| text | `small` | C·L,MC·L | 4.37 | fixed |
| text | `small` | C·L,MC·L | 3.83 | fixed |
| text | `small` | C·L,C·D,MC·L | 3.37–4.24 | fixed |
| text | `button.v91-s` | C·L,C·D,MC·L | 3.12–3.68 | fixed |

### Vendors

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Vendors › Add (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |

### Work Orders

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| wording | `span` | C·L,C·D,MC·L,MC·D | "(s)" plural | fixed |

### Work Orders › New Work Order (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L | 4.05 | fixed |
| text | `div.v30-empty` | C·L | 3.54 | fixed |
| text | `td.dept-empty` | C·L | 3.54 | fixed |

### Work order (detail window)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `div.v30-empty` | C·L,MC·L | 3.54 | fixed |
| text | `td.dept-empty` | C·L,MC·L | 3.54 | fixed |

### Work order (detail window) — wo-detail:403

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `span` | C·L,MC·L | 4.05 | fixed |
| text | `div.v30-empty` | C·L,MC·L | 3.54 | fixed |
| text | `td.dept-empty` | C·L,MC·L | 3.54 | fixed |

### Work order (detail window) — workorders

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |
| icon | `button` | C·L,C·D,MC·L,MC·D | 1.54–2.52 | fixed |
| looks-disabled | `button` | C·L,C·D,MC·L,MC·D |  | fixed |

### management › DeleteDocuments (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| looks-enabled | `button.docdel-go` | C·L,C·D,MC·L,MC·D |  | fixed |
| text | `label` | C·D,MC·D | 1.64 | fixed |
| text | `label` | C·D,MC·D | 1.64 | fixed |
| text | `button.dd-cn` | C·D,MC·D | 1.09 | fixed |
| looks-disabled | `button.dd-cn` | C·D,MC·D |  | fixed |

### management › PermitPortals (pop-up)

| Kind | Element | Modes | Before (ratio) | After |
|---|---|---|---|---|
| text | `b` | C·L,MC·L | 4.05 | fixed |
| text | `button.pp-fx` | C·L,C·D,MC·L,MC·D | 3.58–4.23 | fixed |
| text | `div` | C·D,MC·D | 2.07 | fixed |
| text | `button.dd-cn` | C·D,MC·D | 1.00 | fixed |
| looks-disabled | `button.dd-cn` | C·D,MC·D |  | fixed |
