"""Builds the index/coverage files of the audit package from the crawl data. Run last."""
import json, csv, os, re, collections
PK = 'C:/Users/USER/Desktop/PCS/audit/PKG'; A = 'C:/Users/USER/Desktop/PCS/audit'
rib = json.load(open('C:/Users/USER/Desktop/PCS/ribbon.json'))
mods = {}
for f, th, da in [('modules_light_populated.jsonl', 'Light', 'Populated'), ('modules_dark_populated.jsonl', 'Dark', 'Populated'), ('modules_light_empty.jsonl', 'Light', 'Empty')]:
    for l in open(f'{A}/{f}'):
        r = json.loads(l); mods.setdefault((r['tab'], r['module']), {})[(th, da)] = r
# ---- screenshot index: dedupe (folder,file) keep last; add files that exist but are not indexed
rows = {}
for l in open(f'{A}/index.jsonl'):
    r = json.loads(l); rows[(r['folder'], r['file'])] = r
def guess(folder, fn):
    parts = folder.split('/'); tab = parts[1] if len(parts) > 1 and parts[0] in ('02_All_Modules', '04_Window_Resizing', '05_Dark_Mode') else ''
    module = parts[2].replace('_', ' ') if len(parts) > 2 else ''
    theme = 'Dark' if ('Dark' in fn or folder.startswith('05_')) else 'Light'
    return {'file': fn, 'folder': folder, 'tab': tab.upper(), 'module': module, 'window': module, 'state': re.sub(r'\.png$', '', fn).replace('_', ' '), 'theme': theme, 'dims': '', 'resolution': '1920x1080', 'bug': '', 'desc': ''}
for root, _, files in os.walk(PK):
    for fn in files:
        if not fn.lower().endswith(('.png', '.gif')) or root.endswith('/source'): continue
        folder = os.path.relpath(root, PK)
        if (folder, fn) not in rows:
            g = guess(folder, fn)
            if folder.startswith('11_'): g.update(tab='FLEET', module='Work Orders', window='Work order (two-PC sync test)', resolution='1500x900', desc='Multi-user sync test screenshot (PC B)')
            if folder.startswith('07_') and 'clipboard' in fn: g.update(window='Clipboard picture produced by Copy picture', state='Exported image', resolution='(image)')
            if folder.startswith('10_'):
                b = fn.split('_')[0]; g.update(bug=b if b.startswith('BUG') else '', desc='Evidence copy; see BUG_REPORT.md' if b.startswith('BUG') else 'By-design behaviour (see BUG_REPORT.md, observed behaviour)')
            if folder.startswith('Recordings'): g.update(window='Recording (GIF)', resolution='1440x860')
            rows[(folder, fn)] = g
rows = {k: v for k, v in rows.items() if os.path.exists(f'{PK}/{k[0]}/{k[1]}')}
for (folder, fn), r in rows.items():
    if folder.startswith('10_') and fn.startswith('BUG-') and not r.get('bug'): r['bug'] = fn.split('_')[0]
# fill window dims for module screenshots from crawl data
for (folder, fn), r in rows.items():
    if not r.get('dims'):
        for (tab, mod), d in mods.items():
            if r.get('module', '').replace('_', ' ') == mod and r.get('tab', '').upper() == tab:
                th = (r.get('theme', 'Light'), 'Empty' if 'Empty' in fn else 'Populated')
                x = d.get(th) or d.get(('Light', 'Populated'))
                if x and x.get('size') and 'Normal' in fn: r['dims'] = f"{x['size'][0]}x{x['size'][1]}"
                if x and x.get('min') and 'MinimumSize' in fn and x['min'].get('min'): r['dims'] = f"{x['min']['min'][0]}x{x['min']['min'][1]}"
