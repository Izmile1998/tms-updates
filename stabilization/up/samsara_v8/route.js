/* PCS: Samsara, one company at a time. Every request names a company. The server - not the app - decides
     1) who may ask for that company: the Master, or an account that belongs to that company;
     2) which key is used: that company's own key and no other. There is no default key and no fallback.
   A company without a key gets "Samsara isn't connected for this company" and no data at all.
   This file is plain JavaScript so the same code runs on the server and in the tests. `d` is what the server gives it:
     d.admin(fn, args)  -> {error, data}   a database function with the server role
     d.user(fn, args)   -> {error, data}   a database function as the signed-in user
     d.userId()         -> id or null      the signed-in user
     d.userKv(co, keys) -> {key: value}    reads kv_store as the signed-in user (preview only)
     d.env(name), d.fetch, d.now(), d.serverKeyOk(k) */
import { handle, tokenFor } from './core.js';
import { trips } from './trips.js';
import { milesPlan, milesRun, milesReplace, milesRestore } from './miles.js';
import { live, keyWorks } from './live.js';

export const NOT_CONNECTED = { ok: false, reason: 'not-connected', why: "Samsara isn't connected for this company" };
const CO = /^[a-z0-9_-]{1,40}$/;
const out = (status, body) => ({ status, body });
const whoOf = (s) => String(s == null ? '' : s).replace(/[^A-Za-z0-9 ._'-]/g, '').trim().slice(0, 40) || 'Master';

/* the key of ONE company. status 'connected': the key saved for it in PCS (database vault).
   status 'server': the key kept for it in the function's own secrets under that company's name (Westmore, from before keys were kept in PCS).
   anything else: no key. */
export async function keyOf(co, d) {
  if (!CO.test(co)) return { key: '', via: '' };
  const r = await d.admin('samsara_key_get', { co }); if (r.error) throw new Error('key');
  const st = r.data && r.data.status;
  if (st === 'connected' && r.data.key) return { key: String(r.data.key), via: 'function' };
  if (st === 'server') { const k = tokenFor(co, d.env); return { key: k, via: k ? 'gateway' : '' }; }
  return { key: '', via: '' };
}
const adminReader = (co, d) => async (keys) => { const r = await d.admin('fuel_auto_miles_read', { co, keys }); if (r.error) throw new Error('kv'); return r.data || {}; };
const applier = (co, d) => async (puts, batch, logrow, marks) => { const r = await d.admin('fuel_auto_miles_apply', { co, puts, batch, logrow, marks }); if (r.error) throw new Error('apply'); return r.data; };
const replacer = (co, d) => async (pairs, batch, logrow) => { const r = await d.admin('fuel_file_miles_replace', { co, pairs, batch, logrow }); if (r.error) throw new Error('replace'); return r.data; };
const restorer = (co, d) => async (batch_id, who, at, reason, logrow) => { const r = await d.admin('fuel_file_miles_restore', { co, batch_id, who, at, reason, logrow }); if (r.error) throw new Error('restore'); return r.data; };
/* a run goes on only while the Master's switch is on; a run that succeeded less than 10 minutes ago is not repeated */
async function gate(co, d, scheduled) {
  const kv = await adminReader(co, d)(['fuel:fmarks']), L = Array.isArray(kv['fuel:fmarks']) ? kv['fuel:fmarks'] : [];
  const mk = (id) => { const x = L.find((e) => e && e.id === id); return x && x.v ? x.v : null; };
  const on = mk('Z|autoMiles'), run = mk('Z|autoRun');
  if (!on || on.on !== true) return { ok: false, reason: 'switched-off', why: 'Automatic Samsara miles are switched off in Fuel settings.' };
  if (!scheduled && run && run.ok === true && run.at && d.now() - Date.parse(run.at) < 600000) return { ok: true, op: 'miles', saved: false, recent: true, trucks: run.trucks || 0, at: run.at };
  return null;
}

/* req = { cronKey, serverKey, body } (body already parsed, or null) */
export async function route(req, d) {
  const b = req.body, co = String((b && b.company) || '').toLowerCase();
  /* 1) the database scheduler (daily 5:00 AM Eastern). A company without its own key is skipped: nothing is asked, nothing is written. */
  if (req.cronKey) {
    const okc = await d.admin('fuel_auto_key_ok', { k: req.cronKey });
    if (okc.error || okc.data !== true) return out(403, { ok: false, reason: 'forbidden' });
    if (!b || b.op !== 'run' || !CO.test(co)) return out(400, { ok: false, reason: 'bad-request', why: 'op' });
    const k = await keyOf(co, d); if (!k.key) return out(200, NOT_CONNECTED);
    const g = await gate(co, d, true); if (g) return out(200, g);
    const r = await milesRun({}, k.key, d.fetch, adminReader(co, d), applier(co, d), d.now(), 'Samsara auto');
    return out(r.status, r.body);
  }
  /* 2) the server-only checking key: three read-only questions, with the key of the company that is named */
  if (req.serverKey) {
    if (!(await d.serverKeyOk(req.serverKey))) return out(403, { ok: false, reason: 'forbidden' });
    if (!b || (b.op !== 'trips' && b.op !== 'odo' && b.op !== 'live') || !CO.test(co)) return out(400, { ok: false, reason: 'bad-request', why: 'op' });
    const k = await keyOf(co, d); if (!k.key) return out(200, NOT_CONNECTED);
    const r = b.op === 'odo' ? await handle({ op: 'odo', at: b.at }, k.key, d.fetch) : b.op === 'live' ? await live(k.key, d.fetch) : await trips(b, k.key, d.fetch);
    return out(r.status, r.body);
  }
  /* 3) a signed-in, active PCS account */
  const uid = await d.userId();
  if (!uid) return out(401, { ok: false, reason: 'sign-in', why: 'Sign in to PCS first.' });
  const a = await d.user('is_active', {});
  if (a.error || a.data !== true) return out(403, { ok: false, reason: 'forbidden', why: 'This account is not active in PCS.' });
  if (!b || typeof b !== 'object') return out(400, { ok: false, reason: 'bad-request', why: 'no request' });
  const m = await d.user('is_master', {}), master = !m.error && m.data === true;
  /* the Master's list of companies and whether each one has a key (never the key itself) */
  if (b.op === 'keys') {
    if (!master) return out(403, { ok: false, reason: 'forbidden', why: 'Only the Master account can manage Samsara keys.' });
    const r = await d.admin('samsara_conn_list', {}); if (r.error) throw new Error('list');
    return out(200, { ok: true, op: 'keys', companies: (Array.isArray(r.data) ? r.data : []).map((x) => ({ company: x.company, connected: x.status === 'connected' || (x.status === 'server' && !!tokenFor(x.company, d.env)), by: x.by || '', at: x.at || '' })) });
  }
  if (!CO.test(co)) return out(400, { ok: false, reason: 'bad-request', why: 'company' });
  /* the company must be the account's own. The server looks this up itself; what the app sends does not matter. */
  if (!master) {
    const acc = await d.admin('samsara_access', { uid, co });
    if (acc.error || !acc.data || acc.data.member !== true) return out(403, { ok: false, reason: 'forbidden', why: 'This account does not belong to that company.' });
  }
  /* saving or removing a company's key: the Master only. The key is checked with Samsara once, then stored in the database vault. */
  if (b.op === 'key-set' || b.op === 'key-clear') {
    if (!master) return out(403, { ok: false, reason: 'forbidden', why: 'Only the Master account can manage Samsara keys.' });
    const known = await d.admin('tms_known_company', { p_company: co });
    if (known.error || known.data !== true) return out(400, { ok: false, reason: 'bad-request', why: 'This company is not in PCS.' });
    if (b.op === 'key-clear') { const r = await d.admin('samsara_key_clear', { co, who: whoOf(b.by) }); if (r.error) throw new Error('clear'); return out(200, { ok: true, op: 'key-clear', company: co, connected: false }); }
    const key = String(b.key == null ? '' : b.key).trim();
    if (key.length < 20 || key.length > 300 || /\s/.test(key)) return out(200, { ok: false, reason: 'bad-key', why: 'That does not look like a Samsara API key.' });
    const w = await keyWorks(key, d.fetch);
    if (w === 'denied') return out(200, { ok: false, reason: 'samsara-denied', why: 'Samsara refused this key. Nothing was saved.' });
    if (w !== 'ok') return out(200, { ok: false, reason: 'samsara-error', why: 'Samsara could not be reached to check the key. Nothing was saved. Try again.' });
    const r = await d.admin('samsara_key_set', { co, k: key, who: whoOf(b.by) }); if (r.error) throw new Error('set');
    return out(200, { ok: true, op: 'key-set', company: co, connected: true });
  }
  const k = await keyOf(co, d);
  if (b.op === 'status') return out(200, { ok: true, op: 'status', company: co, connected: !!k.key, via: k.via, master });
  /* undoing a replacement asks Samsara nothing, so it works without a key */
  if (b.op === 'unreplace') {
    if (!master) return out(403, { ok: false, reason: 'forbidden', why: 'Only the Master account can replace file miles.' });
    const fm = await d.user('fuel_mode', { co });
    if (fm.error || fm.data !== 'edit') return out(403, { ok: false, reason: 'forbidden', why: 'This account may not change Fuel data of this company.' });
    const r = await milesRestore(b, restorer(co, d), d.now(), whoOf(b.by)); return out(r.status, r.body);
  }
  if (!k.key) return out(200, NOT_CONNECTED);
  const token = k.key;
  if (b.op === 'live') { const r = await live(token, d.fetch); return out(r.status, r.body); }
  if (b.op === 'replace') {
    if (!master) return out(403, { ok: false, reason: 'forbidden', why: 'Only the Master account can replace file miles.' });
    const fm = await d.user('fuel_mode', { co });
    if (fm.error || fm.data !== 'edit') return out(403, { ok: false, reason: 'forbidden', why: 'This account may not change Fuel data of this company.' });
    const r = await milesReplace(b, token, d.fetch, adminReader(co, d), replacer(co, d), d.now(), whoOf(b.by)); return out(r.status, r.body);
  }
  if (b.op === 'miles') {
    if (!master) return out(403, { ok: false, reason: 'forbidden', why: 'Only the Master account can fetch miles.' });
    if (b.preview === true) { const p = await milesPlan(b, token, d.fetch, (keys) => d.userKv(co, keys), d.now()); return out(p.status, p.body); }   /* preview: the signed-in user's own permissions */
    const fm = await d.user('fuel_mode', { co });   /* saving: the Master must also be allowed to edit this company's Fuel */
    if (fm.error || fm.data !== 'edit') return out(403, { ok: false, reason: 'forbidden', why: 'This account may not change Fuel data of this company.' });
    const r = await milesRun(b, token, d.fetch, adminReader(co, d), applier(co, d), d.now(), 'Samsara auto (Fetch now)'); return out(r.status, r.body);
  }
  if (b.op === 'run') {   /* Retry from the Fuel window: any account of this company that may see Fuel, only while the Master's switch is on */
    const f = await d.user('fuel_mode', { co });
    if (f.error || (f.data !== 'edit' && f.data !== 'view')) return out(403, { ok: false, reason: 'forbidden', why: 'This account may not see Fuel.' });
    const g = await gate(co, d, false); if (g) return out(200, g);
    const r = await milesRun({}, token, d.fetch, adminReader(co, d), applier(co, d), d.now(), 'Samsara auto (Retry)'); return out(r.status, r.body);
  }
  const r = await handle(b, token, d.fetch);   /* odometers at given moments, state miles of a closed month */
  return out(r.status, r.body);
}
