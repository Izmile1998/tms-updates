"""1.0.974 notes conversion: hand-typed date blocks -> real dated note entries (pure function, no I/O of its own).

A hand-typed block looks like
    ━━━━━━━━━            (or _____ / ----- / ===== ; optional)
    Update 11/10/2026
    ━━━━━━━━━            (optional)
    11:48 AM             (optional; one per entry)
    - opened a dispute case
Each block becomes one dated entry per time line (date = the Update date, time = the time line; a block's text before its
first time line becomes a date-only entry). Divider lines go away (the coloured day header replaces them). The text of
every entry is kept line for line; nothing is reworded. A "DISPUTE | Unit# ... | Invoice# ..." line at the top of a
Disputes note becomes the dispute's pinned subject ("Unite#" is corrected to "Unit#", as asked).
Anything that cannot be read with certainty is left exactly as it is (one entry) and reported.

convert_record(kind, rec, tz) -> dict(changed, reason, before, after, subject, entries, issues)
words_check(before_texts, after) -> dict(ok, missing, extra, pairs_ok)
"""
import re, hashlib, datetime
from zoneinfo import ZoneInfo

DIV = re.compile(r'^\s*[━─_\-=—]{3,}\s*$')
HDR = re.compile(r'^\s*Update(?:d)?\s+(\d{1,2})/(\d{1,2})/(\d{4})\s*$', re.I)
HDR_LOOSE = re.compile(r'^\s*Update(?:d)?\b', re.I)
TIME = re.compile(r'^\s*(\d{1,2}):(\d{2})\s*([AaPp])\.?[Mm]\.?\s*$')
SUBJ = re.compile(r'^\s*(Subject:\s*)?(DISPUTE\s*[|/].*)$', re.I)
AUTH = re.compile(r'^\s*-?\s*([A-Z][a-z]+(?:\s(?![Ee]mailed\b)[A-Z][a-z]+)?)(?:\s+[Ee]mailed)?\s*:(?:\s|$)')

def saver_name(user):
    u = str(user or '').strip()
    if not u: return ''
    if '@' in u: u = u.split('@')[0]
    return u[:1].upper() + u[1:]

def _nid(rid, i):
    return 'cv' + hashlib.sha1(f'{rid}|{i}'.encode()).hexdigest()[:12]

def _ts(y, mo, d, h, mi, tz):
    return datetime.datetime(y, mo, d, h, mi, tzinfo=tz).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

def _trim(lines):
    while lines and not lines[0].strip(): lines = lines[1:]
    while lines and not lines[-1].strip(): lines = lines[:-1]
    return lines

def parse_text(text, allow_subject):
    """-> (subject or None, subject_raw, preamble_lines, blocks[{date:(y,m,d), entries:[{time:(h,mi)|None, lines}]}], issues)"""
    lines = str(text).split('\n'); issues = []
    # find headers
    hi = [i for i, l in enumerate(lines) if HDR.match(l)]
    for i, l in enumerate(lines):
        if HDR_LOOSE.match(l) and not HDR.match(l) and len(l.strip()) < 40:
            issues.append(f'line {i+1} looks like a date header but has no full date: "{l.strip()}"')
    if not hi: return None, None, lines, [], issues
    first = hi[0]
    # the divider right above the first header belongs to the header
    pre_end = first - 1 if first > 0 and DIV.match(lines[first - 1]) else first
    pre = _trim(lines[:pre_end])
    subject = subject_raw = None
    if allow_subject and pre:
        m = SUBJ.match(pre[0])
        if m:
            subject_raw = pre[0]
            subject = m.group(2).strip().replace('Unite#', 'Unit#')
            pre = _trim(pre[1:])
    blocks = []
    for k, h in enumerate(hi):
        m = HDR.match(lines[h]); y, mo, d = int(m.group(3)), int(m.group(1)), int(m.group(2))
        try: datetime.date(y, mo, d)
        except ValueError: issues.append(f'"{lines[h].strip()}" is not a real date'); continue
        start = h + 1
        if start < len(lines) and DIV.match(lines[start]): start += 1
        end = hi[k + 1] if k + 1 < len(hi) else len(lines)
        if k + 1 < len(hi) and end - 1 >= start and DIV.match(lines[end - 1]): end -= 1
        body = lines[start:end]
        ents = []; cur = {'time': None, 'lines': []}
        for l in body:
            t = TIME.match(l)
            if t:
                if cur['time'] is not None or _trim(cur['lines']): ents.append(cur)
                hh, mi, ap = int(t.group(1)), int(t.group(2)), t.group(3).upper()
                if not (1 <= hh <= 12 and 0 <= mi <= 59): issues.append(f'"{l.strip()}" is not a real time'); hh = None
                cur = {'time': None if hh is None else ((hh % 12) + (12 if ap == 'P' else 0), mi), 'lines': []}
            else:
                if DIV.match(l): issues.append(f'a divider line inside the block of {lines[h].strip()}')
                cur['lines'].append(l)
        if cur['time'] is not None or _trim(cur['lines']): ents.append(cur)
        for e in ents:
            e['lines'] = _trim(e['lines'])
            if not e['lines']: issues.append(f'an empty entry under {lines[h].strip()}')
        if not ents: issues.append(f'nothing under {lines[h].strip()}')
        blocks.append({'date': (y, mo, d), 'entries': ents})
    return subject, subject_raw, pre, blocks, issues

