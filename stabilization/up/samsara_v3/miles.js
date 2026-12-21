/* Samsara miles per truck and day for PCS Fuel (read-only preview).
   Source: Samsara trips (GPS distance of each finished trip). A trip's whole distance belongs to the
   US Eastern day on which the trip ENDED - the rule that reproduces Samsara's Vehicle Activity report.
   Day records have the same identity as an uploaded Truck Mileage file: unit + day, in the weekly lists fuel:mdy<Monday>.
   This file never writes. */
import { trips } from './trips.js';

const TZ = 'America/New_York', MI = 1609.344, DAY = 86400000;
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
export async function milesPlan(body, token, fetchFn, readKv, nowMs) {
  if (!isD(body.from) || !isD(body.to) || body.to < body.from) return bad('from/to');
  const today = etDate(nowMs); let to = body.to; if (to >= today) to = plus(today, -1);
  if (to < body.from) return bad('only finished days can be fetched');
  const dates = []; for (let d = body.from; d <= to; d = plus(d, 1)) dates.push(d);
  if (dates.length > 31) return bad('up to 31 days');
  /* trips: start up to two days before the first day, so a trip that ends inside the range is not missed */
  const A = etMidnight(body.from) - 2 * DAY, B = etMidnight(plus(to, 1)), lo = etMidnight(body.from);
  const V = new Map(); let calls = 0, open = 0;
  for (let a = A; a < B; a += 10 * DAY) {
    const r = await trips({ from: new Date(a).toISOString(), to: new Date(Math.min(B, a + 10 * DAY)).toISOString() }, token, fetchFn);
    if (r.status !== 200 || !r.body.ok) return r;
    calls += r.body.calls || 0;
    for (const v of r.body.vehicles) { let x = V.get(v.id); if (!x) { x = { id: v.id, name: v.name, T: new Map() }; V.set(v.id, x); } for (const t of v.trips) x.T.set(t[0], t); }
  }
  /* what is stored now: the weekly lists of the range, and earlier weeks to learn each vehicle's unit */
  const weeks = [...new Set(dates.map(monday))], look = []; for (let i = 1; i <= 8; i++) look.push(plus(weeks[0], -7 * i));
  const kv = await readKv([...look.reverse(), ...weeks].map((w) => 'fuel:mdy' + w));
  const have = new Map(), byName = new Map(), bySid = new Map();
  for (const w of [...look, ...weeks]) for (const x of (Array.isArray(kv['fuel:mdy' + w]) ? kv['fuel:mdy' + w] : [])) {
    if (!x || !x.day || !x.unitRaw) continue;
    if (x.sid) bySid.set(String(x.sid), x.unitRaw);
    if (x.provider !== AUTO) for (const n of String(x.name || '').split(' + ')) if (nm(n)) byName.set(nm(n), x.unitRaw);
    if (!x.void && x.date >= body.from && x.date <= to) have.set(normUnit(x.unitRaw) + '|' + x.date, x);
  }
  /* miles per vehicle and day */
  const U = new Map();
  for (const v of V.values()) {
    const mi = dates.map(() => 0); let n = 0;
    for (const t of v.T.values()) { if (t[1] == null || t[2] == null) { if (t[1] == null) open++; continue; } if (t[1] < lo || t[1] >= B) continue; const k = dates.indexOf(etDate(t[1])); if (k < 0) continue; mi[k] += t[2]; n++; }
    if (!n) continue;
    const name = nm(v.name), unit = bySid.get(v.id) || byName.get(name) || unitFromName(name) || name, key = normUnit(unit);
    if (!key) continue;
    let u = U.get(key); if (!u) { u = { key, unitRaw: unit, sid: v.id, names: [], m: dates.map(() => 0), known: bySid.has(v.id) ? 'id' : byName.has(name) ? 'name' : 'new' }; U.set(key, u); }
    u.names.push(name); mi.forEach((x, i) => { u.m[i] += x; });
  }
  const rows = [], count = { add: 0, change: 0, same: 0, file: 0 }, perDay = dates.map(() => 0); let total = 0;
  const units = [...U.values()].sort((a, b) => a.key < b.key ? -1 : 1).map((u) => {
    const days = u.m.map((m, i) => {
      const miles = r1(m / MI), old = have.get(u.key + '|' + dates[i]);
      const st = !old ? 'add' : old.provider !== AUTO ? 'file' : old.miles === miles ? 'same' : 'change';
      count[st]++; const eff = st === 'file' ? old.miles : miles; perDay[i] += eff; total += eff;
      return st === 'add' ? [miles, 'add'] : [miles, st, old.miles];
    });
    return { unitRaw: u.unitRaw, sid: u.sid, name: u.names.join(' + '), known: u.known, days };
  });
  return { status: 200, body: { ok: true, op: 'miles', preview: true, saved: false, source: AUTO, from: body.from, to, dates, at: new Date(nowMs).toISOString(),
    trucks: units.length, count, total: r1(total), perDay: perDay.map(r1), tripsOpen: open, calls, units } };
}