with open(f'{PK}/SCREENSHOT_INDEX.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['filename', 'folder', 'tab', 'module', 'window', 'state', 'theme', 'window_dimensions', 'resolution', 'bug_id', 'description'])
    for (folder, fn), r in sorted(rows.items()):
        w.writerow([fn, folder, r.get('tab', ''), r.get('module', ''), r.get('window', ''), r.get('state', ''), r.get('theme', ''), r.get('dims', ''), r.get('resolution', ''), r.get('bug', ''), r.get('desc', '')])
print('screenshots indexed', len(rows))
# ---- module coverage
shots_by_mod = collections.Counter()
for (folder, fn), r in rows.items():
    shots_by_mod[(str(r.get('tab', '')).upper(), str(r.get('module', '')).replace('_', ' '))] += 1
bugs_by_mod = json.load(open(f'{A}/bugs_by_module.json')) if os.path.exists(f'{A}/bugs_by_module.json') else {}
cov = []
for t in rib:
    for g in t['groups']:
        for it in g['items']:
            d = mods.get((t['label'], it), {})
            lp, dp, le = d.get(('Light', 'Populated')), d.get(('Dark', 'Populated')), d.get(('Light', 'Empty'))
            opened = bool(lp and lp.get('title'))
            floating = it in ('Delete Documents', 'Permit Portals')
            cov.append({'tab': t['label'], 'group': g['group'], 'module': it, 'visible_in_ribbon': 'yes' if t['vis'] else 'no (hidden tab)',
                        'opened_in_test': 'yes' if opened else ('yes (floating dialog)' if floating else ('not in crawl' if not lp else 'no')),
                        'light_populated': 'yes' if lp and lp.get('title') else 'no', 'light_empty': 'yes' if le and le.get('title') else 'no', 'dark': 'yes' if dp and dp.get('title') else 'no',
                        'maximized': 'yes' if opened else 'no', 'minimum_size': 'yes' if opened and lp.get('min') else 'no',
                        'default_size': f"{lp['size'][0]}x{lp['size'][1]}" if opened and lp.get('size') else '', 'minimum_size_px': 'x'.join(map(str, lp['min']['min'])) if opened and lp.get('min') and lp['min'].get('min') else '',
                        'open_ms_first': lp.get('open_ms', '') if lp else '', 'subtabs': len(lp.get('subtabs') or []) if lp else '',
                        'screenshots': shots_by_mod.get((t['label'], it), 0), 'page_errors': '; '.join((lp or {}).get('errs') or [])[:160],
                        'bugs': ', '.join(bugs_by_mod.get(it, [])), 'notes': '' if opened else ('Opens a floating dialog (.dd-ov), not a child window; captured by textra2.py' + ('; file list request fails here (net::ERR_FAILED), list empty' if it=='Delete Documents' else '') if floating else ('Imaging tab is hidden in the app' if not t['vis'] else 'Did not open in the test environment'))})
with open(f'{PK}/MODULE_COVERAGE.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(cov[0].keys())); w.writeheader(); w.writerows(cov)
print('modules', len(cov), 'opened', sum(1 for c in cov if c['opened_in_test'] == 'yes'))
# ---- APP_MODULES.md
L = ['# App modules — PCS TMS 1.0.954', '', 'Every ribbon tab and button of the app as found in the running 1.0.954 build (signed in as a Master user, so every button the app can show is listed). "Imaging" is a tab the app keeps hidden. Default size = size the window opens at in a 1920x1080 workspace; minimum = smallest size reached by dragging the window corner. Times are the first open in the crawl; repeat timings are in PERFORMANCE_REPORT.md.', '']
for t in rib:
    L.append(f"## {t['label'].title()}{'' if t['vis'] else ' (hidden tab)'}")
    if not t['groups']: L += ['', 'No ribbon buttons (start page).', '']; continue
    L += ['', '| Group | Module | Opens window | Default size | Minimum size | Sub-tabs | First open (ms) | Notes |', '|---|---|---|---|---|---|---|---|']
    for g in t['groups']:
        for it in g['items']:
            c = next(x for x in cov if x['tab'] == t['label'] and x['module'] == it)
            lp = mods.get((t['label'], it), {}).get(('Light', 'Populated')) or {}
            sub = ', '.join(lp.get('subtabs') or [])[:120]
            L.append(f"| {g['group']} | {it} | {c['opened_in_test']} | {c['default_size']} | {c['minimum_size_px']} | {sub} | {c['open_ms_first']} | {c['notes'] or c['page_errors']} |")
    L.append('')
L += ['## Other windows and panels (not on the ribbon)', '', '* Settings panel (gear, top right), Software update panel (download icon), Reminders (bell).', '* Work order record form (`wo-detail:<id>`), new work order form, files/attachments.', '* Invoice line window (`lline:<invoice>:<unit>`), invoice upload dialog, "Read with Claude AI?" prompt for unreadable PDFs.', '* AAA Lease Reports: payment breakdown, classify-expense window, column list, right-click menu, print preview.', '* Quit confirmation, Connection Lost overlay (v94), Cloud Status.', '', 'Screenshots of each: `03_Popups_and_Dialogs/`.']
open(f'{PK}/APP_MODULES.md', 'w').write('\n'.join(L) + '\n')
# ---- source file tree
with open(f'{PK}/09_Technical_Information/SOURCE_FILE_TREE.md', 'w') as f:
    f.write('# Source file tree\n\nThe application is a single file. Published layout in the update repository:\n\n```\ntms-updates/\n  live/\n    index.html      the whole app (HTML + CSS + JS), 1.0.954\n    version.json    {"build": "1.0.954", "sha256": "..."}\n    notes.json      release notes per build\n```\n\nInside index.html (line ranges, 1.0.954):\n\n```\n')
    src = open(f'{PK}/09_Technical_Information/source/index_1.0.954_SANITIZED.html', encoding='utf-8').read().split('\n')
    marks = [(i + 1, l.strip()[:110]) for i, l in enumerate(src) if re.match(r'\s*<(script|style)\b', l) or re.match(r'\s*/\* ?(=+|-{3,}) ', l)]
    for n, l in marks[:400]: f.write(f'{n:>6}  {l}\n')
    f.write(f'```\n\nTotal lines: {len(src)}. Function index: FUNCTION_INDEX_ALL.csv. Test copy used in this audit = this build + one line `window.__ev=c=>eval(c);` (line 28636) so scripts can call app functions.\n')
print('done')
