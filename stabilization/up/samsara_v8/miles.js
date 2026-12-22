/* Samsara miles per truck and day for PCS Fuel: the plan (what would be saved) and the run (plan + save).
   A day's miles = the truck's odometer at 00:00 US Eastern minus its odometer at the previous 00:00 US Eastern.
   Source per truck and day, in this order: engine odometer, GPS odometer, trips (GPS distance of each trip, split at midnight
   by time). A source is skipped when a reading is missing, when the difference is negative or more than a truck can drive in
   a day, or when it has no reading inside a day on which the truck was driving. The source used is stored on the record (src),
   with the trip miles of the day (tm) so the app can flag a tracker whose odometer and trips disagree.
   Day records have the same identity as an uploaded Truck Mileage file: unit + day, in the weekly lists fuel:mdy<Monday>.
   An automatic record has its own id (MA|unit|day), so it can never collide with a file record (MD|unit|day): when both exist
   the app shows the file one. A day that has a file record is never written by the run.
   This file writes only through the callbacks given to milesRun, milesReplace and milesRestore (atomic database functions).
   milesReplace is the Master's deliberate action "use Samsara's miles instead of my file" for a date range: the file day is
   retired (marked void, kept) and the automatic record takes its place. milesRestore undoes one such action exactly. */
import { trips } from './trips.js';
import { odoAt } from './core.js';

