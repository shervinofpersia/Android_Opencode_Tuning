#!/usr/bin/env python3
"""SHΞN™ smart autoconfig.

Reads ~/shen-vless/state.json, probes the live network at this moment
(DNS, TCP, TLS, WebSocket upgrade, alternate ports) and builds the config
that should actually work from this network right now.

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

CLEAN_IPS = [
    "104.17.0.1",
    "104.18.0.1",
    "104.19.0.1",
    "172.67.203.220",
    "188.114.96.1",
    "188.114.97.1",
    "104.21.0.1",
]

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
    return [p for p in CF_PORTS if res.get(p, {}).get("ok")]


def choose_plan(state, timeout=4.0):
    host = state["host"]
    uid = state["uuid"]
    path = state["path"]

    baseline = tcp_baseline()
    dns = resolve(host)
    dns_ips = dns["ips"] if dns["ok"] else []
    good_dns = [ip for ip in dns_ips if is_cf_ip(ip)]

    candidates = []  # (kind, ip)
    seen = set()
    for ip in good_dns[:2]:
        candidates.append(("dns", ip))
        seen.add(ip)
    for ip in CLEAN_IPS:
        if ip not in seen:
            candidates.append(("clean", ip))
            seen.add(ip)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = {
            ex.submit(probe_ws, ip, 443, host, path, timeout): (kind, ip)
            for kind, ip in candidates
        }
        for fut in concurrent.futures.as_completed(futs):
            kind, ip = futs[fut]
            r = fut.result()
            r["kind"] = kind
            results.append(r)

    ok = [r for r in results if r["ok"]]
    ok.sort(key=lambda r: r["ms"])

    direct_ok = any(r["kind"] == "dns" for r in ok)
    best_dns = next((r for r in ok if r["kind"] == "dns"), None)
    best_clean = next((r for r in ok if r["kind"] == "clean"), None)

    configs = []
    clean_ok = [r for r in ok if r["kind"] == "clean"]
    if direct_ok:
        best = best_dns
        configs.append(make_config(host, 443, host, uid, path, frag="SHΞN™-AUTO"))
        configs.append(make_config(host, 443, host, uid, path, ed=True,
                                   frag="SHΞN™-AUTO-ED"))
        if clean_ok:
            configs.append(make_config(clean_ok[0]["ip"], 443, host, uid, path,
                                       frag="SHΞN™-AUTO-IP"))
            if len(clean_ok) > 1:
                configs.append(make_config(clean_ok[1]["ip"], 443, host, uid, path,
                                           frag="SHΞN™-AUTO-IP2"))
    elif best_clean:
        best = best_clean
        configs.append(make_config(best_clean["ip"], 443, host, uid, path,
                                   frag="SHΞN™-AUTO-IP"))
        for r in clean_ok:
            if r["ip"] != best_clean["ip"]:
                configs.append(make_config(r["ip"], 443, host, uid, path,
                                           frag="SHΞN™-AUTO-IP2"))
                if len(configs) >= 3:
                    break
    else:
        best = None

    port_map = []
    if best:
        port_map = scan_port_map(best["ip"], host, path, timeout)

    diagnosis = {
        "baseline_tcp": baseline,
        "dns": dns,
        "dns_looks_clean": bool(good_dns),
        "results": sorted(results, key=lambda r: (not r["ok"], r["ms"] or 1e9)),
        "direct_ok": direct_ok,
        "open_ports_on_best": port_map,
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
            lines.append("     Try the clean-IP configs later, or use a custom domain.")
        else:
            lines.append("  -> TLS/WebSocket handshake never succeeded (SNI may be blocked).")
            lines.append("     A custom domain on Cloudflare, or WARP/VPS, is needed on this network.")
        return "\n".join(lines)

    lines.append("")
    lines.append("── SHΞN™ selected configs (best first) ───────")
    lines.extend(res["configs"])
    lines.append("──────────────────────────────────────────────")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="SHΞN™ smart autoconfig")
    ap.add_argument("--state", default=str(DEFAULT_STATE))
    ap.add_argument("--timeout", type=float, default=4.0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    p = pathlib.Path(args.state)
    if not p.exists():
        raise SystemExit(
            f"state not found at {p}. Run the shen-vless deployer first:\n"
            f"  python3 <shen-vless skill dir>/deploy.py --token <CF_API_TOKEN>"
        )
    state = json.loads(p.read_text(encoding="utf-8"))
    for k in ("host", "uuid", "path"):
        if not state.get(k):
            raise SystemExit(f"state file is missing '{k}'")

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


if __name__ == "__main__":
    main()
