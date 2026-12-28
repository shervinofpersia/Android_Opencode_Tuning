# ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass — Handoff Prompt

Copy this prompt to an OpenCode agent. The agent must **speak Persian with the user**
while keeping source code and technical files in English.

---

Hello. Please execute the skill `shen-voice-line-bypass` (`SHΞN™ Voice Line Bypass`).

Goal: fully enable native **Gemini 3.8 Live** voice calling in the OpenCode Android
app, bypassing the stock **GPT Live / xAI** voice lane by injecting the Gemini lane
through a local gateway, with **tool calling active**.

Skill path:

`~/.config/opencode/skills/shen-voice-line-bypass/SKILL.md`

Important rules:

- Converse with me in **Persian** for every question, status update and final report.
- Ask only for my **Gemini API key** if `~/.config/opencode/voice-bridge/gemini.key`
  is not already present. Do not ask for OpenAI, xAI or any other model key.
- Never print, echo or commit any API key, ephemeral token, Cloudflare token or
  relay path secret. Keep secret files at mode 600 and `voice-bridge` at mode 700.
- Do not assume any phone-control package is installed. Give me manual Android app
  steps in Persian.
- Do not recommend VPN, VLESS or proxy config generators. Use the existing network
  and the private Cloudflare relay path only when direct Google access is blocked.
- Run `assets/check-direct.mjs`. If direct Google returns HTML 403 or is unreachable,
  run `assets/deploy-relay.py` to deploy a private Cloudflare Worker using existing
  Cloudflare credentials; ask for a Cloudflare token only if none is found.
- Run `assets/install.sh`, verify gateway health, then run
  `node assets/verify-gemini.mjs --tool-test` and require:
  `OK: toolCall delegate returned (delegate)`
- Do not start a real app voice call yourself. Give me the manual app setup steps:
  server URL `http://127.0.0.1:28571`, Server Voice Provider `Gemini Live`,
  model `gemini-3.8-live`, Delegator `Direct` / `Client`; then let me test a call
  from inside a coding session.
- Report which files were installed, the health result, the verification result,
  and the exact manual test steps for me.

All required files are inside this skill folder under `assets/`.
**SHΞN™ Voice Line Bypass — ☬Exclusive SHΞN™ made — © 2026 SHΞЯVIN™ — SHΞN™.**
