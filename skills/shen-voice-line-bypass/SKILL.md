---
name: shen-voice-line-bypass
description: "☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass. Bypasses the default OpenCode Android voice-call lane (GPT Live / xAI) and injects native Gemini 3.8 Live with active tool calling (delegate + end_voice_session). Installs a localhost Server Voice gateway, auto-deploys a private Cloudflare relay only when direct Google access is blocked, and works without any phone-control plugin. Use for Gemini Live voice, OpenCode Server Voice, voice line bypass, tool calling, or repairing the voice gateway. Source is English; converse with the user in Persian."
version: 1.2.0
brand: "SHΞN™"
strategist: "SHΞЯVIN™"
language: English
reply_language: Persian
audience: coding agents (OpenCode) on Termux/Android or Linux
license: "Proprietary — © 2026 SHΞЯVIN™ / SHΞN™. All rights reserved."
tags:
  - SHΞN
  - SHΞN™
  - Voice-Line-Bypass
  - Gemini-3.8-Live
  - Gemini-Live
  - OpenCode-Android
  - Server-Voice
  - Tool-Calling
  - GPT-Live-Bypass
  - xAI-Bypass
  - Local-Gateway
  - Cloudflare-Worker
  - Termux
  - ☬Exclusive-SHΞN™-made
---

> **v1.2.0 (live sync):** gateway/relay assets synced from the author's running `~/.config/opencode/voice-bridge/` (943-line gateway: echo guard, interrupt handling, optional Oh My Access direct tools via `OMA_BIN`, `GEMINI_MODEL`/`GEMINI_VOICE` env overrides). Your own Gemini API key comes from `GEMINI_API_KEY` env or a mode-600 `gemini.key` file you create — never commit or share it. Default model: `gemini-3.8-live`.

<div align="center">

# SHΞN™
## Voice Line Bypass

**Bypass the stock GPT Live / xAI voice lane in OpenCode Android and inject Gemini 3.8 Live with tool calling active.**

**Strategist:** SHΞЯVIN™ · **Brand:** SHΞN™ · **Skill version:** 1.2.0

**☬Exclusive SHΞN™ made**

</div>

> **Reply language:** All source, docs and code here are English for international use.
> When this skill talks to the user, it **must converse in Persian (fa-IR)** by default,
> unless the user writes in another language. Keep Persian replies natural and concise.

## What this skill does

- Installs a transparent local gateway at `127.0.0.1:28571` in front of the existing
  OpenCode server at `127.0.0.1:28570`.
- Injects a native **Gemini Live** Server Voice provider (`gemini-3.8-live`) into the
  OpenCode Android client. OpenCode voice calls leave through this injected Gemini lane
  instead of the stock **GPT Live / xAI** lanes; no OpenAI or xAI key is needed.
- Mints each Gemini ephemeral token with the complete `bidiGenerateContentSetup`
  already inside it: system instructions, voice, transcription and **tool calling
  active** (`delegate` and `end_voice_session`). This is required because the
  constrained Live endpoint ignores setup fields sent only by the WebSocket client.
- Proxies all normal HTTP, SSE and WebSocket traffic untouched to the real OpenCode server.
- Auto-deploys a private Cloudflare Worker relay only when direct Google access is blocked.
- Works **without any phone-control plugin or extra accessibility package**. App steps
  are manual and user-facing; the agent guides the user in Persian.

The Voice Line Bypass architecture:

```text
OpenCode Android app
  ├─ normal HTTP / SSE / WebSocket ─► local gateway 127.0.0.1:28571 ─► OpenCode server 127.0.0.1:28570
  └─ Gemini Live voice WebSocket ───► private Cloudflare Worker relay (optional) ─► Google Gemini Live
```

**Scope:** this is Gemini Live `Direct`/`Client` delegation to the coding session shown
on screen. Multi-session management is a different OpenAI Voice Provider / GPT-Live
feature and is not part of this bypass.

## Brand, tags and ownership

**Brand:** SHΞN™ · **Strategist:** SHΞЯVIN™ · **Mark:** ☬Exclusive SHΞN™ made

**Skill identity:** SHΞN™ Voice Line Bypass (`shen-voice-line-bypass`)

**Keywords / tags:** `SHΞN™`, `SHΞN™ Voice Line Bypass`, `Voice Line Bypass`,
`OpenCode Android`, `Server Voice`, `Gemini 3.8 Live`, `Gemini Live`, `tool calling`,
`delegate`, `end_voice_session`, `GPT Live bypass`, `xAI bypass`, `local gateway`,
`Cloudflare Worker relay`, `Termux`, `international source`.

**Ownership:** Copyright © 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
Keep the brand header and copyright notice in every copied or modified file.
See the repository `LICENSE` for the full proprietary terms.

## Hard rules

