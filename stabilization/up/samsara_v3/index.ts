// PCS: Samsara mileage (read-only). Signed-in, active PCS users only. The token stays in the server's secrets.
import { createClient } from "jsr:@supabase/supabase-js@2";
import { handle, tokenFor } from "./core.js";
import { trips } from "./trips.js";
import { milesPlan } from "./miles.js";

const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const out = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "no-store" } });

/* Server-only caller for the read-only "trips" question. Only the SHA-256 of the key is kept here. */
const SERVER_KEY_SHA256 = "659f7c8444463d1da75d1934208775ccfbd2f7ac558d78f223693a6d376d69fc";
async function serverKeyOk(k: string) {
  if (!k || k.length < 40 || k.length > 200) return false;
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(k));
  const h = Array.from(new Uint8Array(d)).map((b) => b.toString(16).padStart(2, "0")).join("");
  let x = 0; for (let i = 0; i < h.length; i++) x |= h.charCodeAt(i) ^ SERVER_KEY_SHA256.charCodeAt(i);
  return x === 0;
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return out(405, { ok: false, reason: "bad-request" });
  const auth = req.headers.get("Authorization") || "";
  try {
    const sk = req.headers.get("x-pcs-server-key") || "";
    if (sk) {
      if (!(await serverKeyOk(sk))) return out(403, { ok: false, reason: "forbidden" });
      let b: any = null; try { b = await req.json(); } catch (_e) { b = null; }
      if (!b || b.op !== "trips") return out(400, { ok: false, reason: "bad-request", why: "op" });
      const r = await trips(b, tokenFor(b.company, (k: string) => Deno.env.get(k) || ""), fetch);
      return out(r.status, r.body);
    }
    const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } }, auth: { persistSession: false } });
    const u = await sb.auth.getUser(auth.replace(/^Bearer\s+/i, ""));
    if (u.error || !u.data?.user) return out(401, { ok: false, reason: "sign-in", why: "Sign in to PCS first." });
    const a = await sb.rpc("is_active");
    if (a.error || a.data !== true) return out(403, { ok: false, reason: "forbidden", why: "This account is not active in PCS." });
    let body: any = null; try { body = await req.json(); } catch (_e) { body = null; }
    /* Fuel: miles per truck and day from Samsara. This version only PREVIEWS: it reads Samsara and the stored day records and writes nothing. */
    if (body && (body.op === "miles" || body.op === "run")) {
      if (body.op === "run" || body.preview !== true) return out(200, { ok: false, reason: "saving-off", why: "Saving miles from Samsara is not switched on at the server yet. Preview works." });
      const m = await sb.rpc("is_master");
      if (m.error || m.data !== true) return out(403, { ok: false, reason: "forbidden", why: "Only the Master account can fetch miles." });
      const co = String(body.company || "").toLowerCase();
      const readKv = async (keys: string[]) => {
        const q = await sb.from("kv_store").select("key,value").eq("company", co).in("key", keys);
        if (q.error) throw new Error("kv");
        const o: Record<string, unknown> = {}; for (const x of (q.data || [])) o[x.key] = x.value; return o;
      };
      const p = await milesPlan(body, tokenFor(co, (k: string) => Deno.env.get(k) || ""), fetch, readKv, Date.now());
      return out(p.status, p.body);
    }
    const r = await handle(body, tokenFor(body && body.company, (k: string) => Deno.env.get(k) || ""), fetch);
    return out(r.status, r.body);
  } catch (_e) {
    return out(200, { ok: false, reason: "server-error", why: "The mileage service had a problem. Try again." });
  }
});
