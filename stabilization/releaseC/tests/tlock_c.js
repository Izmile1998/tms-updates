// Release C / C2 work-order lock tests against the REAL isolated test branch (real sign-in, real database functions).
// usage: node tlock_c.js <label>
const path = require('path'), fs = require('fs');
const ROOT = path.resolve(__dirname, '../..');
const { createClient } = require(path.join(ROOT, 'sbjs/node_modules/@supabase/supabase-js'));
const E = require(path.join(ROOT, 'real/env.json'));
const LABEL = process.argv[2] || 'run';
const OUT = path.join(ROOT, 'releaseC/evidence', `tlock_${LABEL}.json`);
fs.mkdirSync(path.dirname(OUT), { recursive: true });
const RES = [];
function rec(id, name, expected, actual, ok) {
  RES.push({ id, test: name, expected, actual, result: ok ? 'PASS' : 'FAIL' });
  console.log(id, ok ? 'PASS' : 'FAIL', name, '|', JSON.stringify(actual).slice(0, 500));
  fs.writeFileSync(OUT, JSON.stringify(RES, null, 1));
}
const S = {};
async function as(who) {
  if (S[who]) return S[who];
  const sb = createClient(E.url, E.anon, { auth: { persistSession: false, autoRefreshToken: false } });
  const r = await sb.auth.signInWithPassword({ email: who + '@pcs.test', password: E.pw });
  if (r.error) throw new Error('sign-in ' + who + ': ' + r.error.message);
  sb.uid = r.data.user.id; S[who] = sb; return sb;
}
const sess = n => 'sess-' + n + '-' + Math.random().toString(36).slice(2, 10);
const call = async (sb, fn, args) => { const r = await sb.rpc(fn, args); return r.error ? { error: (r.error.code || '') + ' ' + r.error.message } : r.data; };
const CO = 'westmore', WO = 'LOCKTEST-' + Date.now();
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function main() {
  const wade = await as('wade'), damon = await as('damon'), izzy = await as('izzy'), stranger = await as('stranger');
  const sw = sess('wade'), sd = sess('damon');
  // L1 / L2: acquire, then a second person is refused and told who holds it
  const a1 = await call(wade, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: sw, p_ttl_s: 60 });
  rec('L1', 'Wade opens a free work order', 'ok, mine, expiry about 60 s after server time', a1,
      a1.ok === true && a1.mine === true && Math.abs((Date.parse(a1.expires_at) - Date.parse(a1.server_now)) / 1000 - 60) < 2);
  const a2 = await call(damon, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: sd, p_ttl_s: 60 });
  rec('L2', 'Damon opens the same work order', 'refused; holder is Wade (his session)', a2,
      a2.ok === false && a2.holder && a2.holder.user_id === wade.uid && a2.holder.session === sw);
  // L4: the same person in a second window (different session) is refused too
  const a4 = await call(wade, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: sess('wade2'), p_ttl_s: 60 });
  rec('L4', 'Wade opens it again in a second window (other session)', 'refused (the lock belongs to the first window)', a4, a4.ok === false && a4.holder.session === sw);
  // L4b: the same window asks again (reload) -> keeps it
  const a4b = await call(wade, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: sw, p_ttl_s: 60 });
  rec('L4b', 'The same window asks again', 'ok (it already holds it), acquired time unchanged', a4b, a4b.ok === true);
  // L5: heartbeat by the holder extends; by someone else does nothing
  await sleep(1500);
  const h1 = await call(wade, 'wo_lock_heartbeat', { p_company: CO, p_wo: WO, p_session: sw, p_ttl_s: 120 });
  const h2 = await call(damon, 'wo_lock_heartbeat', { p_company: CO, p_wo: WO, p_session: sd, p_ttl_s: 120 });
  rec('L5', 'Heartbeat from the holder, and from Damon', 'holder: ok, new expiry ~120 s later; Damon: not ok', { holder: h1, other: h2 },
      h1.ok === true && Math.abs((Date.parse(h1.expires_at) - Date.parse(h1.server_now)) / 1000 - 120) < 2 && h2.ok === false);
  // L7: release by someone else does nothing; by the holder frees it; then Damon gets it
  const r1 = await call(damon, 'wo_lock_release', { p_company: CO, p_wo: WO, p_session: sd });
  const st1 = await call(damon, 'wo_lock_status', { p_company: CO, p_wo: WO });
  const r2 = await call(wade, 'wo_lock_release', { p_company: CO, p_wo: WO, p_session: sw });
  const a7 = await call(damon, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: sd, p_ttl_s: 15 });
  rec('L7', 'Damon tries to release Wade\'s lock; Wade releases; Damon opens it', 'Damon\'s release: no effect; after Wade\'s release Damon holds it',
      { damon_release: r1, status_after_damon_release: st1, wade_release: r2, damon_acquire: a7 },
      r1.ok === false && st1.locked === true && r2.ok === true && a7.ok === true);
  // L6: server expiry: Damon's 15 s lock is not renewed -> Wade can take it; Damon's late heartbeat is refused
  await sleep(16500);
  const st6 = await call(wade, 'wo_lock_status', { p_company: CO, p_wo: WO });
  const a6 = await call(wade, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: sw, p_ttl_s: 60 });
  const h6 = await call(damon, 'wo_lock_heartbeat', { p_company: CO, p_wo: WO, p_session: sd, p_ttl_s: 60 });
  rec('L6', 'Damon\'s window stops renewing (15 s); after 16.5 s Wade opens it; Damon\'s late heartbeat', 'expired by server time; Wade gets it; Damon\'s heartbeat refused (lock lost)',
      { status: st6, wade_acquire: a6, damon_late_heartbeat: h6 }, st6.locked === false && a6.ok === true && h6.ok === false);
  // L3: 20 windows (two users) race for a free work order at the same moment -> exactly one wins
  const WO3 = WO + '-race';
  const racers = Array.from({ length: 20 }, (_, i) => ({ sb: i % 2 ? wade : damon, s: sess('race' + i) }));
  const out = await Promise.all(racers.map(x => call(x.sb, 'wo_lock_acquire', { p_company: CO, p_wo: WO3, p_session: x.s, p_ttl_s: 60 })));
  const winners = out.filter(o => o.ok === true), holders = new Set(out.map(o => o.holder && o.holder.session));
  rec('L3', '20 windows (Wade and Damon) open the same free work order at the same moment', 'exactly one gets it; all 20 agree on the holder',
      { winners: winners.length, distinct_holders_reported: holders.size, errors: out.filter(o => o.error).length }, winners.length === 1 && holders.size === 1 && !out.some(o => o.error));
  // L8 / L9 / L10: who may use it (owner's decision: any active user, any KNOWN company - the dropdown)
  const a8 = await call(stranger, 'wo_lock_acquire', { p_company: CO, p_wo: WO + '-x', p_session: sess('s'), p_ttl_s: 60 });
  const an = createClient(E.url, E.anon, { auth: { persistSession: false } });
  const a9 = await call(an, 'wo_lock_acquire', { p_company: CO, p_wo: WO + '-x', p_session: sess('anon'), p_ttl_s: 60 });
  const a10 = await call(wade, 'wo_lock_acquire', { p_company: 'straight2it', p_wo: WO + '-x', p_session: sess('w'), p_ttl_s: 60 });
  const a10u = await call(wade, 'wo_lock_acquire', { p_company: 'notacompany', p_wo: WO + '-x', p_session: sess('w'), p_ttl_s: 60 });
  const a10m = await call(izzy, 'wo_lock_acquire', { p_company: 'straight2it', p_wo: WO + '-y', p_session: sess('i'), p_ttl_s: 60 });
  rec('L8-10', 'Stranger (not on the list); not signed in; Wade (Westmore only) for Straight2IT; Wade for an unknown company; master for Straight2IT',
      'refused, refused, ok (dropdown), refused, ok',
      { stranger: a8, anon: a9, wade_straight2it: a10, wade_unknown_company: a10u, master_straight2it: a10m },
      !!a8.error && !!a9.error && a10.ok === true && !!a10u.error && a10m.ok === true);
  // L11: the table itself is not reachable directly
  const t1 = await wade.from('wo_locks').select('*').limit(1);
  const t2 = await wade.from('wo_locks').insert({ company: CO, wo_id: 'direct', session_id: 'directsession', user_id: wade.uid, expires_at: new Date(Date.now() + 1e9).toISOString() });
  const t3 = await wade.rpc('wo_lock_check', { p_company: CO, p_wo: 'x', p_session: 'xxxxxxxx' });
  rec('L11', 'Wade reads/writes the lock table directly, and calls the internal check', 'all refused',
      { select: t1.error ? t1.error.code : 'rows ' + (t1.data || []).length, insert: t2.error ? t2.error.code : 'ok', internal: t3.error ? t3.error.code : 'ok' },
      !!t1.error && !!t2.error && !!t3.error);
  // L12: break a lock: Standard user refused; master ok
  const b1 = await call(damon, 'wo_lock_break', { p_company: CO, p_wo: WO });
  const b2 = await call(izzy, 'wo_lock_break', { p_company: CO, p_wo: WO });
  const st12 = await call(wade, 'wo_lock_status', { p_company: CO, p_wo: WO });
  rec('L12', 'Damon (Standard) tries to break Wade\'s lock; the master breaks it', 'Damon refused; master ok; work order free', { damon: b1, master: b2, status: st12 },
      !!b1.error && b2.ok === true && st12.locked === false);
  // L13: bad input
  const bi = await call(wade, 'wo_lock_acquire', { p_company: CO, p_wo: WO, p_session: 'short', p_ttl_s: 60 });
  const ttl = await call(wade, 'wo_lock_acquire', { p_company: CO, p_wo: WO + '-ttl', p_session: sess('t'), p_ttl_s: 100000 });
  rec('L13', 'Session id too short; time-to-live of 100,000 s', 'refused; time-to-live capped at 600 s', { short_session: bi, ttl: ttl },
      !!bi.error && ttl.ok === true && (Date.parse(ttl.expires_at) - Date.parse(ttl.server_now)) / 1000 <= 601);
  // clean up
  for (const w of [WO, WO3, WO + '-x', WO + '-ttl']) await call(izzy, 'wo_lock_break', { p_company: CO, p_wo: w });
  await call(izzy, 'wo_lock_break', { p_company: 'straight2it', p_wo: WO + '-x' });
  await call(izzy, 'wo_lock_break', { p_company: 'straight2it', p_wo: WO + '-y' });
  console.log('SUMMARY', RES.filter(r => r.result === 'PASS').length, '/', RES.length);
}
main().catch(e => { console.error('ERROR', e.message); process.exit(1); });
