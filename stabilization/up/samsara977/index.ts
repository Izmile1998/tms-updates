// PCS: Samsara mileage (read-only). Signed-in, active PCS users only. The token stays in the server's secrets.
import { createClient } from "jsr:@supabase/supabase-js@2";
import { handle, tokenFor } from "./core.js";

const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const out = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "no-store" } });

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return out(405, { ok: false, reason: "bad-request" });
  const auth = req.headers.get("Authorization") || "";
  try {
    const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, { global: { headers: { Authorization: auth } }, auth: { persistSession: false } });
    const u = await sb.auth.getUser(auth.replace(/^Bearer\s+/i, ""));
    if (u.error || !u.data?.user) return out(401, { ok: false, reason: "sign-in", why: "Sign in to PCS first." });
    const a = await sb.rpc("is_active");
    if (a.error || a.data !== true) return out(403, { ok: false, reason: "forbidden", why: "This account is not active in PCS." });
    let body: any = null; try { body = await req.json(); } catch (_e) { body = null; }
    const r = await handle(body, tokenFor(body && body.company, (k: string) => Deno.env.get(k) || ""), fetch);
    return out(r.status, r.body);
  } catch (_e) {
    return out(200, { ok: false, reason: "server-error", why: "The mileage service had a problem. Try again." });
  }
});
