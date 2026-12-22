/* Samsara live positions for PCS Fleet Map (read-only), for a company that has its own key saved in PCS.
   Three questions to Samsara: the vehicle list, the latest position / engine / fuel, the latest odometers.
   Nothing is written anywhere. The key never leaves the server. */
const API = 'https://api.samsara.com', MI = 1609.344;

async function all(fetchFn, token, path, query) {
  const out = []; let after = '';
  for (let i = 0; i < 20; i++) {
    const q = new URLSearchParams(query); if (after) q.set('after', after);
    const r = await fetchFn(API + path + '?' + q.toString(), { headers: { Authorization: 'Bearer ' + token, Accept: 'application/json' } });
    let j = null; try { j = await r.json(); } catch (_e) { j = null; }
    if (!r.ok) return { err: r.status };
    if (j && Array.isArray(j.data)) out.push(...j.data);
    const p = (j && j.pagination) || {};
    if (!p.hasNextPage || !p.endCursor) break; after = p.endCursor;
  }
  return { data: out };
}
const fail = (s) => ({ status: 200, body: { ok: false, reason: s === 401 || s === 403 ? 'samsara-denied' : s === 429 ? 'busy' : 'samsara-error', why: s === 401 || s === 403 ? 'Samsara refused the key of this company.' : s === 429 ? 'Samsara is busy. Try again in a minute.' : 'Samsara answered ' + s } });

/* does Samsara accept this key? (asked once, before a key is saved) -> 'ok' | 'denied' | 'unknown' */
export async function keyWorks(token, fetchFn) {
  try {
    const r = await fetchFn(API + '/fleet/vehicles?limit=1', { headers: { Authorization: 'Bearer ' + token, Accept: 'application/json' } });
    return r.ok ? 'ok' : (r.status === 401 || r.status === 403) ? 'denied' : 'unknown';
  } catch (_e) { return 'unknown'; }
}

export async function live(token, fetchFn) {
  const v = await all(fetchFn, token, '/fleet/vehicles', { limit: '512' }); if (v.err) return fail(v.err);
  const a = await all(fetchFn, token, '/fleet/vehicles/stats', { types: 'gps,engineStates,fuelPercents' }); if (a.err) return fail(a.err);
  const b = await all(fetchFn, token, '/fleet/vehicles/stats', { types: 'obdOdometerMeters,gpsOdometerMeters' }); if (b.err) return fail(b.err);
  const A = new Map(a.data.map((x) => [String(x.id), x])), B = new Map(b.data.map((x) => [String(x.id), x]));
  const num = (x) => (x == null || !isFinite(Number(x))) ? null : Number(x);
  const vehicles = v.data.map((x) => {
    const id = String(x.id), s = A.get(id) || {}, o = B.get(id) || {}, g = s.gps || null;
    const r = { id, name: String(x.name || ''), vin: String(x.vin || (x.externalIds && x.externalIds['samsara.vin']) || ''), make: String(x.make || ''), model: String(x.model || ''), year: x.year ? String(x.year) : '', plate: String(x.licensePlate || '') };
    if (g && num(g.latitude) != null && num(g.longitude) != null) {
      r.lat = num(g.latitude); r.lng = num(g.longitude); r.speed = Math.round(num(g.speedMilesPerHour) || 0); r.time = g.time || null;
      if (num(g.headingDegrees) != null) r.heading = num(g.headingDegrees);
      if (g.reverseGeo && g.reverseGeo.formattedLocation) r.address = String(g.reverseGeo.formattedLocation);
    }
    if (s.engineState && s.engineState.value) r.engine = String(s.engineState.value);
    if (s.fuelPercent && num(s.fuelPercent.value) != null) r.fuel = num(s.fuelPercent.value);
    const e = o.obdOdometerMeters, p = o.gpsOdometerMeters;
    if (e && num(e.value) != null) { r.miles = Math.round(num(e.value) / MI); r.odomSource = 'engine'; }
    else if (p && num(p.value) != null) { r.miles = Math.round(num(p.value) / MI); r.odomSource = 'gps'; }
    return r;
  });
  return { status: 200, body: { ok: true, op: 'live', vehicles, trailers: [], pollMs: 30000 } };
}
