#!/usr/bin/env python3
"""SHΞN™ smart autoconfig.

Reads ~/shen-vless/state.json, probes the live network at this moment
(DNS, TCP, TLS, WebSocket upgrade, alternate ports) and builds exactly two
domain-based configs on the worker hostname: `SHΞN™-AUTO` and
`SHΞN™-AUTO-ED`. Clean-IP variants are not generated.

Usage:
    python3 probe.py [--state state.json] [--timeout 4] [--json]
"""

import argparse
import base64
import concurrent.futures
import json
import os
import pathlib
import secrets
import socket
import ssl
import sys
import time
from urllib.parse import quote

HERE = pathlib.Path(__file__).resolve().parent
SHEN_HOME = pathlib.Path(os.environ.get("SHEN_HOME") or (pathlib.Path.home() / ".shen-vless"))
DEFAULT_STATE = SHEN_HOME / "state.json"

CF_PORTS = [443, 2053, 2083, 2087, 2096, 8443]

# ---- pure helpers (testable offline) --------------------------------------

def is_cf_ip(ip):
    try:
        a, b = (int(x) for x in ip.split(".")[:2])
    except Exception:
        return False
    return (
        (a == 104 and 16 <= b <= 31)
        or (a == 172 and 64 <= b <= 71)
        or (a == 162 and b == 159)
        or (a == 188 and b == 114)
        or (a == 190 and b == 93)
        or (a == 141 and b == 101)
        or (a == 108 and b == 162)
    )


def make_config(addr, port, host, uid, path, ed=False, frag="SHΞN™"):
    path_enc = quote(path, safe="")
    if ed:
        path_enc += "%3Fed%3D2048"
    return (
        f"vless://{uid}@{addr}:{port}"
        f"?encryption=none&security=tls&sni={host}&fp=chrome"
        f"&type=ws&host={host}&path={path_enc}&alpn=http%2F1.1"
        f"#{quote(frag)}"
    )


# ---- live network probes ---------------------------------------------------

def resolve(host):
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
        ips = sorted({i[4][0] for i in infos})
        return {"ok": True, "ips": ips}
    except Exception as e:
        return {"ok": False, "ips": [], "error": f"{type(e).__name__}: {e}"[:120]}


def probe_ws(ip, port, host, path, timeout=4.0):
    t0 = time.time()
    out = {"ip": ip, "port": port, "ok": False, "status": None,
           "blocked": False, "error": None, "ms": None}
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        ctx.set_alpn_protocols(["http/1.1"])
    except Exception:
        pass
    tls = None
    raw = None
    try:
        raw = socket.create_connection((ip, port), timeout=timeout)
        tls = ctx.wrap_socket(raw, server_hostname=host)
        key = base64.b64encode(secrets.token_bytes(16)).decode()
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        tls.sendall(req.encode())
        data = tls.recv(4096)
        line = data.split(b"\r\n", 1)[0].decode("latin1", "replace")
        out["status"] = line
        out["ok"] = " 101" in line
        if not out["ok"] and (
            b"Website Access Blocked" in data or b"Terms of Service" in data
        ):
            out["blocked"] = True
            out["status"] = line + " (Cloudflare block page: ToS)"
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {str(e)[:100]}"
    finally:
        for s in (tls, raw):
            try:
                s and s.close()
            except Exception:
                pass
    out["ms"] = round((time.time() - t0) * 1000)
    return out


def tcp_baseline(ip="1.1.1.1", port=443, timeout=3.0):
    t0 = time.time()
    s = None
    try:
        s = socket.create_connection((ip, port), timeout=timeout)
        return {"ok": True, "ms": round((time.time() - t0) * 1000)}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:80]}"}
    finally:
        try:
            s and s.close()
        except Exception:
            pass


def scan_port_map(ip, host, path, timeout=4.0):
    ports = sorted(set(CF_PORTS))
    res = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(ports)) as ex:
        futs = {ex.submit(probe_ws, ip, p, host, path, timeout): p for p in ports}
        for fut in concurrent.futures.as_completed(futs):
            p = futs[fut]
            res[p] = fut.result()
    ok = [res[p] for p in CF_PORTS if res.get(p, {}).get("ok")]
    ok.sort(key=lambda r: r["ms"])
    return ok


