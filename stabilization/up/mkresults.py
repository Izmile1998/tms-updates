"""Builds deliver/RESULTS.md from the raw test output (both builds)."""
import json, os, re, glob
E = 'C:/Users/USER/Desktop/PCS/up/evidence/'; O = 'C:/Users/USER/Desktop/PCS/up/deliver/RESULTS.md'
J = lambda f: json.load(open(E + f)) if os.path.exists(E + f) else None
L = []
def t(s): L.append(s)
def cell(x): return str(x).replace('|', '\\|').replace('\n', ' ')
t('# Results — 1.0.954 (live) vs 1.0.957 (test candidate)\n')
t('Environment: isolated Linux container, 2 CPU, no GPU, Google Chrome headless (Playwright). The app ran from a local web server; the Supabase table was replaced by a local stand-in (`harness/mocksb.py`) that two separate browser profiles ("computers") share. The live database was never contacted. Screens use a copy of each build with personal data replaced by placeholders and one extra test line (`window.__ev`), which is not in the builds themselves.\n')
t('A "PASS" below means the test ran and the expected outcome was observed. Nothing is reported as fixed without a test that fails on 1.0.954 and passes on 1.0.957, except where marked "code change, not runtime-tested".\n')
# safety suite
a = {r['id']: r for r in J('tsafety_final954.json') or []}; b = {r['id']: r for r in J('tsafety_final957.json') or []}
t('## 1. Data-safety tests (new suite `tsafety.py`, two computers)\n')
t('| ID | Review item | Situation | Expected | 1.0.954 | 1.0.957 |'); t('|---|---|---|---|---|---|')
for k, r in b.items():
    ra = a.get(k, {})
    t(f"| {k} | {r['review_item']} | {cell(r['test'])} | {cell(r['expected'])} | **{ra.get('result','not run')}** | **{r['result']}** |")
t('\nKey observed values (raw JSON in `evidence/tests/tsafety_*.json`):\n')
for k in ['G1', 'G2a', 'G3a', 'G3c', 'G3d', 'G3f', 'G5', 'S09b', 'S10']:
    if k in b: t(f"- **{k}** 1.0.954: `{cell(json.dumps(a.get(k,{}).get('actual'))[:260])}` → 1.0.957: `{cell(json.dumps(b[k]['actual'])[:260])}`")
t('\nNotes: G1 on 1.0.954 lost the competitor record written during the last race (the plain upsert overwrote it). G3d on 1.0.954 shows the most serious problem found in this round: saving an open work-order form put back the old *Serviced by* and *Odometer* that another computer had just changed. S08 did not reproduce a wrong "Synced" on 1.0.954 in this scenario (it stayed on "Loading files…", which was also wrong), so the S-08 change is verified on 1.0.957 only.\n')
# S0-S17
t('## 2. Original audit regression S0–S17\n')
a1 = {r['id']: r for r in (J('sync_S0-S15_final954.json') or []) + (J('sync_S16-S17_final954.json') or [])}
b1 = {r['id']: r for r in (J('sync_S0-S15_final957.json') or []) + (J('sync_S16-S17_final957.json') or [])}
t('| ID | Scenario | 1.0.954 | 1.0.957 |'); t('|---|---|---|---|')
for k, r in b1.items(): t(f"| {k} | {cell(r['scenario'])} | {a1.get(k,{}).get('result','not run')} | {r['result']} |")
t('\nTest changes made in this round (so the suite measures what it says): S7 and S16 hooked a copy of `render`/`v13Notice` on `window` that the app never calls, so they could not count anything — fixed to hook the app\'s own functions. S2 and S3 criteria were revised: an editable form is not repainted over the user\'s typing (1.0.957 shows a notice instead), and a window of a deleted record must close or say it was deleted (1.0.954\'s audit had accepted a silent open window). S14 sets the old shared width field directly and is superseded by P1 below.\n')
# other suites
t('## 3. Earlier suites, run on 1.0.957\n')
for f, name in [('tinv.log', 'Invoices saved on two computers, no invoice disappears (400 ms server, 800 ms live delay)'), ('trepro2.log', 'AAA decisions across tabs / outdated copies / undo'), ('tsave2.log', 'Estimates saving reliability'), ('tmulti_estimates.log', 'Estimates multi-user (locks, offline, conflicts)')]:
    p = E + 'logs_final957/' + f
    if not os.path.exists(p): t(f'- {name}: not run'); continue
    s = open(p).read(); np_ = s.count('PASS'); nf = len(re.findall(r'^FAIL|\bFAIL\b', s, re.M))
    extra = re.findall(r'moments with invoices missing: (\d+)', s)
    t(f"- {name}: {np_} PASS, {nf} FAIL" + (f"; moments with an invoice missing: {extra[0]}" if extra else ''))
