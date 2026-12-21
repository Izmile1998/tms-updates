/* Samsara trips for PCS (read-only): op "trips" - every vehicle's trips (start, end, GPS distance) in a time range.
   Nothing is written anywhere. No locations are returned. */
const API = 'https://api.samsara.com';

async function get(fetchFn, token, path, query) {
  for (let n = 0; n < 4; n++) {
    const r = await fetchFn(API + path + '?' + new URLSearchParams(query).toString(), { headers: { Authorization: 'Bearer ' + token, Accept: 'application/json' } });
    if (r.status === 429 && n < 3) { await new Promise((ok) => setTimeout(ok, 1200 * (n + 1))); continue; }
    let j = null; try { j = await r.json(); } catch (_e) { j = null; }
    if (!r.ok) return { err: { status: r.status, message: String((j && j.message) || '').slice(0, 300) } };
    return { j };
  }
  return { err: { status: 429, message: '' } };
}
const bad = (why) => ({ status: 400, body: { ok: false, reason: 'bad-request', why } });
const fail = (e, where) => ({ status: 200, body: { ok: false, reason: e.status === 401 || e.status === 403 ? 'samsara-denied' : e.status === 429 ? 'busy' : 'samsara-error', where, why: 'Samsara answered ' + e.status + (e.message ? ': ' + e.message : '') } });

export async function trips(body, token, fetchFn) {
  if (!token) return { status: 200, body: { ok: false, reason: 'not-configured', why: 'The Samsara token is not set on the server for this company.' } };
  const a = Date.parse(body.from), b = Date.parse(body.to);
  if (isNaN(a) || isNaN(b) || b <= a || b - a > 12 * 86400000 || a < Date.UTC(2015, 0, 1)) return bad('from/to (up to 12 days)');
  const src = body.src === 'v1' ? 'v1' : 'stream';
  /* vehicles */
  const veh = []; let after = '';
  for (let i = 0; i < 20; i++) {
    const q = { limit: '512' }; if (after) q.after = after;
    const r = await get(fetchFn, token, '/fleet/vehicles', q); if (r.err) return fail(r.err, 'vehicles');
    for (const v of (r.j.data || [])) veh.push({ id: String(v.id), name: String(v.name || '') });
    const p = r.j.pagination || {}; if (!p.hasNextPage || !p.endCursor) break; after = p.endCursor;
  }
  const by = {}; for (const v of veh) by[v.id] = [];
  let calls = 0;
  if (src === 'stream') {
    for (let i = 0; i < veh.length; i += 50) {
      const ids = veh.slice(i, i + 50).map((v) => v.id).join(','); let cur = '';
      for (let p = 0; p < 200; p++) {
        const q = { startTime: new Date(a).toISOString(), endTime: new Date(b).toISOString(), queryBy: 'tripStartTime', completionStatus: 'all', ids };
        if (cur) q.after = cur;
        const r = await get(fetchFn, token, '/trips/stream', q); calls++; if (r.err) return fail(r.err, 'trips/stream');
        for (const t of (r.j.data || [])) {
          const id = String((t.asset && t.asset.id) || ''); if (!by[id]) by[id] = [];
          by[id].push([Date.parse(t.tripStartTime), t.tripEndTime ? Date.parse(t.tripEndTime) : null, t.finalDistanceMeters == null ? null : Number(t.finalDistanceMeters), t.completionStatus === 'completed' ? 1 : 0]);
        }
        const pg = r.j.pagination || {}; if (!pg.hasNextPage || !pg.endCursor) break; cur = pg.endCursor;
      }
    }
  } else {
    let k = 0, err = null;
    const work = async () => {
      while (k < veh.length && !err) {
        const v = veh[k++];
        const r = await get(fetchFn, token, '/v1/fleet/trips', { vehicleId: v.id, startMs: String(a), endMs: String(b) }); calls++;
        if (r.err) { err = r.err; return; }
        for (const t of ((r.j && r.j.trips) || [])) by[v.id].push([Number(t.startMs), Number(t.endMs), Number(t.distanceMeters || 0), 1, t.startOdometer == null ? null : Number(t.startOdometer), t.endOdometer == null ? null : Number(t.endOdometer)]);
      }
    };
    await Promise.all([work(), work(), work(), work()]);
    if (err) return fail(err, 'v1/fleet/trips');
  }
  return { status: 200, body: { ok: true, op: 'trips', src, from: new Date(a).toISOString(), to: new Date(b).toISOString(), calls, vehicles: veh.map((v) => ({ id: v.id, name: v.name, trips: by[v.id] || [] })) } };
}
