"""A small stand-in for the Supabase kv_store table, for testing several computers at once.
Speaks a tiny JSON protocol used by mocksb.js (the browser side): POST /q runs one query, GET /ev?since=N
returns the change events (like Supabase realtime, including the sender's own changes). POST /cfg sets
test switches: delay (ms, random up to this), lose_next (apply the next write but answer with an error),
reset (empty the table)."""
import json, random, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()
ROWS = {}          # (company,key) -> row
EVENTS = []        # list of dicts
CFG = {'delay': 0, 'lose_next': 0, 'echo_delay': 0, 'fail_writes': 0, 'fail_all': 0, 'race_next': 0, 'late_full_select': 0, 'max_rows': 0, 'fail_reads': 0, 'jsonb': 0}
STATS = {'q': 0, 'writes': 0}
def jb(v):
    # like Postgres jsonb: object keys come back sorted by length, then bytewise (and the last duplicate wins)
    if isinstance(v, dict): return {k: jb(v[k]) for k in sorted(v, key=lambda k: (len(k.encode()), k.encode()))}
    if isinstance(v, list): return [jb(x) for x in v]
    return v
def jrow(r):
    if CFG.get('jsonb') and isinstance(r, dict) and 'value' in r: r = dict(r); r['value'] = jb(r['value'])
    return r

def path_get(row, col):
    # 'value->m->>rev' style JSON paths
    if '->' not in col:
        return row.get(col)
    parts = []
    rest = col
    first, rest = rest.split('->', 1)
    v = row.get(first)
    text = False
    while rest:
        if rest.startswith('>'):
            text = True; rest = rest[1:]
        if '->' in rest:
            k, rest = rest.split('->', 1)
        else:
            k, rest = rest, ''
        v = v.get(k) if isinstance(v, dict) else None
    if text and v is not None:
        if isinstance(v, bool): return 'true' if v else 'false'
        if isinstance(v, float) and v.is_integer(): return str(int(v))
        if isinstance(v, (dict, list)): return json.dumps(v)
        return str(v)
    return v

def like(val, pat):
    import re
    if val is None: return False
    rx = '^' + re.escape(pat).replace('%', '.*').replace('_', '.') + '$'
    return re.match(rx, str(val)) is not None

def match(row, f):
    op, col, val = f
    v = path_get(row, col)
    if op == 'eq': return v is not None and str(v) == str(val) if not isinstance(v, (int, float)) or isinstance(v, bool) else str(v) == str(val)
    if op == 'neq': return str(v) != str(val)
    if op == 'like': return like(v, val)
    if op == 'not_like': return not like(v, val)
    if op == 'in': return v in val
    if op == 'is': return v is val
    return True