t('\nThese suites passed on 1.0.954 when it was released; they were not re-run on 1.0.954 in this round.\n')
# prefs
pa = {r['id']: r for r in J('prefs_base954.json') or []}; pb = {r['id']: r for r in J('prefs_cand957.json') or []}
t('## 4. Window behaviour\n'); t('| ID | Test | 1.0.954 | 1.0.957 | 1.0.957 values |'); t('|---|---|---|---|---|')
for k, r in pb.items(): t(f"| {k} | {cell(r['test'])} | {pa.get(k,{}).get('result','not run')} | {r['result']} | `{cell(json.dumps(r['actual'])[:200])}` |")
ma, mb = J('minsize_base954.json') or {}, J('minsize_cand957.json') or {}
t('\nSmallest size reached by dragging the corner, and controls cut off with no way to scroll to them:\n')
t('| Window | 1.0.954 min | cut off | 1.0.957 min | cut off |'); t('|---|---|---|---|---|')
for k in mb:
    x, y = ma.get(k, {}), mb[k]
    t(f"| {k} | {'x'.join(map(str,x.get('min',[])))} | {x.get('cut_and_not_scrollable','')} {cell(', '.join(x.get('names',[])))} | {'x'.join(map(str,y.get('min',[])))} | {y.get('cut_and_not_scrollable','')} |")
t('\nCorrection to the 1.0.954 audit (BUG-007): its count of "hidden controls" also included controls that can be reached by scrolling inside the window and rows below the fold. Measured precisely, only three windows had controls that could not be reached at all (AAA Lease Reports status link, Invoice Reports Print, User Accounts Edit). Windows whose tool bar used to scroll sideways now open and resize no narrower than the bar.\n')
# chains + errors
ca, cb = J('chains_954.json'), J('chains_957.json')
t('## 5. Chains and JavaScript errors\n')
if ca and cb: t(f"- Chains 1.0.954: `{cell(ca['errors'])}`, rows shown {ca['rows']}. 1.0.957: opened in {cb['open_ms']} ms, rows {cb['rows']}, errors {cb['errors']}, trucks without chain data before/after opening {ca['data']['noChain']}/{cb['after']['noChain']} (nothing written).")
ea, eb = J('js_errors_base954.json'), J('js_errors_cand957.json')
t(f"- Every ribbon module opened once: JavaScript errors 1.0.954 {json.dumps(ea)}; 1.0.957 {json.dumps(eb)}.\n")
# leaks
la, lb = J('leak_30_base954.json') or {}, J('leak_30_cand957.json') or {}
t('## 6. Memory: open and close each window 30 times (forced garbage collection)\n')
t('| Window | 1.0.954 nodes / listeners left per cycle | 1.0.957 nodes / listeners left per cycle | 1.0.957 JS heap before → after |'); t('|---|---|---|---|')
for k, v in lb.items():
    if k.startswith('_'): continue
    u = la.get(k, {})
    t(f"| {k} | {u.get('nodes_per_cycle','?')} / {u.get('listeners_per_cycle','?')} | {v['nodes_per_cycle']} / {v['listeners_per_cycle']} | {v['heap_mb_before']} → {v['heap_mb_after']} MB |")
# perf
pa, pb = J('perf_base954.json') or {}, J('perf_cand957.json') or {}
t('\n## 7. Speed (same machine, same data, same script `aperf.py`)\n')
def med(d, *path):
    for p in path: d = (d or {}).get(p, {})
    return d if not isinstance(d, dict) else d.get('median_ms')
