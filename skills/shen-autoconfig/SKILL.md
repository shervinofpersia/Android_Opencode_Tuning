---
name: shen-autoconfig
description: Network-aware config maker. Triggered whenever the user says "کانفیگ بساز" / "make config" / "کانفیگ بده" / "یه کانفیگ بده". It scans the live network at that moment (DNS, TCP, TLS, WebSocket upgrade, alternate ports), then builds the VLESS config that actually works from this network right now - host or clean IP, port, ED or normal - from the last shen-vless deployment. Use this skill for Persian "کانفیگ بساز" requests instead of the plain shen-vless deploy skill.
version: 1.0.0
brand: "SHΞN™"
strategist: "SHΞЯVIN™"
language: English
audience: coding agents (opencode) on Termux/Android or any host with python3
license: "Proprietary - © 2026 SHΞЯVIN™ / SHΞN™. All rights reserved."
---

<div align="center">

# SHΞN™
## Smart Autoconfig Skill

**Strategist:** SHΞЯVIN™ · **Brand:** SHΞN™ · **Skill version:** 1.0.0

*"کانفیگ بساز" → live network scan → the config that fits this network right now.*

</div>

---

## 0. When to use this skill

Use it **every time** the user asks for a config in any of these forms (or similar):

- `کانفیگ بساز` / `کانفیگ بده` / `یه کانفیگ بده` / `کانفیگ جدید`
- `make config` / `build a config` / `give me a config`

Do **not** call the deployer for these. This skill is the config maker.
The deployer (`shen-vless`) is only for the first-time setup.

## 1. What it does

1. Reads `~/.shen-vless/state.json` (host, uuid, path of the deployed worker).
2. Probes the user's **current network** right now:
   - TCP baseline (`1.1.1.1:443`),
   - DNS lookup of the worker host (detects blocked/polluted DNS),
   - TCP + TLS handshake + real WebSocket upgrade to the worker
     over the host IPs and a list of clean Cloudflare IPs,
   - latency of each path, and which Cloudflare ports answer `101`.
3. Picks the config that actually works:
   - direct host if the host's DNS path succeeds,
   - otherwise the fastest working clean-IP path,
   - falls back to alternates, plus an `ED` (early-data) variant.
4. Prints the scan result and the ordered `vless://` configs, and saves them to
   `~/.shen-vless/configs.txt` (chmod 600).

## 2. Run it

`probe.py` sits in the **same folder as this SKILL.md** — usually
`~/.config/opencode/skills/shen-autoconfig/` (or `~/.claude/skills/shen-autoconfig/`,
or `~/shen-vless/` if installed from the kit):

```bash
python3 <this-skill-folder>/probe.py
```

Options:

- `--timeout 4` — per-connection timeout in seconds.
- `--json` — machine-readable result.
- `--state <path>` — custom state file.

## 3. How to answer the user

1. Run the command.
2. Give a one-line readout of the scan, e.g.
   "DNS ok / direct path ok" or "DNS blocked, using clean IP `104.18.0.1` (60ms)".
3. Present the **first** config as the main one, then the alternates.
4. Remind: import into `v2rayNG` / `sing-box` / `Clash`; if one fails, try the
   next in the list.
5. If `probe.py` reports **no working path**, explain why:
   - baseline failed → network/connection itself is down,
   - DNS fail / non-Cloudflare answer → DNS blocked or polluted,
   - handshake never succeeds → SNI/domain looks blocked; need a custom domain,
     WARP, or a VPS.
   Do not fabricate a config when the scan says nothing works.

## 4. If `~/.shen-vless/state.json` is missing

Tell the user to deploy once first (the `shen-vless` skill), then re-run:

```bash
python3 <shen-vless skill folder>/deploy.py --token "<CF_API_TOKEN>"
python3 <this-skill-folder>/probe.py
```

## 5. Files

```
shen-autoconfig/       ← this skill folder
  SKILL.md
  probe.py             live scan + adaptive config builder
shen-vless/            ← the deploy skill (worker.js, deploy.py, SKILL.md)
~/.shen-vless/
  state.json           host / uuid / path of the last deployment
  configs.txt          configs from the last scan (chmod 600)
```