def convert_record(kind, rec, tz=ZoneInfo('America/New_York')):
    """kind: 'cit' or 'disp'. rec: the record (dict) with notes[] and, for disputes, maybe the older note string."""
    rid = rec['id']
    src = []
    if isinstance(rec.get('notes'), list) and rec['notes']: src = [dict(n) for n in rec['notes']]
    elif kind == 'disp' and rec.get('note'):
        src = [{'ts': None, 'text': rec['note'], 'user': '', 'legacy': True}]
    out = []; subject = None; subject_raw = None; changed = False; issues_all = []; skipped = []
    for idx, n in enumerate(src):
        text = n.get('text') or ''
        allow_subj = kind == 'disp' and subject is None
        # a note that is only the subject line
        if allow_subj and SUBJ.match(text.strip()) and '\n' not in text.strip():
            subject_raw = text.strip(); subject = SUBJ.match(subject_raw).group(2).strip().replace('Unite#', 'Unit#'); changed = True
            continue
        subj, sraw, pre, blocks, issues = parse_text(text, allow_subj)
        if not blocks and not issues:
            out.append(n); continue                          # an ordinary note: untouched
        if issues:
            issues_all += issues; skipped.append({'index': idx, 'issues': issues}); out.append(n); continue
        if subj: subject, subject_raw = subj, sraw
        who = saver_name(n.get('user')) or (saver_name(rec.get('member')) if n.get('legacy') else '')
        if pre:                                               # text above the first block (not the subject): kept as it was
            keep = dict(n); keep['text'] = '\n'.join(pre)
            if keep.get('legacy'): keep.pop('legacy', None); keep['ts'] = keep['ts'] or rec.get('upd') and rec['upd'] + 'T12:00:00.000Z'
            out.append(keep)
        k = 0
        for b in blocks:
            for e in b['entries']:
                y, mo, d = b['date']
                body = '\n'.join(e['lines'])
                m = AUTH.match(e['lines'][0]) if e['lines'] else None
                author = m.group(1) if m else who
                if e['time'] is None: ts = _ts(y, mo, d, 0, 0, tz); nt = True
                else: ts = _ts(y, mo, d, e['time'][0], e['time'][1], tz); nt = False
                ent = {'ts': ts, 'nid': _nid(rid, f'{idx}.{k}'), 'text': body, 'user': author, 'cv': 974}
                if nt: ent['nt'] = 1
                out.append(ent); k += 1
        changed = True
    return {'id': rid, 'changed': changed, 'subject': subject, 'subject_raw': subject_raw, 'entries': out,
            'issues': issues_all, 'skipped': skipped, 'legacy': any(n.get('legacy') for n in src)}

WORD = re.compile(r'\S+')
def _words(s): return WORD.findall(s)

def words_check(before_texts, res, tz=ZoneInfo('America/New_York')):
    """Every word of the old notes must be in the new ones. Divider lines are expected to go; 'Update <date>' headers and
    time lines must come back as the entries' dates and times (checked separately); 'Subject:' becomes the pinned label;
    'Unite#' -> 'Unit#' is the one asked-for correction."""
    from collections import Counter
    old_words = Counter(); old_pairs = Counter()
    for t in before_texts:
        cur_date = None
        for l in str(t).split('\n'):
            if DIV.match(l): continue
            m = HDR.match(l)
            if m: cur_date = (int(m.group(3)), int(m.group(1)), int(m.group(2))); old_pairs[(cur_date, None, 'hdr')] += 0; continue
            tm = TIME.match(l)
            if tm and cur_date:
                hh = int(tm.group(1)) % 12 + (12 if tm.group(3).upper() == 'P' else 0)
                old_pairs[(cur_date, (hh, int(tm.group(2))))] += 1; continue
            old_words.update(w.replace('Unite#', 'Unit#') for w in _words(l))
    new_words = Counter(); new_pairs = Counter(); dates_new = set()
    if res['subject_raw']:
        new_words.update(_words(res['subject']))
        if re.match(r'^\s*Subject:', res['subject_raw'], re.I): new_words['Subject:'] += 1
    for e in res['entries']:
        new_words.update(_words(e.get('text') or ''))
        if e.get('cv') == 974:
            t = datetime.datetime.strptime(e['ts'], '%Y-%m-%dT%H:%M:%S.000Z').replace(tzinfo=datetime.timezone.utc).astimezone(tz)
            dates_new.add((t.year, t.month, t.day))
            if not e.get('nt'): new_pairs[((t.year, t.month, t.day), (t.hour, t.minute))] += 1
    dates_old = {k[0] for k in old_pairs if len(k) == 3}
    pairs_old = Counter({k: v for k, v in old_pairs.items() if len(k) == 2})
    missing = old_words - new_words; extra = new_words - old_words
    return {'ok': not missing and not extra and pairs_old == new_pairs and dates_old <= dates_new | set(),
            'missing': dict(missing), 'extra': dict(extra), 'times_ok': pairs_old == new_pairs,
            'dates_ok': dates_old == dates_new or not dates_old, 'n_words': sum(old_words.values())}