def choose_plan(state, timeout=4.0):
    host = state["host"]
    uid = state["uuid"]
    path = state["path"]

    baseline = tcp_baseline()
    dns = resolve(host)
    dns_ips = dns["ips"] if dns["ok"] else []
    good_dns = [ip for ip in dns_ips if is_cf_ip(ip)]
    v4 = [ip for ip in good_dns if ":" not in ip]
    probe_ip = (v4 or good_dns or [None])[0]

    results = []
    port_map = []
    if probe_ip:
        results = [probe_ws(probe_ip, 443, host, path, timeout)]
        results[0]["kind"] = "dns"
        # Every Cloudflare port is a candidate; the shipped config uses the winner.
        port_map = scan_port_map(probe_ip, host, path, timeout)

    # Policy: deliver ONLY the two domain-based configs (main + early-data),
    # both on the worker hostname. Never emit clean-IP config variants.
    configs = []
    chosen = port_map[0] if port_map else None
    verified = False
    if chosen:
        # Final gate: re-probe exactly what will be emitted, plain and early-data.
        plain = probe_ws(probe_ip, chosen["port"], host, path, timeout)
        ed = probe_ws(probe_ip, chosen["port"], host, path + "?ed=2048", timeout)
        verified = plain["ok"] and ed["ok"]
        if verified:
            configs = [
                make_config(host, chosen["port"], host, uid, path, frag="SHΞN™-AUTO"),
                make_config(host, chosen["port"], host, uid, path, ed=True,
                            frag="SHΞN™-AUTO-ED"),
            ]

    diagnosis = {
        "baseline_tcp": baseline,
        "dns": dns,
        "dns_looks_clean": bool(good_dns),
        "results": sorted(results, key=lambda r: (not r["ok"], r["ms"] or 1e9)),
        "direct_ok": bool(chosen),
        "verified": verified,
        "chosen_port": chosen["port"] if chosen else None,
        "chosen_ms": chosen["ms"] if chosen else None,
        "open_ports_on_best": [r["port"] for r in port_map],
        "blocked_by_cloudflare": any(r.get("blocked") for r in results),
    }
    return {"ok": bool(configs), "configs": configs, "diagnosis": diagnosis}


# ---- output ---------------------------------------------------------------

def render(res):
    d = res["diagnosis"]
    lines = []
    lines.append("── SHΞN™ network scan ────────────────────────")
    b = d["baseline_tcp"]
    lines.append(f"tcp baseline : {'ok' if b.get('ok') else 'fail'}"
                 + (f" ({b.get('ms')}ms)" if b.get("ok") else f"  {b.get('error','')}"))
    dns = d["dns"]
    if dns["ok"]:
        lines.append(f"dns lookup   : ok  {', '.join(dns['ips'])}")
        if not d["dns_looks_clean"]:
            lines.append("               (answer is not a Cloudflare IP -> possible pollution)")
    else:
        lines.append(f"dns lookup   : fail  {dns.get('error','')}")

    for r in d["results"]:
        tag = "OK " if r["ok"] else "no "
        detail = f"{r['kind']:5s} {r['ip']:15s} :{r['port']}  {tag}"
        if r["ok"]:
            detail += f" {r['ms']}ms  101"
        else:
            detail += f" {r.get('error') or r.get('status') or ''}"
        lines.append("  " + detail)
    if d["open_ports_on_best"]:
        lines.append("open ws ports: " + ", ".join(str(p) for p in d["open_ports_on_best"]))
    if d.get("chosen_port"):
        lines.append(f"chosen port  : {d['chosen_port']} ({d.get('chosen_ms')}ms)  "
                     f"{'re-verified 101' if d.get('verified') else 're-verify FAILED'}")
    lines.append("──────────────────────────────────────────────")

    if not res["ok"]:
        lines.append("")
        lines.append("No working path to the worker right now.")
        if not d["baseline_tcp"].get("ok"):
            lines.append("  -> even the TCP baseline failed; check this network/connection.")
        elif d.get("blocked_by_cloudflare"):
            lines.append("  -> Cloudflare itself is blocking this workers.dev subdomain")
            lines.append("     (\"Website Access Blocked / Terms of Service violations\").")
            lines.append("     A clean IP or different port will not fix it.")
            lines.append("     Use a custom domain on Cloudflare, or a different Cloudflare account.")
        elif not d["dns"]["ok"] or not d["dns_looks_clean"]:
            lines.append("  -> DNS for the worker host looks blocked/polluted.")
            lines.append("     Only domain-based configs are generated; use a custom domain on Cloudflare.")
        else:
            lines.append("  -> TLS/WebSocket handshake never succeeded on any Cloudflare port")
            lines.append("     (443, 2053, 2083, 2087, 2096, 8443); SNI looks blocked.")
            lines.append("     Only domain-based configs are generated; a custom domain on Cloudflare,")
            lines.append("     or WARP/VPS, is needed on this network.")
        return "\n".join(lines)

    lines.append("")
    lines.append("── SHΞN™ selected configs (main + early-data) ─")
    lines.extend(res["configs"])
    lines.append("──────────────────────────────────────────────")
    return "\n".join(lines)