1. **Talk to the user in Persian.** Even though the skill, scripts and comments are in
   English, every user-facing explanation, question and status update must be Persian
   (unless the user chooses another language).
2. **Never print, echo, commit or paste** the Gemini key, Cloudflare token, ephemeral
   tokens or the relay path secret. Never put secrets in logs, final messages or archives.
3. **Only ask for the Gemini API key** as a model credential. Do not ask for OpenAI,
   xAI, OpenRouter or other model keys.
4. **Do not require a phone-control plugin.** Do not assume any UI automation package is
   installed; give the user clear manual app steps in Persian.
5. **Do not recommend VPN, VLESS or proxy config generators.** Network/VPN connectivity
   is outside this skill; assume the device has a working connection. If Google is
   blocked, use the private relay path in Step 2 automatically; do not hand out VPN configs.
6. **Never reuse another person's private relay secret or Worker endpoint.** Deploy a
   fresh Worker for this user or reuse this user's own existing `cf-relay.json`.
7. Keep `~/.config/opencode/voice-bridge/` at mode `700`; keep `gemini.key`,
   `cf-relay.json` and `gateway.env` at mode `600`.
8. Do not modify the existing OpenCode server binary, `AGENTS.md`, or unrelated setups.
9. Do not place real app voice calls in the background. Verify the backend with Step 4
   and let the user perform the practical call test in Step 6.
10. Keep the `☬Exclusive SHΞN™ made` header, copyright and trademark notices intact.

## Inputs and preflight

The only model credential to request from the user is a **Gemini API key**.
If `~/.config/opencode/voice-bridge/gemini.key` already exists and is non-empty, reuse it
without asking again.

Check the environment:

```bash
command -v node python3 curl
opencode --version
```

Expected: Node 18+ (22+ recommended), Python 3, curl, and OpenCode v2.x.
The default upstream port is `28570`; the gateway port is `28571` (must be free and
stays bound to `127.0.0.1`). If the user's OpenCode server uses another port, pass it
to the installer as the first argument.

Work from this skill's directory (normally
`~/.config/opencode/skills/shen-voice-line-bypass/`). Its supporting files are under
`assets/`.

## Step 1 — Probe direct Google access

Install the key if needed without printing it, then run:

```bash
node assets/check-direct.mjs
```

- `DIRECT_OK` (exit 0): direct Google access works. Skip the Cloudflare relay.
  If an old `cf-relay.json` exists, test it first; if direct is preferred, move the
  old file to `cf-relay.json.bak-<timestamp>` rather than deleting unrelated files.
- `DIRECT_BLOCKED` (exit 1):
  - If the response is JSON mentioning an invalid API key, report that the Gemini key
    is invalid and ask for a valid one.
  - If the response is an HTML 403 or a connection failure, the network path to Google
    is blocked: deploy the private relay in Step 2.

Do not suggest changing the user's VPN app or generating VPN configs; either the
existing network works or the private Worker relay handles the voice path.

## Step 2 — Deploy the private Cloudflare relay (only if direct is blocked)

The deployer automatically finds a Cloudflare API token from:

1. `CF_API_TOKEN` or `CLOUDFLARE_API_TOKEN` environment variables
2. `~/.config/cloudflare/credentials.env` (`CLOUDFLARE_API_TOKEN` / `CF_API_TOKEN`)
3. `~/.config/terminux/config.json` (`cloudflareToken` / `cloudflare_token`)

Run:

```bash
python3 assets/deploy-relay.py --out "$HOME/.config/opencode/voice-bridge/cf-relay.json"
```

The deployer generates a random Worker name and private path secret, injects the secret
into `assets/cf-gemini-relay.mjs`, uploads the Worker to the user's own Cloudflare
account, enables the `workers.dev` subdomain, and writes `cf-relay.json` (mode 600).
The secret is never printed.

Only if no Cloudflare token is found anywhere: explain to the user in Persian that
direct Google access is blocked and a private relay is needed, then ask for a Cloudflare
API token with **Edit Cloudflare Workers** permission (optionally Account Settings Read,
or pass `--account <ACCOUNT_ID>`). Never ask for a Cloudflare password.

Confirm the relay file exists with safe permissions:

```bash
ls -l "$HOME/.config/opencode/voice-bridge/cf-relay.json"
```

## Step 3 — Install and start the local gateway

From the skill directory:

```bash
bash assets/install.sh
# Optional custom ports:
# bash assets/install.sh <upstream_port> <gateway_port>
```

The installer:

- reads `GEMINI_API_KEY`, an existing `gemini.key`, or prompts silently for the key;
- copies `voice-gateway.js` and `start-gateway.sh` into
  `~/.config/opencode/voice-bridge/`;
- writes `gateway.env` with the ports (mode 600);
- restarts only the gateway from that directory and prints health.