const TZ = 'America/New_York', MI = 1609.344, DAY = 86400000;
const MAXDAY = 1600 * MI;   /* more than a truck can drive in one day: such a jump is an odometer fault, not miles */
const RANK = { engine: 0, gps: 1, trips: 2 };
/* miles of one day from one kind of odometer (k = 'e' engine, 'g' GPS), or null when that source cannot be used for the day */
function fromOdo(a, b, k, dayStart, tripM) {
  if (!a || !b || a[k] == null || b[k] == null) return null;
  const d = b[k] - a[k];
  if (!(d >= 0) || d > MAXDAY) return null;
  if ((b[k + 't'] || 0) < dayStart && tripM > MI) return null;   /* no reading inside a day on which the truck was driving */
  return d;
}
/* odometer and trips disagree: by more than 10% and more than 50 miles (both in miles) */
export const disagree = (odo, trip) => Math.abs(odo - trip) > 50 && Math.abs(odo - trip) > 0.1 * Math.max(odo, 0.1);
export const AUTO = 'Samsara auto';
const r1 = (x) => Math.round(x * 10) / 10;
const isD = (s) => typeof s === 'string' && /^\d{4}-\d\d-\d\d$/.test(s) && !isNaN(Date.parse(s + 'T00:00:00Z'));
const plus = (s, k) => new Date(Date.parse(s + 'T00:00:00Z') + k * DAY).toISOString().slice(0, 10);
const fmt = new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
function et(ms) { const p = {}; for (const x of fmt.formatToParts(new Date(ms))) p[x.type] = x.value; return { date: p.year + '-' + p.month + '-' + p.day, min: Number(p.hour) * 60 + Number(p.minute) }; }
export const etDate = (ms) => et(ms).date;
/* the instant of 00:00 US Eastern on a calendar day (handles daylight saving) */
export function etMidnight(d) { let t = Date.parse(d + 'T05:00:00Z'); for (let i = 0; i < 3; i++) { const e = et(t); if (e.date === d && e.min === 0) break; t -= (e.date === d ? e.min : e.date < d ? e.min - 1440 : e.min + 1440) * 60000; } return t; }
export const monday = (d) => { const t = new Date(d + 'T00:00:00Z'), k = (t.getUTCDay() + 6) % 7; return plus(d, -k); };
export const normUnit = (u) => String(u == null ? '' : u).trim().toUpperCase();
/* unit for a vehicle never seen before: the one number in its name (same rule the file import falls back to) */
export function unitFromName(name) { const raw = String(name || '').trim(), g = [...new Set(raw.match(/\d{3,7}/g) || [])]; if (g.length !== 1) return raw; if (!/[A-Za-z#|()]/.test(raw.replace(g[0], ''))) return raw; return /sub/i.test(raw) ? g[0] + ' Sub' : g[0]; }

const nm = (s) => String(s || '').replace(/\s+/g, ' ').trim();   /* vehicle names are compared with single spaces */
const bad = (why) => ({ status: 400, body: { ok: false, reason: 'bad-request', why } });

/* body {from:'YYYY-MM-DD', to:'YYYY-MM-DD'} (US Eastern days, both included). readKv(keys) -> {key: value}. */
export async function milesPlan(body, token, fetchFn, readKv, nowMs, batchId) {
  if (!isD(body.from) || !isD(body.to) || body.to < body.from) return bad('from/to');
  const today = etDate(nowMs); let to = body.to; if (to >= today) to = plus(today, -1);
  if (to < body.from) return { status: 400, body: { ok: false, reason: 'no-day', why: 'No finished day in that range yet. Days are counted to midnight US Eastern, so the first one can be fetched tomorrow.' } };
  const dates = []; for (let d = body.from; d <= to; d = plus(d, 1)) dates.push(d);
  if (dates.length > 31) return bad('up to 31 days');
  /* trips: start up to two days before the first day, so a trip that crosses the first midnight is not missed */
  const A = etMidnight(body.from) - 2 * DAY, B = etMidnight(plus(to, 1)), lo = etMidnight(body.from);
  const V = new Map(); let calls = 0, open = 0;
  for (let a = A; a < B; a += 10 * DAY) {
    const r = await trips({ from: new Date(a).toISOString(), to: new Date(Math.min(B, a + 10 * DAY)).toISOString() }, token, fetchFn);
    if (r.status !== 200 || !r.body.ok) return r;
    calls += r.body.calls || 0;
    for (const v of r.body.vehicles) { let x = V.get(v.id); if (!x) { x = { id: v.id, name: v.name, T: new Map() }; V.set(v.id, x); } for (const t of v.trips) x.T.set(t[0], t); }
  }
  /* odometers at every 00:00 US Eastern of the range (one more than the days) */
  const cut = dates.map(etMidnight).concat([B]), O = [];
  for (const t of cut) { const r = await odoAt(new Date(t).toISOString(), token, fetchFn); if (r.err) return r.err; O.push(r.map); calls++; }
  /* what is stored now: the weekly lists of the range, and earlier weeks to learn each vehicle's unit */
  const weeks = [...new Set(dates.map(monday))], look = []; for (let i = 1; i <= 8; i++) look.push(plus(weeks[0], -7 * i));
  const kv = await readKv([...look.reverse(), ...weeks].map((w) => 'fuel:mdy' + w).concat(['trucks']));
  const have = new Map(), byName = new Map(), bySid = new Map(), autoById = new Map();
  /* the same truck under another name: a vehicle renamed in Samsara after a file was uploaded must still find its file day.
     A truck is the same when PCS holds its Samsara vehicle ID, or when the one number in the names is the same (a "Sub" unit is its own truck). */
  const TR = Array.isArray(kv.trucks) ? kv.trucks.filter((t) => t && t.truck != null) : [], one = (s) => { const g = [...new Set(String(s || '').match(/\d{3,7}/g) || [])]; return g.length === 1 ? g[0] : ''; };
  const ukey = (s) => { const o = one(s); return o ? o + (/sub/i.test(String(s)) ? ' SUB' : '') : normUnit(s); };
  const truckOf = (unit, sid) => { const t = (sid && TR.find((q) => q.samsaraId && String(q.samsaraId) === String(sid))) || TR.find((q) => ukey(q.truck) === ukey(unit)); return t ? 'T:' + normUnit(t.truck) : ''; };
  const fileBy = new Map();
  for (const w of [...look, ...weeks]) for (const x of (Array.isArray(kv['fuel:mdy' + w]) ? kv['fuel:mdy' + w] : [])) {
    if (!x || !x.day || !x.unitRaw) continue;
    if (x.sid) bySid.set(String(x.sid), x.unitRaw);
    if (x.provider === AUTO && x.id) autoById.set(x.id, x);
    if (x.provider !== AUTO) for (const n of String(x.name || '').split(' + ')) if (nm(n)) byName.set(nm(n), x.unitRaw);
    if (!x.void && x.date >= body.from && x.date <= to) { const k = normUnit(x.unitRaw) + '|' + x.date, o = have.get(k); if (!o || (o.provider === AUTO && x.provider !== AUTO)) have.set(k, x); }   /* a file record counts before an automatic one */
    if (!x.void && x.provider !== AUTO && x.date >= body.from && x.date <= to) for (const k of [truckOf(x.unitRaw, ''), 'U:' + ukey(x.unitRaw), ...String(x.name || '').split(' + ').filter((n) => nm(n)).map((n) => 'U:' + ukey(nm(n)))]) if (k) fileBy.set(k + '|' + x.date, x);
  }
  /* miles per vehicle and day: odometer difference between two midnights; trips (split at midnight) as the last source and as the check */
  const U = new Map(), bySrc = { engine: 0, gps: 0, trips: 0 };
  for (const v of V.values()) {
    const tm = dates.map(() => 0); let n = 0;
    for (const t of v.T.values()) {
      if (t[1] == null || t[2] == null) { if (t[1] == null) open++; continue; }
      if (t[1] <= lo || t[0] >= B) continue; n++;
      if (t[1] <= t[0]) { const k = dates.indexOf(etDate(t[1])); if (k >= 0) tm[k] += t[2]; continue; }
      for (let k = 0; k < dates.length; k++) { const ov = Math.min(t[1], cut[k + 1]) - Math.max(t[0], cut[k]); if (ov > 0) tm[k] += t[2] * ov / (t[1] - t[0]); }
    }
    const mi = [], src = []; let any = 0;
    for (let k = 0; k < dates.length; k++) {
      const a = O[k].get(v.id), b = O[k + 1].get(v.id);
      let d = fromOdo(a, b, 'e', cut[k], tm[k]), sc = 'engine';
      if (d == null) { d = fromOdo(a, b, 'g', cut[k], tm[k]); sc = 'gps'; }
      if (d == null) { d = tm[k]; sc = 'trips'; }
      mi.push(d); src.push(sc); any += d;
    }
    if (!n && any < 0.05 * MI) continue;   /* a vehicle that did not move and had no trip gets no records */
    const name = nm(v.name), unit = bySid.get(v.id) || byName.get(name) || unitFromName(name) || name, key = normUnit(unit);
    if (!key) continue;
    let u = U.get(key); if (!u) { u = { key, unitRaw: unit, sid: v.id, names: [], m: dates.map(() => 0), tm: dates.map(() => 0), src: dates.map(() => 'engine'), known: bySid.has(v.id) ? 'id' : byName.has(name) ? 'name' : 'new' }; U.set(key, u); }
    u.names.push(name); mi.forEach((x, i) => { u.m[i] += x; u.tm[i] += tm[i]; if (RANK[src[i]] > RANK[u.src[i]]) u.src[i] = src[i]; });
  }
  /* the server's own view of "matches a PCS truck" (for the run log; the app's Needs review stays the judge) */
  const known = (u) => TR.some((t) => (t.samsaraId && String(t.samsaraId) === String(u.sid)) || normUnit(t.truck) === u.key || (one(t.truck) && one(t.truck) === one(u.unitRaw)));
  const puts = [], repl = [], notMatched = [], flags = [], fileSum = { old: 0, sam: 0 }, count = { add: 0, change: 0, same: 0, file: 0 }, perDay = dates.map(() => 0); let total = 0, fetched = 0;
  const units = [...U.values()].sort((a, b) => a.key < b.key ? -1 : 1).map((u) => {
    const alias = [truckOf(u.unitRaw, u.sid), 'U:' + ukey(u.unitRaw), ...u.names.map((n) => 'U:' + ukey(n))].filter(Boolean);
    const days = u.m.map((m, i) => {
      const miles = r1(m / MI), tmi = r1(u.tm[i] / MI), sc = u.src[i]; let old = have.get(u.key + '|' + dates[i]);
      if (!old || old.provider === AUTO) { const f = alias.map((k) => fileBy.get(k + '|' + dates[i])).find(Boolean); if (f) old = f; }   /* the same truck has a file day under another name */
      const st = !old ? 'add' : old.provider !== AUTO ? 'file' : (old.miles === miles && old.src === sc) ? 'same' : 'change';
      count[st]++; bySrc[sc]++; fetched += miles; const eff = st === 'file' ? old.miles : miles; perDay[i] += eff; total += eff;
      if (st === 'add' || st === 'change') { const rec = { id: old ? old.id : 'MA|' + u.key + '|' + dates[i], day: 1, date: dates[i], unitRaw: u.unitRaw, sid: u.sid, vehicleId: null, miles, src: sc, tm: tmi, name: u.names.join(' + '), provider: AUTO, batch: batchId || '' };
        if (old) rec.hist = (Array.isArray(old.hist) ? old.hist : []).concat({ miles: old.miles, batch: old.batch || '', batchName: AUTO, by: AUTO, at: old.at || '', provider: AUTO });
        puts.push(rec); }
      /* a file day: what the deliberate "replace file miles" action would write (never used by a run) */
      if (st === 'file') { const id = 'MA|' + u.key + '|' + dates[i], pa = autoById.get(id), rec = { id, day: 1, date: dates[i], unitRaw: u.unitRaw, sid: u.sid, vehicleId: null, miles, src: sc, tm: tmi, name: u.names.join(' + '), provider: AUTO, batch: batchId || '' };
        if (pa) rec.hist = (Array.isArray(pa.hist) ? pa.hist : []).concat({ miles: pa.miles, batch: pa.batch || '', batchName: AUTO, by: AUTO, at: pa.at || '', provider: AUTO });
        repl.push({ retire: old.id, put: rec }); fileSum.old += Number(old.miles) || 0; fileSum.sam += miles; }
      return [miles, st, old ? old.miles : null, sc, tmi];
    });
    /* a tracker whose odometer and trips disagree, for one day or for a Monday-Sunday week (days counted from trips have nothing to compare) */
    { const W = new Map(), bad = [];
      days.forEach((d, i) => { if (d[3] === 'trips') return; if (disagree(d[0], d[4])) bad.push(dates[i]); const w = monday(dates[i]), x = W.get(w) || { odo: 0, trips: 0 }; x.odo += d[0]; x.trips += d[4]; W.set(w, x); });
      for (const [w, x] of W) if (disagree(x.odo, x.trips) || bad.some((d) => monday(d) === w)) flags.push({ unitRaw: u.unitRaw, name: u.names.join(' + '), week: w, odo: r1(x.odo), trips: r1(x.trips), days: bad.filter((d) => monday(d) === w) }); }
    if (TR.length && !known(u)) notMatched.push(u.names.join(' + '));
    return { unitRaw: u.unitRaw, sid: u.sid, name: u.names.join(' + '), known: u.known, days };
  });
  return { status: 200, puts, repl, body: { ok: true, op: 'miles', preview: true, saved: false, source: AUTO, from: body.from, to, dates, at: new Date(nowMs).toISOString(),
    method: 'odometer', trucks: units.length, count, total: r1(total), fetched: r1(fetched), fileMiles: r1(fileSum.old), fileSam: r1(fileSum.sam), bySrc, flags, perDay: perDay.map(r1), tripsOpen: open, calls, notMatched, units } };
}

/* The run: plan, then save through `apply(puts, batch, logrow, marks)` -> {wrote, kept}. Without from/to: the last 7 finished US Eastern days.
   Every run - also a failed one - leaves a log row and the 'Z|autoRun' mark the Fuel window reads. */
export async function milesRun(body, token, fetchFn, readKv, apply, nowMs, by) {
  const at = new Date(nowMs).toISOString(), today = etDate(nowMs), rid = nowMs.toString(36) + Math.random().toString(36).slice(2, 8), bid = 'A' + rid;
  const from = isD(body.from) ? body.from : plus(today, -7), to = isD(body.to) ? body.to : plus(today, -1), who = by || AUTO;
  const failed = async (why, reason) => {
    try { await apply([], null, { id: 'L' + rid, action: 'automatic Samsara miles failed', why, from, to, by: who, at }, [{ id: 'Z|autoRun', v: { at, ok: false, why } }]); } catch (_e) { /* the answer below still tells the caller */ }
    return { status: 200, body: { ok: false, reason: reason || 'samsara-error', why } };
  };
  let p; try { p = await milesPlan({ from, to }, token, fetchFn, readKv, nowMs, bid); } catch (e) { return failed('The stored miles could not be read.', 'server-error'); }
  if (p.status !== 200 || !p.body.ok) { if (p.status === 400) return p; return failed(String((p.body && p.body.why) || 'Samsara was not reached.'), p.body && p.body.reason); }
  const b = p.body, puts = p.puts, added = puts.filter((x) => !x.hist).length;
  const batch = puts.length ? { id: bid, name: AUTO, size: 0, sha256: '', blob: null, source: AUTO, kind: 'miles', mapping: null, range: { start: b.from, end: b.to },
    counts: { new: puts.length, trucks: b.trucks, added, updated: puts.length - added, same: b.count.same, unmatched: b.notMatched.length }, totals: { miles: b.total }, warn: [], review: [], by: who, at } : null;
  const logrow = { id: 'L' + rid, action: 'automatic Samsara miles', batch: batch ? bid : '', from: b.from, to: b.to, trucks: b.trucks, days: b.dates.length, added, updated: puts.length - added, same: b.count.same, keptFromFile: b.count.file, total: b.total, method: 'odometer', bySrc: b.bySrc, flagged: b.flags.length, notMatched: b.notMatched.slice(0, 50), by: who, at };
  let res; try { res = await apply(puts, batch, logrow, [{ id: 'Z|autoRun', v: { at, ok: true, trucks: b.trucks, days: b.dates.length, changed: puts.length, unmatched: b.notMatched.length, flagged: b.flags.length, through: b.to } }]); }
  catch (e) { return failed('The miles could not be saved.', 'server-error'); }
  return { status: 200, body: { ok: true, op: 'miles', preview: false, saved: true, source: AUTO, from: b.from, to: b.to, at, trucks: b.trucks, days: b.dates.length, changed: Number((res && res.wrote) || 0), kept: b.count.file + Number((res && res.kept) || 0), same: b.count.same, total: b.total, bySrc: b.bySrc, flags: b.flags, notMatched: b.notMatched } };
}

/* The deliberate action: for a chosen range, every file day Samsara has a figure for is retired and the Samsara record takes its
   place; days without any record are added. One atomic database function does the
   write: `replace(pairs, batch, logrow)` -> {replaced, wrote, skipped, fileMiles, samsaraMiles}. */
export async function milesReplace(body, token, fetchFn, readKv, replace, nowMs, by) {
  const at = new Date(nowMs).toISOString(), rid = nowMs.toString(36) + Math.random().toString(36).slice(2, 8), bid = 'A' + rid, who = by || 'Master';
  if (!isD(body.from) || !isD(body.to)) return bad('from/to');
  let p; try { p = await milesPlan({ from: body.from, to: body.to }, token, fetchFn, readKv, nowMs, bid); } catch (e) { return { status: 200, body: { ok: false, reason: 'server-error', why: 'The stored miles could not be read.' } }; }
  if (p.status !== 200 || !p.body.ok) return p;
  const b = p.body;
  if (!p.repl.length) return { status: 200, body: { ok: false, reason: 'nothing', why: 'No day in that range came from a file, so there is nothing to replace.' } };
  const before = b.total, after = r1(b.total - b.fileMiles + b.fileSam);
  const pairs = p.repl.concat(p.puts.filter((x) => !x.hist).map((x) => ({ retire: null, put: x })));   /* days with no record are added; an automatic day that exists is left to the daily run */
  const batch = { id: bid, name: 'Samsara miles in place of file miles', size: 0, sha256: '', blob: null, source: AUTO, kind: 'miles', replace: true, mapping: null, range: { start: b.from, end: b.to },
    counts: { new: pairs.length, trucks: b.trucks, replaced: p.repl.length, unmatched: b.notMatched.length }, totals: { miles: after, before }, warn: [], review: [], by: who, at };
  const logrow = { id: 'L' + rid, action: 'file miles replaced with Samsara miles', batch: bid, from: b.from, to: b.to, trucks: b.trucks, days: b.dates.length, oldTotal: before, newTotal: after, method: 'odometer', bySrc: b.bySrc, flagged: b.flags.length, notMatched: b.notMatched.slice(0, 50), by: who, at };
  let res; try { res = await replace(pairs, batch, logrow); } catch (e) { return { status: 200, body: { ok: false, reason: 'server-error', why: 'The miles could not be saved. Nothing was changed.' } }; }
  return { status: 200, body: { ok: true, op: 'replace', saved: true, batch: bid, from: b.from, to: b.to, at, trucks: b.trucks, days: b.dates.length, replaced: Number((res && res.replaced) || 0), wrote: Number((res && res.wrote) || 0), skipped: Number((res && res.skipped) || 0),
    oldTotal: before, newTotal: after, fileMiles: Number((res && res.fileMiles) || 0), samsaraMiles: Number((res && res.samsaraMiles) || 0), flags: b.flags, notMatched: b.notMatched } };
}
/* Undo of one such action: the retired file days come back exactly as they were and the records that took their place are retired.
   No call to Samsara. `restore(batchId, by, at, reason, logrow)` -> {restored, fileMiles, samsaraMiles} or {restored: 0, why}. */
export async function milesRestore(body, restore, nowMs, by) {
  const id = String(body.batch || ''); if (!/^A[a-z0-9]{6,40}$/.test(id)) return bad('batch');
  const at = new Date(nowMs).toISOString(), rid = nowMs.toString(36) + Math.random().toString(36).slice(2, 8), who = by || 'Master', reason = String(body.reason || 'Undo').slice(0, 200);
  let res; try { res = await restore(id, who, at, reason, { id: 'L' + rid, action: 'file miles brought back (undo)', batch: id, reason, by: who, at }); }
  catch (e) { return { status: 200, body: { ok: false, reason: 'server-error', why: 'The undo could not be saved. Nothing was changed.' } }; }
  if (!res || !res.ok) return { status: 200, body: { ok: false, reason: 'nothing', why: String((res && res.why) || 'This replacement was not found or is already undone.') } };
  return { status: 200, body: { ok: true, op: 'unreplace', batch: id, at, restored: Number(res.restored || 0), fileMiles: Number(res.fileMiles || 0), samsaraMiles: Number(res.samsaraMiles || 0), superseded: Number(res.superseded || 0) } };
}
