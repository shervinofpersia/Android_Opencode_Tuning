---
name: shen-vless
description: One-token deploy wizard for a VLESS-over-WebSocket Cloudflare Worker. Use when the user gives a Cloudflare API token and asks to "deploy / set up / build a VLESS config" or wants a free VLESS config on Cloudflare Workers. The skill creates the UUID, hidden path and workers.dev subdomain, uploads worker.js, and returns ready vless:// configs for v2rayNG / sing-box / Clash. Only a Cloudflare token is needed.
version: 1.0.0
brand: "SHΞN™"
strategist: "SHΞЯVIN™"
language: English
audience: coding agents (opencode) on Termux/Android or any host with python3
license: "Proprietary - © 2026 SHΞЯVIN™ / SHΞN™. All rights reserved."
---

<div align="center">

# SHΞN™
## VLESS Worker Deploy Skill

**Strategist:** SHΞЯVIN™ · **Brand:** SHΞN™ · **Skill version:** 1.0.0

*One Cloudflare token in, two ready `vless://` configs out.*

</div>

---

## 0. What this does (30-second version)

The agent asks the user for **one thing only**: a Cloudflare API token.
Then it runs `deploy.py`, which:

1. **preflight** — tests *this* network first (TCP baseline to `1.1.1.1:443`,
   DNS + TLS to `api.cloudflare.com`). If the network is down, it stops **before**
   creating anything on Cloudflare.
2. verifies the token,
3. finds the account and the `*.workers.dev` subdomain (creating one if missing),
4. generates a fresh `UUID`, a secret WebSocket path, and a random neutral worker name,
5. injects them into the obfuscated `worker.js` and uploads it as a Worker,
6. enables the `workers.dev` route,
7. writes the deployment info to `~/.shen-vless/state.json`,
8. **post-deploy verification** — waits for the new worker to answer, scans all
   Cloudflare ports (`443, 2053, 2083, 2087, 2096, 8443`) with a real TLS +
   WebSocket upgrade, picks the fastest port that returns `101`, and re-probes
   that exact chosen port before anything is printed,
9. prints exactly two ready `vless://` configs on the worker hostname:
   `SHΞN™-AUTO` (main) and `SHΞN™-AUTO-ED` (early-data), **on the verified port**.

**Verification gate (mandatory):** if preflight or post-deploy verification fails,
`deploy.py` prints the diagnosis and exits non-zero with **no configs delivered**
and `configs.txt` untouched. Never hand the user a config whose probe did not
return `101`. Do not bypass with `--no-verify` unless the user explicitly accepts
untested configs.

The user only needs to copy a config into `v2rayNG` / `sing-box` / `Clash` and connect.

**Config policy (always):** make and deliver **only** these two configs, both on the
worker hostname — `SHΞN™-AUTO` and `SHΞN™-AUTO-ED`. Do **not** generate clean-IP
variants or any extra IP-based configs. This is the user's preferred working format.

## 1. Token (auto-detected — ask only if missing)

**Do not ask for the token if one is already stored.** `deploy.py` auto-detects it in this order:

1. `--token` argument
2. env `CF_API_TOKEN` or `CLOUDFLARE_API_TOKEN`
3. `~/.shen-vless/token`
4. `~/.config/terminux/config.json` → `cloudflareToken` / `cloudflare_token`

On success it saves the token to `~/.shen-vless/token` (chmod 600) so later runs need no input. Only if **none** is found, ask the user for their Cloudflare API token (never a password), and point them to:

- Create token: https://dash.cloudflare.com/profile/api-tokens
- Simplest: use the **Edit Cloudflare Workers** template.

Minimum custom permissions if they build it by hand:

- `Account` → `Workers Scripts` → `Edit`
- `Account` → `Account Settings` → `Read` (used to list accounts; can be skipped if the user also gives the Account ID)

Note: account-owned tokens (`cfa…`) are verified through `/accounts/{id}/tokens/verify`; `deploy.py` handles that automatically.

## 2. Run the deployer

`deploy.py` and `worker.js` sit in the **same folder as this SKILL.md** — usually
`~/.config/opencode/skills/shen-vless/` (or `~/.claude/skills/shen-vless/`,
or `~/shen-vless/` if installed from the kit). Run it from that folder:

```bash
python3 <this-skill-folder>/deploy.py          # token auto-detected
python3 <this-skill-folder>/deploy.py --token "<CF_API_TOKEN>"   # or pass one
```

Options:

- `--account <ACCOUNT_ID>` — pick a specific account when the token sees more than one.
- `--name <name>` — optional **neutral** worker script name; proxy/config words (vless, vpn, proxy, config, …) are rejected. Default: a random 8-char neutral name.
- `--region <region>` — placement region for egress location (default `aws:us-east-1` = US; e.g. `gcp:asia-south1` = India; `none` = nearest to the user). Needed for country-sensitive sites like Google AI Studio.
- `--wait <seconds>` — how long the post-deploy verification polls the fresh worker (default 60).
- `--no-verify` — **not recommended**; skips preflight and post-deploy verification, configs are then untested.
- `--json` — machine-readable output (includes `verified`, `port`, `open_ports`, `latency_ms`).
- `--save <path>` — where to write configs (default `~/.shen-vless/configs.txt`, chmod 600).

Never echo the token back into chat. Pass it as an argument or via `CF_API_TOKEN`.

## 3. Deliver the result to the user

The script prints a block like:

```
network: ok  (baseline 45ms, dns …, tls ok)
token: ok (…)
verify: waiting for the worker to answer …
verify: ok  port 443  640ms  open=[443, 2053, …]
✅ Deployed and verified
   host : u1aie9cs.<subdomain>.workers.dev
   uuid : <uuid>
   path : /<secret>
   port : 443

── SHΞN™ configs ─────────────────────────────
vless://...#SHΞN™-AUTO
vless://...#SHΞN™-AUTO-ED
```

If you see `❌ Deployed, but the config was NOT verified`, **do not deliver any config**.
Read the diagnosis lines printed under it and explain them to the user using §4.
The configs were built on the port that passed the live probe; do not hardcode `443` yourself.

Give the user exactly these two configs:

1. the **first** (`SHΞN™-AUTO`) config — the default to try,
2. the `SHΞN™-AUTO-ED` config as the second option (early-data).

Do not add clean-IP variants. Tell them to import the links into `v2rayNG`
(Android) or `sing-box` / `Clash`.

After the first deploy, the user can just say **«کانفیگ بساز»** and the
`shen-autoconfig` skill will scan the network and pick the best current setup.

## 4. Troubleshooting

| Symptom | Fix |
|---|---|
| `Token check failed` / 401 | Token wrong or expired; create a new one. |
| `Could not list accounts` | Token lacks `Account Settings:Read`; add it or pass `--account`. |
| Multiple accounts warning | Re-run with `--account <ID>` from the printed list. |
| `Warning: could not auto-enable workers.dev` | Enable manually: Dashboard → Workers & Pages → the worker → Settings → `workers.dev`. |
| `network preflight failed` | This host has no working path to Cloudflare; nothing was deployed. Fix the connection/DNS and re-run. |
| `Deployed, but the config was NOT verified` | See the diagnosis lines: propagation not done (wait & re-run), ToS block page (custom domain / another account), or handshake blocked (custom domain / WARP). No configs were delivered. |
| Worker deployed but config won't connect | Use the `shen-autoconfig` skill («کانفیگ بساز») so it re-tests and picks a working port. |
| `500 error code: 1101` after deploy | Wait 15–20s for Cloudflare rollout before testing. If it persists, the code signature is being blocked: delete the old worker and redeploy with this skill (obfuscated `worker.js` + neutral random name). |
| Need a fresh UUID/path | Re-run the deployer (overwrites the worker; old links stop working). |

**What verification does and does not cover:** preflight and post-deploy probes run on
the machine that executes `deploy.py` (the operator's network). They prove the worker is
live and that the chosen port answers `101` from that network. They cannot see an end
subscriber's ISP. If a subscriber report comes in ("works on mobile data, not on Wi-Fi"),
re-test from the subscriber's side with `shen-autoconfig/probe.py` or a portable probe,
or hand out the port/SNI-bypass matrix — do not claim their network was tested.

## 5. Hard truths to tell the user (briefly, once)

- Each worker handles ~100K requests/day — fine for 2–3 people, not a public VPN.
- `VLESS` here is **TCP only**; UDP is not proxied.
- Cloudflare's terms restrict using Workers as a proxy — use a **secondary** account.
- Treat the token and configs as secrets (`~/.shen-vless/` is created with `chmod 600` files).

## 6. Files

```
shen-vless/            ← this skill folder (also ~/shen-vless/ in the kit)
  SKILL.md
  worker.js    obfuscated VLESS-over-WebSocket Worker (UUID + path injected at deploy)
  deploy.py    one-token deployer (stdlib only)
~/.shen-vless/
  state.json   host / uuid / path of the last deployment
  configs.txt  configs from the last deploy (chmod 600)
```