def parse_config_link(link):
    """Extract host / uuid / path from an existing vless:// link."""
    from urllib.parse import parse_qs, unquote, urlparse

    link = (link or "").strip()
    if not link.lower().startswith("vless://"):
        raise SystemExit("that is not a vless:// link")
    u = urlparse(link)
    uid = unquote(u.username or "")
    host = u.hostname or ""
    qs = parse_qs(u.query)
    path = unquote((qs.get("path") or [""])[0])
    path = path.split("?", 1)[0].split("#", 1)[0]
    if not path.startswith("/"):
        path = "/" + path
    if not (uid and host and len(path) > 1):
        raise SystemExit("could not read uuid / host / path from that vless:// link")
    return {"host": host, "uuid": uid, "path": path}


def load_or_seed_state(args):
    p = pathlib.Path(args.state)
    if args.config:
        state = parse_config_link(args.config)
        # Keep optional metadata if a state file already exists.
        if p.exists():
            try:
                old = json.loads(p.read_text(encoding="utf-8"))
                for k in ("name", "subdomain", "region"):
                    if old.get(k):
                        state.setdefault(k, old[k])
            except Exception:
                pass
        state.setdefault("name", state["host"].split(".", 1)[0])
        sub = state["host"].split(".", 1)[1].rsplit(".workers.dev", 1)[0] if state["host"].count(".") >= 2 else ""
        if sub and "workers.dev" in state["host"]:
            state.setdefault("subdomain", sub)
        state.setdefault("region", "none")
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(state, indent=2), encoding="utf-8")
            try:
                os.chmod(p, 0o600)
            except OSError:
                pass
        except OSError:
            pass
        return state
    if not p.exists():
        raise SystemExit(
            "no worker registered yet.\n"
            "Have an existing config link? Paste it once:\n"
            "  python3 probe.py --config 'vless://...'\n"
            "No worker at all? Deploy once first:\n"
            "  python3 <shen-vless skill dir>/deploy.py --token <CF_API_TOKEN>"
        )
    state = json.loads(p.read_text(encoding="utf-8"))
    for k in ("host", "uuid", "path"):
        if not state.get(k):
            raise SystemExit(f"state file is missing '{k}'")
    return state


def main():
    ap = argparse.ArgumentParser(description="SHΞN™ smart autoconfig")
    ap.add_argument("--state", default=str(DEFAULT_STATE))
    ap.add_argument("--config", default=None,
                    help="existing vless:// link; seeds state.json once if missing")
    ap.add_argument("--timeout", type=float, default=4.0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    state = load_or_seed_state(args)

    res = choose_plan(state, timeout=args.timeout)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(render(res))

    if res["ok"]:
        try:
            SHEN_HOME.mkdir(parents=True, exist_ok=True)
            outp = SHEN_HOME / "configs.txt"
            outp.write_text("\n".join(res["configs"]) + "\n", encoding="utf-8")
            try:
                os.chmod(outp, 0o600)
            except Exception:
                pass
        except Exception:
            pass

    if res["ok"]:
        try:
            SHEN_HOME.mkdir(parents=True, exist_ok=True)
            outp = SHEN_HOME / "configs.txt"
            outp.write_text("\n".join(res["configs"]) + "\n", encoding="utf-8")
            try:
                os.chmod(outp, 0o600)
            except Exception:
                pass
        except Exception:
            pass


if __name__ == "__main__":
    main()
