// NEW-01..NEW-04 tests. Functions are cut out of the given build file and run unchanged.
// The re-check tests use the real supabase-js 2.45.4 client; its fetch is answered like PostgREST
// (Content-Range with total when count=exact is requested), so the library's own parsing is exercised.
// usage: node tnew.js <build.html> <out.json>
const fs = require('fs');
const { createClient } = require('C:/Users/USER/Desktop/PCS/sbjs/node_modules/@supabase/supabase-js');
const [, , BUILD, OUT] = process.argv;
const S = fs.readFileSync(BUILD, 'utf8');
const cut = (start, end) => { const a = S.indexOf(start); if (a < 0) return ''; const b = S.indexOf(end, a + start.length); return S.slice(a, b); };
const DEEP = cut('function v102DeepEqual(', '\n}\n') + '\n}\n';
const LIMERGE = cut('function liMergeLineArray(', '\n/*') || cut('function liMergeLineArray(', '\nfunction ');
const SYNC = cut('/* ===== V960 (NEW-01)', 'function cloudScheduleReconnect(') || cut('function cloudSeen(', 'function cloudScheduleReconnect(');
const RES = []; const rec = (id, area, name, expected, actual, ok) => { RES.push({ id, area, test: name, expected, actual, result: ok ? 'PASS' : 'FAIL' }); console.log(id, ok ? 'PASS' : 'FAIL', name, '|', JSON.stringify(actual).slice(0, 220)); };
const clone = x => JSON.parse(JSON.stringify(x));

// ---------- merge sandbox ----------
function mergeEnv() {
  const env = { cloudDeleteConflictEvents: [], liIsNC: () => false };
  const f = new Function('env', `with(env){${DEEP}\n${S.includes('function v960Fnv(') ? cut('function v960Fnv(', '/* ===== V960 (NEW-04)') : ''}\n${LIMERGE}\n return {liMergeLineArray, v960LineKeys: typeof v960LineKeys==='function'?v960LineKeys:null, v960StampInv: typeof v960StampInv==='function'?v960StampInv:null};}`);
  return Object.assign(env, f(env));
}
const A = { unit: '588295', type: 'Lease', desc: 'first charge', from: '11/01/26', to: '11/30/26', total: 1627.55 };
const B = { unit: '588295', type: 'Lease', desc: 'continuation', from: '11/01/26', to: '11/30/26', total: 832.93 };
const C = { unit: '585512', type: 'Rental', desc: 'rental', from: '11/03/26', to: '11/09/26', total: 410.00 };
const find = (arr, desc) => arr.filter(x => x.desc === desc);

