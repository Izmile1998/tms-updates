/* Samsara mileage for PCS (read-only). Two questions only:
     op "odo"  - every vehicle's odometer as it was at up to 8 given moments
     op "ifta" - miles per state for one closed calendar month or quarter
   and odoAt(), the same odometer question for the Fuel day miles (miles.js).
   The Samsara token never leaves the server. Nothing is written anywhere. */
const API = 'https://api.samsara.com';
const MI = 1609.344;
const mi = (m) => Math.round((Number(m) / MI) * 10) / 10;
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

async function pages(fetchFn, token, path, query) {
  const out = []; let after = '';
  for (let i = 0; i < 20; i++) {
    const q = new URLSearchParams(query); if (after) q.set('after', after);
    const r = await fetchFn(API + path + '?' + q.toString(), { headers: { Authorization: 'Bearer ' + token, Accept: 'application/json' } });
    let j = null; try { j = await r.json(); } catch (_e) { j = null; }
    if (!r.ok) return { err: { status: r.status, message: String((j && j.message) || '').slice(0, 300) } };
    if (j && Array.isArray(j.data)) out.push(...j.data); else return { data: j && j.data };
    const p = (j && j.pagination) || {};
    if (!p.hasNextPage || !p.endCursor) break; after = p.endCursor;
  }
  return { data: out };
}
const bad = (why) => ({ status: 400, body: { ok: false, reason: 'bad-request', why } });
const fail = (e) => e.status === 401 || e.status === 403
  ? { status: 200, body: { ok: false, reason: 'samsara-denied', why: 'Samsara refused the token (' + e.status + ').' } }
  : e.status === 429 ? { status: 200, body: { ok: false, reason: 'busy', why: 'Samsara is busy. Try again in a minute.' } }
  : { status: 200, body: { ok: false, reason: 'samsara-error', why: 'Samsara answered ' + e.status + (e.message ? ': ' + e.message : '') } };

export async function handle(body, token, fetchFn) {
  if (!body || typeof body !== 'object') return bad('no request');
  if (!token) return { status: 200, body: { ok: false, reason: 'not-configured', why: 'The Samsara token is not set on the server for this company.' } };
  if (body.op === 'odo') {
    const at = Array.isArray(body.at) ? body.at : [];
    if (!at.length || at.length > 8) return bad('1 to 8 moments');
    const now = Date.now(), res = {};
    for (const t of at) {
      const ms = Date.parse(t);
      if (typeof t !== 'string' || isNaN(ms) || ms > now + 60000 || ms < Date.UTC(2015, 0, 1)) return bad('moment');
      const iso = new Date(ms).toISOString();
      const r = await pages(fetchFn, token, '/fleet/vehicles/stats', { time: iso, types: 'obdOdometerMeters,gpsOdometerMeters' });
      if (r.err) return fail(r.err);
      res[t] = (r.data || []).map((v) => {
        const o = v.obdOdometerMeters, g = v.gpsOdometerMeters, x = { id: String(v.id), name: String(v.name || '') };
        const vin = v.externalIds && v.externalIds['samsara.vin']; if (vin) x.vin = String(vin);
        if (o && o.value != null) { x.obd = mi(o.value); x.obdAt = o.time; }
        if (g && g.value != null) { x.gps = mi(g.value); x.gpsAt = g.time; }
        return x;
      }).filter((x) => x.obd != null || x.gps != null);
    }
    return { status: 200, body: { ok: true, op: 'odo', at: res } };
  }
  if (body.op === 'ifta') {
    const y = Number(body.year), m = Number(body.month), qn = Number(body.quarter);
    if (!(y >= 2015 && y <= 2100) || Math.floor(y) !== y) return bad('year');
    const q = { year: String(y) };
    if (m >= 1 && m <= 12 && Math.floor(m) === m) q.month = MONTHS[m - 1];
    else if (qn >= 1 && qn <= 4 && Math.floor(qn) === qn) q.quarter = 'Q' + qn;
    else return bad('month or quarter');
    const r = await pages(fetchFn, token, '/fleet/reports/ifta/vehicle', q);
    if (r.err) {
      if (r.err.status === 400 && /processing|prior to/i.test(r.err.message)) {
        const d = /(\d{4}-\d\d-\d\d)/.exec(r.err.message);
        return { status: 200, body: { ok: false, reason: 'not-ready', before: d ? d[1] : null, why: 'Samsara has not finished the state miles for this period yet.' } };
      }
      return fail(r.err);
    }
    const reps = (r.data && Array.isArray(r.data.vehicleReports)) ? r.data.vehicleReports : (Array.isArray(r.data) ? r.data.flatMap((d) => (d && d.vehicleReports) || []) : []);
    const vehicles = reps.map((v) => {
      const st = {};
      for (const j of (v.jurisdictions || [])) { const k = String(j.jurisdiction || '').toUpperCase().slice(0, 2); if (k) st[k] = Math.round(((st[k] || 0) + Number(j.totalMeters || 0) / MI) * 10) / 10; }
      return { id: String((v.vehicle && v.vehicle.id) || ''), name: String((v.vehicle && v.vehicle.name) || ''), st };
    }).filter((v) => Object.keys(v.st).length);
    return { status: 200, body: { ok: true, op: 'ifta', year: y, month: q.month ? m : null, quarter: q.quarter ? qn : null, vehicles } };
  }
  return bad('op');
}
/* every vehicle's engine and GPS odometer (meters, with the time of the reading) as last read at or before one moment. Read-only. */
export async function odoAt(iso, token, fetchFn) {
  let r = null;
  for (let n = 0; n < 4; n++) {
    r = await pages(fetchFn, token, '/fleet/vehicles/stats', { time: iso, types: 'obdOdometerMeters,gpsOdometerMeters' });
    if (!r.err || r.err.status !== 429 || n === 3) break;
    await new Promise((ok) => setTimeout(ok, 1500 * (n + 1)));
  }
  if (r.err) return { err: fail(r.err) };
  const m = new Map();
  for (const v of (r.data || [])) {
    const o = v.obdOdometerMeters, g = v.gpsOdometerMeters, x = {};
    if (o && o.value != null && isFinite(Number(o.value))) { x.e = Number(o.value); x.et = Date.parse(o.time) || 0; }
    if (g && g.value != null && isFinite(Number(g.value))) { x.g = Number(g.value); x.gt = Date.parse(g.time) || 0; }
    if (x.e != null || x.g != null) m.set(String(v.id), x);
  }
  return { map: m };
}
/* which secret holds the token for a company: SAMSARA_TOKEN_<COMPANY>, and SAMSARA_TOKEN for westmore */
export function tokenFor(company, env) {
  const c = String(company || '').toLowerCase();
  if (!/^[a-z0-9_-]{1,40}$/.test(c)) return '';
  return env('SAMSARA_TOKEN_' + c.toUpperCase().replace(/-/g, '_')) || (c === 'westmore' ? env('SAMSARA_TOKEN') : '') || '';
}
