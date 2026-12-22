// PCS: Samsara mileage and live positions. All decisions are in route.js; this file only connects it to the server.
// A company's Samsara key is read from the database vault (or, for Westmore, from this function's own secret) and never leaves the server.
import { createClient } from "jsr:@supabase/supabase-js@2";
import { route } from "./route.js";

const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const out = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "no-store" } });

/* Server-only caller for read-only checks. Only the SHA-256 of the key is kept here. */
const SERVER_KEY_SHA256 = "659f7c8444463d1da75d1934208775ccfbd2f7ac558d78f223693a6d376d69fc";
async function serverKeyOk(k: string) {
  if (!k || k.length < 40 || k.length > 200) return false;
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(k));
  const h = Array.from(new Uint8Array(d)).map((b) => b.toString(16).padStart(2, "0")).join("");
  let x = 0; for (let i = 0; i < h.length; i++) x |= h.charCodeAt(i) ^ SERVER_KEY_SHA256.charCodeAt(i);
  return x === 0;
}
/* The server role is used only to call database functions (it never touches a table directly). */
const admin = () => createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return out(405, { ok: false, reason: "bad-request" });
  const auth = req.headers.get("Authorization") || "";
  try {
    let body: any = null; try { body = await req.json(); } catch (_e) { body = null; }
    const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } }, auth: { persistSession: false } });
    const r = await route({ cronKey: req.headers.get("x-pcs-cron-key") || "", serverKey: req.headers.get("x-pcs-server-key") || "", body }, {
      admin: async (fn: string, args: Record<string, unknown>) => { const x = await admin().rpc(fn, args); return { error: x.error, data: x.data }; },
      user: async (fn: string, args: Record<string, unknown>) => { const x = await sb.rpc(fn, args); return { error: x.error, data: x.data }; },
      userId: async () => { const u = await sb.auth.getUser(auth.replace(/^Bearer\s+/i, "")); return (u.error || !u.data?.user) ? null : u.data.user.id; },
      userKv: async (co: string, keys: string[]) => {
        const q = await sb.from("kv_store").select("key,value").eq("company", co).in("key", keys);
        if (q.error) throw new Error("kv");
        const o: Record<string, unknown> = {}; for (const x of (q.data || [])) o[x.key] = x.value; return o;
      },
      env: (k: string) => Deno.env.get(k) || "", fetch, now: () => Date.now(), serverKeyOk,
    });
    return out(r.status, r.body);
  } catch (_e) {
    return out(200, { ok: false, reason: "server-error", why: "The mileage service had a problem. Try again." });
  }
});
