"""Final assembly: DB sub-folder copies, bug evidence, privacy scan of every text file in the package."""
import os, re, shutil, json, zipfile, glob, subprocess
PK = 'C:/Users/USER/Desktop/PCS/audit/PKG'; DB = PK + '/11_Database_and_Synchronization'
cp = {'01_Database_Schema': ['DATABASE_ARCHITECTURE.md'], '02_Table_Relationships': ['DATABASE_RELATIONSHIPS.md'], '04_Sync_Flowcharts': ['SYNC_FLOWCHARTS.md', 'SYNC_ARCHITECTURE.md'],
      '05_Realtime_Subscriptions': ['REALTIME_SUBSCRIPTIONS.md'], '06_Database_Operations': ['DATABASE_OPERATIONS.csv', 'SYNC_FUNCTION_INDEX.csv'], '07_Offline_and_Recovery': ['OFFLINE_RECOVERY_REPORT.md'],
      '08_Multi_User_Tests': ['MULTI_USER_SYNC_REPORT.md'], '09_Data_Integrity': ['DATA_INTEGRITY_REPORT.md', 'SYNC_RISK_REGISTER.md'], '10_Database_Performance': ['DATABASE_PERFORMANCE_REPORT.md'],
      '11_Protected_Sync_Core': ['SYNC_PROTECTED_CORE.md'], '12_Regression_Tests': ['SYNC_REGRESSION_TESTS.md'], '13_Backup_and_Rollback': ['BACKUP_AND_ROLLBACK.md']}
for d, fs in cp.items():
    os.makedirs(f'{DB}/{d}', exist_ok=True)
    for f in fs: shutil.copy(f'{DB}/{f}', f'{DB}/{d}/{f}')
with open(f'{DB}/03_Synchronization_Source_Code/README.md', 'w') as f:
    f.write('# Synchronization source code (verbatim, credentials redacted)\n\nEach line is prefixed with its line number in index.html 1.0.954.\n\n| File | What |\n|---|---|\n| cloud_sync_core_lines_9676-10990.js | Whole cloud layer: outbox, merge, flush, pull, realtime, resync, sign-in |\n| aaaUnion_merge_wrapper_lines_20560-20640.js | Record-level merge for AAA rows |\n| v947_lists_after_pull_lines_24355-24385.js | Lists (vendors) after a pull |\n| live_world_broadcast_channel_lines_28385-28410.js | Live World broadcast channel |\n')
# bug evidence
KB = PK + '/10_Known_Bugs'; os.makedirs(KB, exist_ok=True)
ev = [('11_Database_and_Synchronization/08_Multi_User_Tests/S17_B_open_editor_after_A_change.png', 'BUG-001_S17_B_open_form_after_A_change.png'),
      ('04_Window_Resizing/Fleet/FLEET_AAA_Lease_Reports_Light_MinimumSize.png', 'BUG-007_AAA_Lease_Reports_MinimumSize.png'),
      ('04_Window_Resizing/Fleet/FLEET_Toll_Reports_Light_MinimumSize.png', 'BUG-007_Toll_Reports_MinimumSize.png'),
      ('04_Window_Resizing/Hr/HR_Drivers_Light_MinimumSize.png', 'BUG-007_Drivers_MinimumSize.png'),
            ('06_Interaction_States/FLEET_Invoices_CtrlF.png', 'BUG-008_Invoices_CtrlF.png')]
for s, d in ev:
    if os.path.exists(f'{PK}/{s}'): shutil.copy(f'{PK}/{s}', f'{KB}/{d}')
    else: print('missing evidence', s)
for s, d in [('BUG_Chains_PageError_OnOpen.png', 'BUG-005_Chains_PageError_OnOpen.png'), ('BUG_Invoices_Esc_Closes_Window.png', 'OBS_Invoices_Esc_Closes_Window.png')]:
    if os.path.exists(f'{KB}/{s}'): os.replace(f'{KB}/{s}', f'{KB}/{d}')
    elif not os.path.exists(f'{KB}/{d}'): print('missing', s)
# privacy scan of text content (including inside xlsx)
real = json.load(open('C:/Users/USER/Desktop/PCS/audit/real_terms.json'))
pat_bad = [re.compile(p) for p in [r'tmudehcx', r'sb_publishable_', r'eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}', r'tms-gateway\.[a-z0-9-]+\.workers\.dev', r'0034531196', r'69677300', r'85-2491725', r'87-2765790']]
email = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|net|org|us|io)\b'); phone = re.compile(r'\(\d{3}\) ?\d{3}-\d{4}|(?<![\d.])\d{3}-\d{3}-\d{4}(?!\d)')
hits = []
def scan(name, txt):
    for p in pat_bad:
        if p.search(txt): hits.append((name, p.pattern))
    for m in email.finditer(txt):
        if m.group(0).lower() not in ('redacted@example.com', 'noreply@anthropic.com') and not m.group(0).endswith('.test'): hits.append((name, 'email ' + m.group(0)))
    for m in phone.finditer(txt):
        if '555' not in m.group(0): hits.append((name, 'phone ' + m.group(0)))
    up = txt.upper()
    for r in real:
        if r in up: hits.append((name, 'name ' + r))
for root, _, files in os.walk(PK):
    for f in files:
        p = os.path.join(root, f); rel = os.path.relpath(p, PK)
        if f.endswith(('.md', '.csv', '.json', '.txt', '.html', '.sql', '.js', '.py', '.css')):
            scan(rel, open(p, encoding='utf-8', errors='ignore').read())
        elif f.endswith('.xlsx'):
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if n.endswith('.xml'): scan(rel + ':' + n, z.read(n).decode('utf-8', 'ignore'))
print('privacy hits', len(hits)); [print(h) for h in hits[:60]]
json.dump(hits, open('C:/Users/USER/Desktop/PCS/audit/privacy_hits.json', 'w'), indent=1)
