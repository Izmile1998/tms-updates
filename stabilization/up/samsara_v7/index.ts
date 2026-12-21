// PCS: Samsara mileage. Reads Samsara; saves only Fuel day miles, through one database function. The token stays in the server's secrets.
import { createClient } from "jsr:@supabase/supabase-js@2";
import { handle, tokenFor } from "./core.js";
import { trips } from "./trips.js";
import { milesPlan, milesRun, milesReplace, milesRestore } from "./miles.js";

const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const out = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "no-store" } });

/* Server-only caller for the two read-only questions "trips" and "odo" (odometers at given moments). Only the SHA-256 of the key is kept here. */
const SERVER_KEY_SHA256 = "659f7c8444463d1da75d1934208775ccfbd2f7ac558d78f223693a6d376d69fc";
async function serverKeyOk(k: string) {
  if (!k || k.length < 40 || k.length > 200) return false;
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(k));
  const h = Array.from(new Uint8Array(d)).map((b) => b.toString(16).padStart(2, "0")).join("");
  let x = 0; for (let i = 0; i < h.length; i++) x |= h.charCodeAt(i) ^ SERVER_KEY_SHA256.charCodeAt(i);
  return x === 0;
}

/* The service role is used only for saving, and only to call five database functions (it never touches a table directly):
   fuel_auto_key_ok (is this the scheduler's key), fuel_auto_miles_read (Fuel day lists, two Fuel marks, unit + Samsara ID of the trucks),
   fuel_auto_miles_apply (save automatic day records, one history row, one log row, the two status marks),
   fuel_file_miles_replace / fuel_file_miles_restore (the Master's "replace file miles" action and its undo: Fuel day lists, one history row, one log row). */
