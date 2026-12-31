// Private Gemini Live relay for OpenCode voice gateway.
// Only paths under /<relay-secret>/ are proxied; everything else is 404.
const GOOGLE = "generativelanguage.googleapis.com";
const SECRET = "5b0b39a474f2e2590223aeac7f8b40e3";

export default {
  async fetch(request) {
    const u = new URL(request.url);
    const prefix = "/" + SECRET + "/";
    if (!u.pathname.startsWith(prefix)) return new Response("Not found", { status: 404 });
    const rest = u.pathname.slice(prefix.length);
    if (!rest) return new Response("Not found", { status: 404 });
    // Only expose the Gemini auth_tokens endpoint and the BidiGenerateContent WebSocket.
    const allowed = rest === "v1alpha/auth_tokens" ||
      rest === "ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained" ||
      rest === "ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent";
    if (!allowed) return new Response("Not found", { status: 404 });
    const target = new URL("https://" + GOOGLE + "/" + rest + u.search);
    target.searchParams.delete("relay");
    const upgrade = (request.headers.get("Upgrade") || "").toLowerCase().includes("websocket");
    const headers = new Headers();
    if (upgrade) {
      for (const [k, v] of request.headers) {
        const lk = k.toLowerCase();
        if (["host", "cf-connecting-ip", "cf-ray", "cf-visitor", "x-forwarded-proto", "x-forwarded-for", "origin"].includes(lk)) continue;
        headers.set(k, v);
      }
      headers.set("Upgrade", "websocket");
      const resp = await fetch(target.toString(), { method: "GET", headers });
      const upstream = resp.webSocket;
      if (!upstream) return new Response("Upstream websocket unavailable", { status: 502 });
      const pair = new WebSocketPair();
      const [client, server] = Object.values(pair);
      server.accept();
      upstream.accept();
      server.addEventListener("message", (event) => {
        try { upstream.send(event.data); } catch (_) {}
      });
      upstream.addEventListener("message", (event) => {
        try { server.send(event.data); } catch (_) {}
      });
      server.addEventListener("close", () => { try { upstream.close(); } catch (_) {} });
      upstream.addEventListener("close", (event) => { try { server.close(event.code, event.reason); } catch (_) {} });
      server.addEventListener("error", () => { try { upstream.close(); } catch (_) {} });
      upstream.addEventListener("error", () => { try { server.close(1011, "upstream error"); } catch (_) {} });
      return new Response(null, { status: 101, webSocket: client });
    }
    for (const [k, v] of request.headers) {
      const lk = k.toLowerCase();
      if (["host", "cf-connecting-ip", "cf-ray", "cf-visitor", "x-forwarded-proto", "x-forwarded-for", "origin", "content-length"].includes(lk)) continue;
      headers.set(k, v);
    }
    const resp = await fetch(target.toString(), {
      method: request.method,
      headers,
      body: request.method === "GET" || request.method === "HEAD" ? undefined : await request.arrayBuffer(),
    });
    const out = new Response(resp.body, resp);
    out.headers.set("cache-control", "no-store");
    return out;
  }
};