rows = [('Page load (load event)', ('startup', 'load')), ('Sign-in to main screen', ('startup', 'login_click_to_main_screen_painted (local login, no cloud)')), ('Ribbon tab switch, all tabs', ('tab_switch', 'all_tabs'))]
for k in ['workorders', 'leaseinv', 'aaarep', 'estimates', 'maintreports']: rows.append((f'Open {k}', ('module_open_close_5_runs', k, 'open')))
for k in ['invoice_1000_lines']: rows.append(('Open a 1,000-line invoice', ('scaling', k, 'open_invoice')))
t('| Measure (median ms) | 1.0.954 | 1.0.957 |'); t('|---|---|---|')
for name, path in rows: t(f"| {name} | {med(pa,*path)} | {med(pb,*path)} |")
for nm, key in [('Idle CPU, no windows (% of one core)', 'idle_30s_no_windows_open'), ('Drag Invoices window, worst frame (ms)', 'frames_drag_invoices_window_60_steps')]:
    f = 'cpu_busy_pct_of_one_core' if 'idle' in key else 'worst_frame_ms'
    t(f"| {nm} | {(pa.get(key) or {}).get(f)} | {(pb.get(key) or {}).get(f)} |")
t('\nThe table above is one 5-sample run per build; single runs vary by ±10 ms here. Window opening was therefore measured again, 20 samples per window, twice per build, alternating builds:\n')
t('| Window | 1.0.954 median (run 1 / run 2) | 1.0.957 median (run 1 / run 2) | 1.0.954 p95 | 1.0.957 p95 |'); t('|---|---|---|---|---|')
R={(b,r):J(f'open20_{b}_r{r}.json') or {} for b in ('base954','cand957') for r in (1,2)}
for k in ['workorders','estimates','leaseinv','aaarep','drivers']:
    g=lambda b,r,f:(R[(b,r)].get(k) or {}).get(f)
    t(f"| {k} | {g('base954',1,'median_ms')} / {g('base954',2,'median_ms')} | {g('cand957',1,'median_ms')} / {g('cand957',2,'median_ms')} | {g('base954',1,'p95_ms')} / {g('base954',2,'p95_ms')} | {g('cand957',1,'p95_ms')} / {g('cand957',2,'p95_ms')} |")
t('\nResult: no measurable change in opening speed (differences are within run-to-run variation; Work Orders may be ~2 ms slower, Drivers ~3 ms faster). Idle CPU was lower in the one 30-s sample (2.7 % → 1.6 % of one core) — a single sample, not a claimed improvement. These stages were not aimed at speed; large tables (1,000-line invoice ~0.4–0.5 s, 5,000 work orders ~0.6 s) are unchanged — see "Still open".\n')
# visual
vd = J('visual_diff.json') or []
t('## 8. Screens before/after (same data, same size, light and dark)\n')
ch = [v for v in vd if v[2] > 0]
t(f"{len(vd)} screenshots per build ({len(vd)//2} modules × 2 themes). {len(ch)} differ: Chains (now shows its list instead of an empty window), and small font changes on unstyled buttons/fields in {len(ch)-2} screens (≤0.15 % of pixels). Composite images: `evidence/screens/compare/`.\n")
t('## 9. Still open (not done in this round)\n')
for x in ['**S-11 server security** (RLS, grants, live-feed filtering, storage, gateway): needs a staging copy of the Supabase project; read-only checks are prepared in SERVER_PROPOSALS_NOT_RUN.md. Not tested.',
          '**Server-side atomic lock**: the client-side fix makes the loser read-only after ~1.5–4 s; a server function is proposed, not built.',
          '**U-08 large tables**: no virtual scrolling yet (1,000-line invoice ~0.5 s to open, 5,000 work orders ~0.6 s).',
          '**U-06 compact design**: only the font fix. The compact Segoe-UI look from the review prototypes was not applied. Per your earlier rule (new designs are an option, Classic stays the default) it would be built as a selectable look, module by module.',
          '**U-09 exports on Windows** (clipboard picture, PDF/print): not testable in this environment.',
          '**Code change, not runtime-tested**: the version check added to the tax-document re-upload (`tfPushAll`) needs real file storage; it was checked by reading only. Resync paging for very large companies (row caps) was not changed or tested.',
          'Legacy outbox entries saved by 1.0.954 have no base copy; after updating, those few entries are replayed the old way once.',
          'Lists other than an open work order are still not redrawn while any work-order form is open (existing guard kept on purpose); they catch up when it closes (S7 now measured: 2 redraws after close).']:
    t('- ' + x)
open(O, 'w').write('\n'.join(L) + '\n'); print('written', len(L))