const admin = () => createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const adminReader = (co: string) => async (keys: string[]) => {
  const r = await admin().rpc("fuel_auto_miles_read", { co, keys });
  if (r.error) throw new Error("kv"); return (r.data || {}) as Record<string, unknown>;
};
/* preview only: reads with the signed-in user's own client and permissions */
const kvReader = (c: any, co: string) => async (keys: string[]) => {
  const q = await c.from("kv_store").select("key,value").eq("company", co).in("key", keys);
  if (q.error) throw new Error("kv");
  const o: Record<string, unknown> = {}; for (const x of (q.data || [])) o[x.key] = x.value; return o;
};
const applier = (co: string) => async (puts: unknown[], batch: unknown, logrow: unknown, marks: unknown[]) => {
  const r = await admin().rpc("fuel_auto_miles_apply", { co, puts, batch, logrow, marks });
  if (r.error) throw new Error("apply"); return r.data;
};
const replacer = (co: string) => async (pairs: unknown[], batch: unknown, logrow: unknown) => {
  const r = await admin().rpc("fuel_file_miles_replace", { co, pairs, batch, logrow });
  if (r.error) throw new Error("replace"); return r.data;
};
const restorer = (co: string) => async (batch_id: string, who: string, at: string, reason: string, logrow: unknown) => {
  const r = await admin().rpc("fuel_file_miles_restore", { co, batch_id, who, at, reason, logrow });
  if (r.error) throw new Error("restore"); return r.data;
};
const whoOf = (s: unknown) => String(s == null ? "" : s).replace(/[^A-Za-z0-9 ._'-]/g, "").trim().slice(0, 40) || "Master";
/* a run goes on only while the Master's switch is on; a run that succeeded less than 10 minutes ago is not repeated */
async function gate(co: string, scheduled = false) {
  const kv = await adminReader(co)(["fuel:fmarks"]), L = Array.isArray(kv["fuel:fmarks"]) ? (kv["fuel:fmarks"] as any[]) : [];
  const mk = (id: string) => { const x = L.find((e) => e && e.id === id); return x && x.v ? x.v : null; };
  const on = mk("Z|autoMiles"), run = mk("Z|autoRun");
  if (!on || on.on !== true) return { ok: false, reason: "switched-off", why: "Automatic Samsara miles are switched off in Fuel settings." };
  if (!scheduled && run && run.ok === true && run.at && Date.now() - Date.parse(run.at) < 600000) return { ok: true, op: "miles", saved: false, recent: true, trucks: run.trucks || 0, at: run.at };
  return null;
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return out(405, { ok: false, reason: "bad-request" });
  const auth = req.headers.get("Authorization") || "";
  try {
    const sk = req.headers.get("x-pcs-server-key") || "";
    /* the database scheduler (daily 5:00 AM Eastern): its key lives in the database vault and is checked by the database */
    const ck = req.headers.get("x-pcs-cron-key") || "";
    if (ck) {
      const okc = await admin().rpc("fuel_auto_key_ok", { k: ck });
      if (okc.error || okc.data !== true) return out(403, { ok: false, reason: "forbidden" });
      let b: any = null; try { b = await req.json(); } catch (_e) { b = null; }
      const co = String((b && b.company) || "").toLowerCase();
      if (!b || b.op !== "run" || !/^[a-z0-9_-]{1,40}$/.test(co)) return out(400, { ok: false, reason: "bad-request", why: "op" });
      const g = await gate(co, true); if (g) return out(200, g);
      const r = await milesRun({}, tokenFor(co, (k: string) => Deno.env.get(k) || ""), fetch, adminReader(co), applier(co), Date.now(), "Samsara auto");
      return out(r.status, r.body);
    }
    if (sk) {
      if (!(await serverKeyOk(sk))) return out(403, { ok: false, reason: "forbidden" });
      let b: any = null; try { b = await req.json(); } catch (_e) { b = null; }
      if (!b || (b.op !== "trips" && b.op !== "odo")) return out(400, { ok: false, reason: "bad-request", why: "op" });
      const tk = tokenFor(b.company, (k: string) => Deno.env.get(k) || "");
      const r = b.op === "odo" ? await handle({ op: "odo", at: b.at }, tk, fetch) : await trips(b, tk, fetch);
      return out(r.status, r.body);
    }
    const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } }, auth: { persistSession: false } });
    const u = await sb.auth.getUser(auth.replace(/^Bearer\s+/i, ""));
    if (u.error || !u.data?.user) return out(401, { ok: false, reason: "sign-in", why: "Sign in to PCS first." });
    const a = await sb.rpc("is_active");
    if (a.error || a.data !== true) return out(403, { ok: false, reason: "forbidden", why: "This account is not active in PCS." });
    let body: any = null; try { body = await req.json(); } catch (_e) { body = null; }
    /* Fuel: miles per truck and day from Samsara. Preview (Master) reads only. Saving goes through one database function,
       public.fuel_auto_miles_apply, which merges day records by id and never replaces a day that came from an uploaded file. */
    if (body && (body.op === "miles" || body.op === "run" || body.op === "replace" || body.op === "unreplace")) {
      const co = String(body.company || "").toLowerCase();
      if (!/^[a-z0-9_-]{1,40}$/.test(co)) return out(400, { ok: false, reason: "bad-request", why: "company" });
      const token = tokenFor(co, (k: string) => Deno.env.get(k) || "");
      const m = await sb.rpc("is_master"), master = !m.error && m.data === true;
      /* "Replace file miles" and its undo: the Master only, and only with edit rights on this company's Fuel */
      if (body.op === "replace" || body.op === "unreplace") {
        if (!master) return out(403, { ok: false, reason: "forbidden", why: "Only the Master account can replace file miles." });
        const fm = await sb.rpc("fuel_mode", { co });
        if (fm.error || fm.data !== "edit") return out(403, { ok: false, reason: "forbidden", why: "This account may not change Fuel data of this company." });
        const r = body.op === "replace" ? await milesReplace(body, token, fetch, adminReader(co), replacer(co), Date.now(), whoOf(body.by))
          : await milesRestore(body, restorer(co), Date.now(), whoOf(body.by));
        return out(r.status, r.body);
      }
      if (body.op === "miles") {
        if (!master) return out(403, { ok: false, reason: "forbidden", why: "Only the Master account can fetch miles." });
        if (body.preview === true) { const p = await milesPlan(body, token, fetch, kvReader(sb, co), Date.now()); return out(p.status, p.body); }   /* preview: the signed-in user's own permissions */
        const fm = await sb.rpc("fuel_mode", { co });   /* saving: the Master must also be allowed to edit this company's Fuel */
        if (fm.error || fm.data !== "edit") return out(403, { ok: false, reason: "forbidden", why: "This account may not change Fuel data of this company." });
        const r = await milesRun(body, token, fetch, adminReader(co), applier(co), Date.now(), "Samsara auto (Fetch now)");
        return out(r.status, r.body);
      }
      /* op "run" = Retry from the Fuel window: any account that may see Fuel, only while the Master's switch is on */
      const f = await sb.rpc("fuel_mode", { co });
      if (f.error || (f.data !== "edit" && f.data !== "view")) return out(403, { ok: false, reason: "forbidden", why: "This account may not see Fuel." });
      const g = await gate(co); if (g) return out(200, g);
      const r = await milesRun({}, token, fetch, adminReader(co), applier(co), Date.now(), "Samsara auto (Retry)");
      return out(r.status, r.body);
    }
    const r = await handle(body, tokenFor(body && body.company, (k: string) => Deno.env.get(k) || ""), fetch);
    return out(r.status, r.body);
  } catch (_e) {
    return out(200, { ok: false, reason: "server-error", why: "The mileage service had a problem. Try again." });
  }
});
