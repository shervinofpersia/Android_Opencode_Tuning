---
name: shen-autoconfig
description: Network-aware config maker. Triggered whenever the user says "کانفیگ بساز" / "make config" / "کانفیگ بده" / "یه کانفیگ بده". It scans the live network at that moment (DNS, TCP, TLS, WebSocket upgrade, alternate ports), then builds exactly two domain-based VLESS configs ("SHΞN™-AUTO" and "SHΞN™-AUTO-ED", main + early-data) on the worker hostname from the last shen-vless deployment. No clean-IP variants. Use this skill for Persian "کانفیگ بساز" requests instead of the plain shen-vless deploy skill.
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
**Config policy (always):** make and deliver **only** two configs, both on the
worker hostname — `SHΞN™-AUTO` (main) and `SHΞN™-AUTO-ED` (early-data).
Do **not** generate clean-IP or other IP-based variants. All labels use the
`SHΞN™` brand.

## 1. What it does

1. Reads `~/.shen-vless/state.json` (host, uuid, path of the deployed worker).
2. Probes the network of the machine it runs on right now:
   - TCP baseline (`1.1.1.1:443`),
   - DNS lookup of the worker host (detects blocked/polluted DNS),
   - TCP + TLS handshake + real WebSocket upgrade to the worker over the
     worker hostname's IPs, across **all** Cloudflare ports
     (`443, 2053, 2083, 2087, 2096, 8443`),
   - latency of each port, and which ones answer `101`.
3. Builds the configs:
   - picks the fastest port that returned `101`,
   - **re-probes that exact port twice** — plain path and early-data path
     (`?ed=2048`) — before emitting anything; if either re-probe fails, no
     config is emitted,
   - builds exactly two domain-based configs on that port: `SHΞN™-AUTO` (main)
     and `SHΞN™-AUTO-ED` (early-data),
   - never builds clean-IP variants; if no port works, reports no working path.
4. Prints the scan result and the two ordered `vless://` configs, and saves them
   to `~/.shen-vless/configs.txt` (chmod 600).

**Scope limit — tell the user if it matters:** this probe tests the network of the
machine running it (the operator's phone/host). It cannot see an end subscriber's
ISP. To test a subscriber's network, run `probe.py` on their device or use a
port/SNI-bypass matrix. Never claim a subscriber's connection was tested when it
was not.

## 2. Run it

`probe.py` sits in the **same folder as this SKILL.md** — usually
`~/.config/opencode/skills/shen-autoconfig/` (or `~/.claude/skills/shen-autoconfig/`,
or `~/shen-vless/` if installed from the kit):

```bash
python3 <this-skill-folder>/probe.py
```

Options:

- `--config 'vless://…'` — seed `state.json` from an existing config link (used only
  when `~/.shen-vless/state.json` does not exist yet; see §4).
- `--timeout 4` — per-connection timeout in seconds.
- `--json` — machine-readable result.
- `--state <path>` — custom state file.

## 3. How to answer the user

1. Run the command.
2. Give a one-line readout of the scan, e.g.
   "DNS ok / direct path ok" or "DNS blocked/polluted / no working path".
3. Present exactly the two configs in order: `SHΞN™-AUTO` first, then
   `SHΞN™-AUTO-ED`. Do not add clean-IP variants.
4. Remind: import into `v2rayNG` / `sing-box` / `Clash`; if one fails, try the
   other in the list.
5. If `probe.py` reports **no working path**, explain why:
   - baseline failed → network/connection itself is down,
   - DNS fail / non-Cloudflare answer → DNS blocked or polluted; only
     domain-based configs are generated, so a custom domain is needed,
   - handshake never succeeds → SNI/domain looks blocked; need a custom domain,
     WARP, or a VPS.
   Do not fabricate a config when the scan says nothing works.

## 4. If `~/.shen-vless/state.json` is missing

If the user already has a `vless://` config link (from the operator who
deployed their worker), do **not** ask for a Cloudflare token and do **not**
ask them to put `uuid`/`path` in an install command. Ask them to paste one
existing link once, then run:

```bash
python3 <this-skill-folder>/probe.py --config '<vless://...>'
```

It extracts host / uuid / path, saves `~/.shen-vless/state.json` (chmod 600),
and continues with the normal live scan right away. Later runs need no link.

Only if the user has no worker at all, tell them to deploy once first
(`shen-vless` skill), then re-run:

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