def run(q):
    t = q.get('table')
    if t != 'kv_store':
        return {'data': [] if not q.get('single') else None, 'error': None}
    op = q['op']; fl = q.get('f', [])
    if op == 'select' and CFG.get('fail_reads'):
        return {'data': None, 'error': {'message': 'database could not be reached (test)', 'code': '503'}}
    if op in ('insert', 'upsert', 'update', 'delete') and CFG.get('fail_all'):
        return {'data': None, 'error': {'message': 'server refused (test)', 'code': '500'}}
    if op in ('insert', 'upsert', 'update', 'delete') and CFG['fail_writes'] and str(q.get('v', {}).get('key', '') if isinstance(q.get('v'), dict) else '').startswith('est:') or (op == 'update' and CFG['fail_writes'] and any(f[1] == 'key' and str(f[2]).startswith('est:') for f in fl)):
        return {'data': None, 'error': {'message': 'server refused (test)', 'code': '500'}}
    # race_next: another computer saves the same row just before each of the next N version-checked updates
    if op == 'update' and CFG['race_next'] and any(f[1] == 'updated_at' for f in fl):
        CFG['race_next'] -= 1
        tgt = [r for r in ROWS.values() if all(match(r, f) for f in fl if f[1] != 'updated_at')]
        for r in tgt:
            n = STATS.setdefault('race', 0) + 1; STATS['race'] = n
            nr = dict(r); v = nr.get('value')
            if isinstance(v, list): nr['value'] = v + [{'id': 'RACE-%d' % n, 'unit': '585512', 'status': 'Open', 'notes': 'competitor %d' % n, 'lines': [], 'services': [], 'files': []}]
            nr['updated_at'] = '2099-01-01T00:00:%02d.000Z' % n; nr['updated_by'] = 'competitor'
            ROWS[(r['company'], r['key'])] = nr
            EVENTS.append({'eventType': 'UPDATE', 'new': dict(nr), 'old': dict(r), 'at': time.time(), 'commit_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime()) + 'Z'})
    rows = [r for r in ROWS.values() if all(match(r, f) for f in fl)]
    lose = False
    if op in ('insert', 'upsert', 'update', 'delete') and CFG['lose_next']:
        CFG['lose_next'] -= 1; lose = True
    now = time.time()
    if op == 'select':
        rows.sort(key=lambda r: r['key'])
        total = len(rows)
        if q.get('range'): a, b = q['range']; rows = rows[a:b + 1]
        if CFG.get('max_rows'): rows = rows[:CFG['max_rows']]  # like PostgREST's max-rows cut-off
        if q.get('limit'): rows = rows[:q['limit']]
        cols = [c.strip() for c in str(q.get('cols') or '*').split(',')]
        data = [dict(r) if cols == ['*'] else {c: r.get(c) for c in cols} for r in rows]
    elif op in ('insert', 'upsert'):
        vals = q['v'] if isinstance(q['v'], list) else [q['v']]
        data = []
        for v in vals:
            k = (v['company'], v['key'])
            if k in ROWS and op == 'insert':
                return {'data': None, 'error': {'code': '23505', 'message': 'duplicate key value violates unique constraint'}}
            old = ROWS.get(k)
            v = jrow(v); ROWS[k] = dict(v)
            EVENTS.append({'eventType': 'UPDATE' if old else 'INSERT', 'new': dict(v), 'old': dict(old) if old else None, 'at': now, 'commit_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(now)) + ('%.3fZ' % (now % 1))[1:]})
            data.append(dict(v)); STATS['writes'] += 1
    elif op == 'update':
        data = []
        for r in rows:
            nr = dict(r); nr.update(q['v']); nr = jrow(nr); ROWS[(r['company'], r['key'])] = nr
            EVENTS.append({'eventType': 'UPDATE', 'new': dict(nr), 'old': dict(r), 'at': now, 'commit_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(now)) + ('%.3fZ' % (now % 1))[1:]}); data.append(dict(nr)); STATS['writes'] += 1
    elif op == 'delete':
        data = []
        for r in rows:  # like the real kv_guard_mass_delete trigger: a list of 10 or more items cannot be deleted
            if isinstance(r.get('value'), list) and len(r['value']) >= 10 and str(r['key']).startswith(('db:', 'list:')):
                return {'data': None, 'error': {'code': 'P0001', 'message': 'Blocked: %s (%d items) cannot be deleted' % (r['key'], len(r['value']))}}
        for r in rows:
            del ROWS[(r['company'], r['key'])]
            EVENTS.append({'eventType': 'DELETE', 'new': None, 'old': dict(r), 'at': now, 'commit_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(now)) + ('%.3fZ' % (now % 1))[1:]}); data.append(dict(r))
    else:
        return {'data': None, 'error': {'message': 'unknown op'}}
    if lose:
        return {'data': None, 'error': {'message': 'network timeout (test: the answer was lost)', 'code': 'LOST'}}
    s = q.get('single')
    if s:
        if len(data) > 1: return {'data': None, 'error': {'message': 'more than one row'}}
        if s == 'one' and not data: return {'data': None, 'error': {'message': 'no rows'}}
        return {'data': data[0] if data else None, 'error': None}
    if op != 'select' and not q.get('ret'):
        return {'data': None, 'error': None}
    out = {'data': data, 'error': None}
    if op == 'select' and q.get('count'): out['count'] = total
    return out

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.end_headers()
    def send(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200); self.cors(); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith('/ev'):
            since = int(self.path.split('since=')[1].split('&')[0]) if 'since=' in self.path else 0
            with LOCK:
                cut = time.time() - CFG['echo_delay'] / 1000.0
                n = len(EVENTS)
                # events are delivered in order; with echo_delay they arrive late (like a slow realtime connection)
                upto = since
                while upto < n and EVENTS[upto]['at'] <= cut: upto += 1
                out = EVENTS[since:upto]
            return self.send({'ev': out, 'next': upto})
        if self.path.startswith('/dump'):
            with LOCK: return self.send({'rows': list(ROWS.values()), 'stats': STATS, 'events': len(EVENTS)})
        self.send({'ok': 1})
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'{}')
        if self.path.startswith('/cfg'):
            with LOCK:
                if body.get('reset'): ROWS.clear(); EVENTS.clear(); STATS['race'] = 0
                if body.get('reset') or body.get('zero'): STATS['sel_bytes'] = 0; STATS['sel_n'] = 0
                for k in ('delay', 'lose_next', 'echo_delay', 'fail_writes', 'fail_all', 'race_next', 'late_full_select', 'max_rows', 'fail_reads', 'jsonb'):
                    if k in body: CFG[k] = body[k]
                if 'rows' in body:
                    for r in body['rows']: ROWS[(r['company'], r['key'])] = jrow(r)
                for ck in body.get('drop', []): ROWS.pop((ck[0], ck[1]), None)  # removed with no live event (a missed DELETE)
            return self.send({'ok': 1, 'cfg': CFG})
        d = CFG['delay']
        if d: time.sleep(random.random() * d / 1000.0)
        with LOCK:
            STATS['q'] += 1
            res = run(body)
            late = CFG['late_full_select'] if body.get('op') == 'select' and any(f[0] == 'in' for f in body.get('f', [])) else 0
        if late: time.sleep(late / 1000.0)
        if d: time.sleep(random.random() * d / 1000.0)
        if body.get('op') == 'select':
            with LOCK: STATS['sel_bytes'] = STATS.get('sel_bytes', 0) + len(json.dumps(res)); STATS['sel_n'] = STATS.get('sel_n', 0) + 1
        self.send(res)

if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 8766), H).serve_forever()
