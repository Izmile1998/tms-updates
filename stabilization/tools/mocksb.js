/* browser side of the kv_store stand-in: the same calls the app makes to Supabase */
(() => {
  const URL0 = 'http://localhost:8766';
  class Q {
    constructor(t) { this.q = { table: t, op: 'select', f: [] }; }
    select(c, o) { if (this.q.op === 'select') { this.q.cols = c; if (o && o.count) this.q.count = o.count; } else this.q.ret = true; return this; }
    insert(v) { this.q.op = 'insert'; this.q.v = v; return this; }
    upsert(v) { this.q.op = 'upsert'; this.q.v = v; return this; }
    update(v) { this.q.op = 'update'; this.q.v = v; return this; }
    delete() { this.q.op = 'delete'; return this; }
    eq(c, v) { this.q.f.push(['eq', c, v]); return this; }
    neq(c, v) { this.q.f.push(['neq', c, v]); return this; }
    like(c, v) { this.q.f.push(['like', c, v]); return this; }
    not(c, op, v) { this.q.f.push(['not_' + op, c, v]); return this; }
    in(c, v) { this.q.f.push(['in', c, v]); return this; }
    is(c, v) { this.q.f.push(['is', c, v]); return this; }
    order() { return this; }
    range(a, b) { this.q.range = [a, b]; return this; }
    limit(n) { this.q.limit = n; return this; }
    maybeSingle() { this.q.single = 'maybe'; return this; }
    single() { this.q.single = 'one'; return this; }
    then(ok, no) {
      return fetch(URL0 + '/q', { method: 'POST', body: JSON.stringify(this.q) }).then(r => r.json())
        .catch(e => ({ data: null, error: { message: 'Failed to fetch', code: 'NET' } })).then(ok, no);
    }
  }
  const ch = { on() { return ch; }, subscribe() { return ch; }, unsubscribe() { } };
  window.__MOCK = {
    /* like supabase-js 2.x: from() offers only select/insert/upsert/update/delete; filters exist only after one of them */
    from: t => { const q = new Q(t); return { select: (c, o) => q.select(c, o), insert: v => q.insert(v), upsert: (v, o) => q.upsert(v, o), update: v => q.update(v), delete: () => q.delete() }; }, channel: () => ch, removeChannel() { }, removeAllChannels() { },
    auth: { getSession: async () => ({ data: { session: null } }), signOut: async () => ({}) },
    rpc: async () => ({ data: null, error: null }),
    storage: { from: () => ({ upload: async () => ({ error: { message: 'no storage' } }), download: async () => ({ error: { message: 'no storage' } }) }) }
  };
  /* realtime: every change, own ones included, in order */
  window.__mockLive = (cb) => {
    let since = 0, stop = false;
    (async function loop() {
      while (!stop) {
        try { const r = await (await fetch(URL0 + '/ev?since=' + since)).json(); since = r.next; for (const e of r.ev) { try { cb(e); } catch (x) { console.warn(x); } } } catch (x) { }
        await new Promise(r => setTimeout(r, 120));
      }
    })();
    return () => { stop = true; };
  };
})();
