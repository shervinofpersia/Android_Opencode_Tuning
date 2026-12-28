<div align="center">

# ☬Exclusive SHΞN™ made
# SHΞN™ Voice Line Bypass

**Bypass the stock OpenCode Android voice lane (GPT Live / xAI) and inject Gemini 3.8 Live with tool calling active.**

**Strategist:** SHΞЯVIN™ · **Brand:** SHΞN™ · **Skill id:** `shen-voice-line-bypass` · **Version:** 1.1.0

</div>

## Tags / Keywords

`SHΞN™` · `SHΞN™ Voice Line Bypass` · `Voice Line Bypass` · `OpenCode Android` ·
`Server Voice` · `Gemini 3.8 Live` · `Gemini Live` · `Tool Calling` · `delegate` ·
`end_voice_session` · `GPT Live bypass` · `xAI bypass` · `Local Gateway` ·
`Cloudflare Worker relay` · `Termux` · `International source`

## What it does

SHΞN™ Voice Line Bypass adds a native **Gemini Live** Server Voice lane to the
OpenCode Android client (`ai.opencode.mobilecode`). OpenCode voice calls leave
through this injected Gemini 3.8 Live lane instead of the stock GPT Live / xAI
provider paths; no OpenAI or xAI key is required.

- Local gateway `127.0.0.1:28571` proxies normal HTTP, SSE and WebSocket traffic to
  the existing OpenCode server on `127.0.0.1:28570`.
- Adds the Server Voice model and session endpoints, minting one-use Gemini tokens
  with the complete setup embedded: instructions, voice, transcription and the
  `delegate` + `end_voice_session` tools.
- Tool calling is active; the built-in instructions handle delegation, self-echo
  rejection, immediate acknowledgment and immediate spoken results.
- If direct Google access is blocked, the skill can deploy a private Cloudflare
  Worker relay automatically using existing Cloudflare credentials. It never
  requests a VPN config or a phone-control plugin.
- Source, scripts and documentation are English for international use. The skill
  instructs the agent to **converse with the user in Persian** by default.

## Install

One line from the healthy repository:

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-voice-line-bypass
```

Install options (handled by the repository installer):

```bash
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-voice-line-bypass --claude
curl -fsSL https://raw.githubusercontent.com/shervinofpersia/Android_Opencode_Tuning/main/install.sh | bash -s -- shen-voice-line-bypass --project
```

After installation, start a new OpenCode session and say:

> **«اسکیل SHΞN Voice Line Bypass را اجرا کن و Gemini Live را وصل کن.»**

The agent then asks only for the Gemini API key (unless already stored) and guides
the user in Persian.

## Requirements

- OpenCode v2.x server running on `127.0.0.1:28570` (or pass a custom upstream port).
- Node.js 18+ (22+ recommended), Python 3 and curl.
- Gemini API key (the only model credential needed).
- No phone-control plugin or extra accessibility package is required; app steps are manual.
- No VPN/VLESS config generator is required or recommended by this skill.
- Optional relay: an existing Cloudflare API token in environment /
  `~/.config/cloudflare/credentials.env` / `~/.config/terminux/config.json`; the
  deployer asks only if Google is blocked and no token exists.

## Files

```text
shen-voice-line-bypass/
├── SKILL.md                     # agent instructions (English source, Persian replies)
├── README.md                    # GitHub landing page (not installed)
├── HANDOFF.md                   # ready-to-send handoff prompt
└── assets/
    ├── voice-gateway.js         # local gateway 127.0.0.1:28571
    ├── start-gateway.sh         # idempotent launcher
    ├── install.sh               # key setup + gateway install/restart
    ├── cf-gemini-relay.mjs      # private relay Worker template (secret placeholder)
    ├── deploy-relay.py          # Cloudflare relay deployer (auto-detects credentials)
    ├── check-direct.mjs         # direct Google reachability probe
    └── verify-gemini.mjs        # token + WebSocket + toolCall verification gate
```

## Security

- Secrets are stored only in `~/.config/opencode/voice-bridge/`:
  `gemini.key`, `cf-relay.json`, `gateway.env` (mode 600), directory mode 700.
- The relay template contains only a placeholder; no private secret is committed.
- No keys, tokens or relay secrets are written to logs or printed by scripts.
- Gateway binds to `127.0.0.1` only.

## Ownership

Copyright © 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
Trademarks and brand marks: **SHΞN™**, **SHΞЯVIN™**, **☬Exclusive SHΞN™ made**.
Redistribution, resale or removal of author/brand notices is prohibited.
See the repository [LICENSE](../../LICENSE) for full terms.

<div align="center">

**SHΞN™** · **☬Exclusive SHΞN™ made**

</div>