Verify health:

```bash
curl -sS http://127.0.0.1:28571/__voice_gw_health
```

Expected: `"ok":true` and `"gemini_key":true`.

`start-gateway.sh` is idempotent and can be added to the user's startup mechanism if
they want it to survive reboots.

## Step 4 — Backend verification gate

Run:

```bash
node assets/verify-gemini.mjs --tool-test
```

Expected output includes:

```text
mint: ok relay=...
ws: setupComplete
OK: toolCall delegate returned (delegate)
```

This proves the injected token setup carries the tools and that Gemini returns a real
`delegate` tool call. Do not hand off the setup while this gate fails.

Failure handling:

- `HTTP 403` with `<!DOCTYPE` or HTML: direct Google is blocked; go back to Step 2.
- `HTTP 400/403` with a JSON API error: check the Gemini API key and Gemini API access.
- Timeout / WebSocket error: verify the relay URL in `cf-relay.json` and check
  `gateway.log`; never print the secret or token.
- `model completed a turn without calling delegate`: the token setup or tools are wrong;
  make sure the gateway from this skill is running and check `gateway.log` for
  `tools= 2`.

## Step 5 — Guide the user to configure the app (manual, no phone-control plugin)

Explain these steps to the user in Persian. Do not assume any accessibility/UI plugin.

1. Open **OpenCode Android app → Settings → Servers**.
2. Edit the active server profile (or add one) with:
   - Server URL: `http://127.0.0.1:28571` (or the custom gateway port)
   - Username/password: keep the same OpenCode credentials as the existing upstream
     server profile; the gateway validates them against the real server on `:28570`.
3. Open **Voice settings**:
   - Server Voice Provider: **Gemini Live**
   - Model: **gemini-3.8-live**
   - Server: the profile pointing to `http://127.0.0.1:28571`
   - Delegator: **Direct** / **Client** (delegates to the session on screen)
4. Keep the existing OpenCode server running on `127.0.0.1:28570`.
5. Do not expose the gateway outside `127.0.0.1`.

## Step 6 — Practical test with the user

Ask the user in Persian to test — do not start a real voice call yourself:

1. Open a coding session (not the Voice settings screen).
2. Start a voice call from inside that session.
3. Ask a concrete request, for example:
   - «سرویس صوتی روی چه پورتی گوش می‌دهد؟»
   - «روشنایی گوشی را ۵۰ درصد تنظیم کن.»
4. Expected behavior:
   - a short immediate acknowledgment,
   - a `Voice delegation.` entry appears in the session,
   - the session agent's answer is spoken promptly.

Tell the user to start a **new call** after installing or restarting the gateway.

## Troubleshooting

- **App cannot connect:** check
  `curl http://127.0.0.1:28571/__voice_gw_health`; make sure the app server URL ends
  in `:28571`, not `:28570`.
- **`GET /api/experimental/voice/models` returns 401:** the gateway forwards the app's
  Authorization header to `:28570/api/info`; use the same OpenCode credentials.
- **Voice agent says it lacks access:** make sure the gateway from this skill is running;
  the Android app may send no `session` field, so the gateway fallback instructions
  apply. Check `gateway.log` for `tools= 2`.
- **Speaker echo / self-hearing:** acoustic feedback from speaker to microphone; the
  instructions ignore duplicate self-speech, but advise earpiece/headphones or lower
  speaker volume.
- **Delay before the answer:** the prompt sends a short acknowledgment and speaks the
  result immediately; real coding work still takes time in the target session.
- **Google 429 / quota:** rate limits belong to the user's Google Cloud / AI Studio
  project; token consumption is not queryable from the gateway or Worker.
- **OpenCode 429 / 403 Workspace denied:** this is an OpenCode Zen key/workspace limit,
  unrelated to the Gemini voice key.
- **`sessionInstructions= false` in logs:** normal for this Android path; the built-in
  fallback instruction with tools is used.

## Files installed by this skill

Under `~/.config/opencode/voice-bridge/`:

- `voice-gateway.js` — local gateway on `127.0.0.1:28571`
- `start-gateway.sh` — idempotent launcher
- `gateway.env` — port configuration (mode 600)
- `gemini.key` — Gemini API key (mode 600)
- `cf-relay.json` — optional relay config with private path secret (mode 600)
- `gateway.log` / `gateway.out` — logs without secrets

Never include `gemini.key`, `cf-relay.json` or any token in messages or shared archives.

---

<div align="center">

**SHΞN™ Voice Line Bypass** — Gemini 3.8 Live · tool calling active · GPT Live / xAI lane bypassed

**Strategist:** SHΞЯVIN™ · **Brand:** SHΞN™

© 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.

**☬Exclusive SHΞN™ made**

</div>