// NEW-01
{ const e = mergeEnv(); const out = e.liMergeLineArray([A, B], [{ ...A, stOv: 'ok' }, B], [B, A], 'inv1');
  rec('N1a', 'NEW-01', 'A reviews the first charge, B reverses the order of the two 588295 charges', 'review stays on the $1,627.55 charge',
    out.map(x => ({ desc: x.desc, total: x.total, stOv: x.stOv || null })), out.length === 2 && find(out, 'first charge')[0]?.stOv === 'ok' && !find(out, 'continuation')[0]?.stOv); }
{ const e = mergeEnv(); const out = e.liMergeLineArray([A, B, C], [{ ...A, stOv: 'ok' }, B, C], [C, { ...B, stOv: 'bad' }, A], 'inv1');
  rec('N1b', 'NEW-01', 'Two computers review different charges of the same unit while the order changes', 'first charge ok, continuation bad, 3 rows',
    out.map(x => ({ desc: x.desc, stOv: x.stOv || null })), out.length === 3 && find(out, 'first charge')[0]?.stOv === 'ok' && find(out, 'continuation')[0]?.stOv === 'bad'); }
{ const e = mergeEnv(); const T = { unit: '585512', type: 'Toll', desc: 'Toll I-80', from: '11/04/26', time: '9:14 AM', total: 6.5 };
  const out = e.liMergeLineArray([T, T, C], [T, { ...T, stOv: 'ok' }, C], [C, T, T], 'inv1');
  rec('N1c', 'NEW-01', 'Two identical legitimate charges (same toll twice); one is reviewed while the list is reordered', '2 toll charges kept, exactly 1 reviewed',
    out.map(x => ({ desc: x.desc, stOv: x.stOv || null })), find(out, 'Toll I-80').length === 2 && find(out, 'Toll I-80').filter(x => x.stOv === 'ok').length === 1 && out.length === 3); }
{ const e = mergeEnv(); if (!e.v960StampInv) rec('N1d', 'NEW-01', 'Stored ids survive an amount correction', 'n/a', 'no stored ids in this build', false); else {
  const inv = { kind: 'Contract & Rental', lines: clone([A, B]) }; e.v960StampInv(inv); const base = inv.lines;
  const local = clone(base); local[0].stOv = 'ok'; const remote = clone(base); remote[0].total = 1600.00; remote.reverse();
  const out = e.liMergeLineArray(base, local, remote, 'inv1'); const a = out.find(x => x.desc === 'first charge');
  rec('N1d', 'NEW-01', 'Stored ids: A reviews a charge while B corrects its amount and reorders', 'one row with review ok and amount 1600; 2 rows', out.map(x => ({ desc: x.desc, total: x.total, stOv: x.stOv || null })), out.length === 2 && a && a.stOv === 'ok' && a.total === 1600); } }
{ const e = mergeEnv(); if (!e.v960StampInv) rec('N1e', 'NEW-01', 'New computer (stored ids) and older computer (no ids) edit the same invoice', 'n/a', 'no stored ids in this build', false); else {
  const inv = { kind: 'Contract & Rental', lines: clone([A, B, C]) }; e.v960StampInv(inv);
  const base = [A, B, C], local = clone(inv.lines); local[1].stOv = 'bad'; const remote = [{ ...C, stOv: 'ok' }, A, B];
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N1e', 'NEW-01', 'One computer has stored ids (and reviews), the other has none (older copy, reordered + reviews)', '3 rows, no duplicates, both reviews on the right rows', out.map(x => ({ desc: x.desc, stOv: x.stOv || null, lid: !!x.lid })), out.length === 3 && find(out, 'continuation')[0]?.stOv === 'bad' && find(out, 'rental')[0]?.stOv === 'ok'); } }
{ const e = mergeEnv(); if (!e.v960LineKeys) rec('N1f', 'NEW-01', 'Same id for the same row on every computer, any order', 'n/a', 'no ids in this build', false); else {
  const k1 = e.v960LineKeys([A, B, C]), k2 = e.v960LineKeys([C, B, A]); const m1 = { [A.desc]: k1[0], [B.desc]: k1[1], [C.desc]: k1[2] }, m2 = { [C.desc]: k2[0], [B.desc]: k2[1], [A.desc]: k2[2] };
  const k3 = e.v960LineKeys([{ ...A, stOv: 'ok', dispId: 'D1', sub: '585512', type: 'Contract' }])[0];
  rec('N1f', 'NEW-01', 'Computed id: same in any order; review, dispute, substitute and type label do not change it', 'equal ids', { m1, m2, reviewed_same: k3 === m1[A.desc] }, Object.keys(m1).every(k => m1[k] === m2[k]) && k3 === m1[A.desc]); } }

// NEW-02
const stamped = e => { const inv = { kind: 'Contract & Rental', lines: clone([A, B, C]) }; if (e.v960StampInv) e.v960StampInv(inv); return inv.lines; };
{ const e = mergeEnv(); const base = stamped(e); const local = clone(base); local[1].stOv = 'ok'; const remote = clone(base).filter(x => x.desc !== 'continuation');
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N2a', 'NEW-02', 'B deleted the continuation charge; A (saving now) reviewed it', 'stays deleted; A\'s reviewed copy kept for review', { rows: out.map(x => x.desc), review_items: e.cloudDeleteConflictEvents.length }, !find(out, 'continuation').length && e.cloudDeleteConflictEvents.length === 1 && e.cloudDeleteConflictEvents[0].record.stOv === 'ok'); }
{ const e = mergeEnv(); const base = stamped(e); const local = clone(base).filter(x => x.desc !== 'continuation'); const remote = clone(base); remote[1].stOv = 'bad';
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N2b', 'NEW-02', 'A (saving now) deleted the charge; B reviewed it meanwhile', 'stays deleted; B\'s reviewed copy kept for review (not silently lost)', { rows: out.map(x => x.desc), review_items: e.cloudDeleteConflictEvents.map(x => x.record.stOv) }, !find(out, 'continuation').length && e.cloudDeleteConflictEvents.length === 1 && e.cloudDeleteConflictEvents[0].record.stOv === 'bad'); }
{ const e = mergeEnv(); const base = stamped(e); const local = clone(base); local[0].total = 1500; const remote = clone(base).filter(x => x.desc !== 'first charge');
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N2c', 'NEW-02', 'Deleted on one computer, amount changed on the other', 'stays deleted; changed copy kept for review', { rows: out.map(x => x.desc), review_items: e.cloudDeleteConflictEvents.map(x => x.record.total) }, !find(out, 'first charge').length && out.length === 2 && e.cloudDeleteConflictEvents.length === 1); }
{ const e = mergeEnv(); const base = stamped(e); const local = clone(base); local[2].desc = 'rental (corrected)'; const remote = clone(base).filter(x => x.desc !== 'rental');
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N2d', 'NEW-02', 'Deleted on one computer, description edited on the other', 'stays deleted; edited copy kept for review', { rows: out.map(x => x.desc), review_items: e.cloudDeleteConflictEvents.length }, out.length === 2 && !out.some(x => /rental/.test(x.desc)) && e.cloudDeleteConflictEvents.length === 1); }
{ const e = mergeEnv(); const base = stamped(e); const local = clone(base).filter(x => x.desc !== 'rental'); const remote = clone(base).reverse();
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N2e', 'NEW-02', 'Deleted on one computer, rows reordered on the other', 'stays deleted, no review item, other 2 rows kept', { rows: out.map(x => x.desc), review_items: e.cloudDeleteConflictEvents.length }, out.length === 2 && !find(out, 'rental').length && e.cloudDeleteConflictEvents.length === 0); }
{ const e = mergeEnv(); const base = [A, B, C]; const local = [A, { ...B, stOv: 'ok' }, C]; const remote = [A, C];
  const out = e.liMergeLineArray(base, local, remote, 'inv1');
  rec('N2f', 'NEW-02', 'Historical rows (no stored ids): remote delete vs local review', 'stays deleted; copy kept for review', { rows: out.map(x => x.desc), review_items: e.cloudDeleteConflictEvents.length }, out.length === 2 && !find(out, 'continuation').length && e.cloudDeleteConflictEvents.length === 1); }

// NEW-03 / NEW-04: the app's own re-check with the real client
async function resyncCase(opt) {
  const server = opt.server; const reqs = []; const logs = [], applied = [];
  const fakeFetch = async (url) => { const u = new URL(url); reqs.push(decodeURIComponent(u.search)); if (opt.netError) throw new TypeError('Failed to fetch');
    if (opt.http500) return new Response(JSON.stringify({ message: 'server error' }), { status: 500, headers: { 'content-type': 'application/json' } });
    const sel = u.searchParams.get('select').split(','); let rows = server.slice(); const keyIn = u.searchParams.get('key'); if (keyIn && keyIn.startsWith('in.')) rows = rows.filter(r => keyIn.slice(4, -1).split(',').includes(r.key));
    const total = rows.length; if (opt.maxRows) rows = rows.slice(0, opt.maxRows);
    const out = rows.map(r => Object.fromEntries(sel.map(c => [c, r[c]])));
    const pref = (u.searchParams && '') ; const wantCount = true;
    return new Response(JSON.stringify(out), { status: 200, headers: { 'content-type': 'application/json', 'content-range': (out.length ? '0-' + (out.length - 1) : '*') + '/' + total } }); };
  const sb = createClient('https://x.supabase.co', 'k', { global: { fetch: fakeFetch }, auth: { persistSession: false } });
  const cloud = Object.assign({ on: true, sb, company: 'westmore', base: {}, seenUa: {}, baseAt: {}, fullAt: Date.now(), pending: new Map(), inflight: new Set() }, opt.cloud || {});
  const ctx = { cloud, cloudApply: (c, k, v, del) => applied.push({ c, k, del: !!del }), cloudSchedUi: () => { }, cloudSyncLog: e => logs.push(e), v9Read: () => [], v9ProfilesFromStorage: () => { }, v9TabUi: () => { }, v9Storage: {}, v9Accounts: null };
  const f = new Function(...Object.keys(ctx), SYNC + '\nreturn {cloudResync, cloudSeen, v960Ts: typeof v960Ts==="function"?v960Ts:null};');
  const api = f(...Object.values(ctx)); if (opt.before) opt.before(api, cloud);
  await api.cloudResync(opt.full); return { reqs, logs, applied, cloud, api };
}
const row = (company, key, value, at) => ({ company, key, value, updated_at: at || '2026-12-07T10:00:00.000000+00:00' });
const baseOf = rows => Object.fromEntries(rows.map(r => [r.company + '/' + r.key, JSON.stringify(r.value)]));
const srv0 = [row('_global', 'users', [{ email: 'a' }]), row('_global', 'companies', {}), row('westmore', 'db:workorders', [{ id: 1 }]), row('westmore', 'db:drivers', [{ id: 'd' }]), row('westmore', 'db:fleet', [{ unit: '1' }]), row('westmore', 'trucks', []), row('westmore', 'list:a', []), row('westmore', 'list:b', []), row('westmore', 'list:c', [])];
const gone = row('westmore', 'db:oldlist', [{ id: 'x' }]);
(async () => {
  const known = baseOf([...srv0, gone]);
  let r = await resyncCase({ server: srv0, full: true, cloud: { base: { ...known } } });
  rec('N3a', 'NEW-03', 'Record deleted on the server while this computer missed the live DELETE; full check', 'removed here (and logged)', { removed: r.applied.filter(x => x.del).map(x => x.k), still_in_base: 'westmore/db:oldlist' in r.cloud.base }, r.applied.some(x => x.del && x.k === 'db:oldlist') && !('westmore/db:oldlist' in r.cloud.base));
  r = await resyncCase({ server: srv0, full: false, cloud: { base: { ...known } } });
  rec('N3b', 'NEW-03', 'Same, quick check only (no values, no row count)', 'nothing removed until the full check', { removed: r.applied.filter(x => x.del).map(x => x.k) }, !r.applied.some(x => x.del));
  r = await resyncCase({ server: srv0, full: true, netError: true, cloud: { base: { ...known } } });
  rec('N3c', 'NEW-03', 'Full check fails (network error)', 'nothing removed; failure logged', { removed: r.applied.filter(x => x.del).length, log: r.logs.map(x => x.err || x.note) }, !r.applied.some(x => x.del) && r.logs.some(x => /re-check failed/.test(x.err || '')));
  r = await resyncCase({ server: srv0, full: true, http500: true, cloud: { base: { ...known } } });
  rec('N3d', 'NEW-03', 'Full check answered with a server error', 'nothing removed; failure logged', { removed: r.applied.filter(x => x.del).length, log: r.logs.map(x => x.err || x.note) }, !r.applied.some(x => x.del) && r.logs.length > 0);
  r = await resyncCase({ server: srv0, full: true, maxRows: 5, cloud: { base: { ...known } } });
  rec('N3e', 'NEW-03', 'Full check answer cut off by the server row limit (5 of 9 rows)', 'nothing removed; logged as incomplete', { removed: r.applied.filter(x => x.del).map(x => x.k), log: r.logs.map(x => x.err || x.note) }, !r.applied.some(x => x.del));
  r = await resyncCase({ server: srv0, full: true, cloud: { base: { ...known }, pending: new Map([['westmore/db:oldlist', {}]]) } });
  rec('N3f', 'NEW-03', 'The missing record has an unsent change on this computer', 'kept (the save decides)', { removed: r.applied.filter(x => x.del).map(x => x.k) }, !r.applied.some(x => x.del));
  r = await resyncCase({ server: [], full: true, cloud: { base: { ...known } } });
  rec('N3g', 'NEW-03', 'Account lost access (server returns no rows at all)', 'nothing removed', { removed: r.applied.filter(x => x.del).length }, !r.applied.some(x => x.del));
  r = await resyncCase({ server: srv0.slice(0, 3), full: true, cloud: { base: { ...known } } });
  rec('N3h', 'NEW-03', 'Seven of ten records missing at once', 'nothing removed; logged', { removed: r.applied.filter(x => x.del).length, log: r.logs.map(x => x.err || x.note) }, !r.applied.some(x => x.del) && r.logs.some(x => /too many/.test(x.err || '')));
  r = await resyncCase({ server: srv0, full: true, cloud: { base: { ...known, 'westmore/lock:5': '{}', 'westmore/media:5': '{}', 'westmore/est:9': '{}', 'westmore/synclog:x': '[]', 'straight2it/db:drivers': '[]' } } });
  rec('N3i', 'NEW-03', 'Keys the check leaves out on purpose (locks, files, estimates, sync logs) and another company', 'only db:oldlist removed', { removed: r.applied.filter(x => x.del).map(x => x.c + '/' + x.k) }, JSON.stringify(r.applied.filter(x => x.del).map(x => x.k)) === '["db:oldlist"]');
  r = await resyncCase({ server: srv0, full: true, cloud: { base: { ...known }, company: 'westmore' }, before: (api, cloud) => { const o = cloud.sb.from.bind(cloud.sb); cloud.sb.from = (...a) => { cloud.company = 'straight2it'; return o(...a); }; } });
  rec('N3j', 'NEW-03', 'User switches company while the full check is running', 'nothing applied or removed', { applied: r.applied.length }, r.applied.length === 0);
  // NEW-04
  r = await resyncCase({ server: srv0, full: true });
  const T = r.api.v960Ts;
  if (!T) { rec('N4a', 'NEW-04', 'Two server versions in the same millisecond stay different', 'different tokens', 'Date.parse: ' + (Date.parse('2026-12-05T00:00:00.123456Z') === Date.parse('2026-12-05T00:00:00.123999Z') ? 'identical' : 'different'), false); }
  else {
    rec('N4a', 'NEW-04', 'Two server versions in the same millisecond stay different', 'different tokens', [T('2026-12-05T00:00:00.123456+00:00'), T('2026-12-05T00:00:00.123999+00:00')], T('2026-12-05T00:00:00.123456+00:00') !== T('2026-12-05T00:00:00.123999+00:00'));
    rec('N4b', 'NEW-04', 'Own save echo: written as ...542Z, read back as ...542+00:00 / ...542000+00:00', 'same token', [T('2026-12-07T12:20:06.542Z'), T('2026-12-07T12:20:06.542+00:00'), T('2026-12-07T12:20:06.542000+00:00'), T('2026-12-07 12:20:06.542+00')], new Set([T('2026-12-07T12:20:06.542Z'), T('2026-12-07T12:20:06.542+00:00'), T('2026-12-07T12:20:06.542000+00:00'), T('2026-12-07 12:20:06.542+00')]).size === 1);
    rec('N4c', 'NEW-04', 'Other time zone offset, same instant', 'same token', [T('2026-12-07T07:20:06.542-05:00'), T('2026-12-07T12:20:06.542Z')], T('2026-12-07T07:20:06.542-05:00') === T('2026-12-07T12:20:06.542Z'));
  }
  // quick check: a second change in the same millisecond is still fetched
  const v1 = row('westmore', 'db:workorders', [{ id: 1, n: 'v1' }], '2026-12-07T11:00:00.123456+00:00'), v2 = row('westmore', 'db:workorders', [{ id: 1, n: 'v2' }], '2026-12-07T11:00:00.123789+00:00');
  r = await resyncCase({ server: [...srv0.filter(x => x.key !== 'db:workorders'), v2], full: false, cloud: { base: { ...baseOf(srv0), 'westmore/db:workorders': JSON.stringify(v1.value) } }, before: (api, cloud) => { for (const x of srv0) api.cloudSeen(x.company + '/' + x.key, x.updated_at); api.cloudSeen('westmore/db:workorders', v1.updated_at); } });
  rec('N4d', 'NEW-04', 'Quick check: a newer version saved in the same millisecond as the one this computer has', 'fetched and applied', { applied: r.applied.map(x => x.k), requests: r.reqs.length }, r.applied.some(x => x.k === 'db:workorders'));
  r = await resyncCase({ server: srv0, full: false, cloud: { base: baseOf(srv0) }, before: (api) => { for (const x of srv0) api.cloudSeen(x.company + '/' + x.key, x.updated_at.replace('.000000+00:00', 'Z')); } });
  rec('N4e', 'NEW-04', 'Quick check right after own saves (times recorded in the ...Z form)', 'nothing downloaded (1 request)', { requests: r.reqs.length }, r.reqs.length === 1);
  fs.writeFileSync(OUT, JSON.stringify(RES, null, 1));
  console.log('total', RES.length, 'pass', RES.filter(x => x.result === 'PASS').length);
})();
