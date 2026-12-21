#!/usr/bin/env python3
"""SHΞN™ Worker — one-token deployer.

Deploys worker.js to the user's own Cloudflare account and prints ready VLESS
configs. Finds the Cloudflare API token automatically (env, ~/.shen-vless/token,
~/.config/terminux/config.json); pass --token only if none is stored.

Usage:
    python3 deploy.py [--token <CF_API_TOKEN>] [--account <ACCOUNT_ID>]
                      [--name <random>] [--save configs.txt] [--json]
"""

import argparse
import json
import os
import pathlib
import secrets
import string
import sys
import time
import urllib.error
import urllib.request
import uuid as uuidlib
from urllib.parse import quote

API = "https://api.cloudflare.com/client/v4"
HERE = pathlib.Path(__file__).resolve().parent
SHEN_HOME = pathlib.Path(os.environ.get("SHEN_HOME") or (pathlib.Path.home() / ".shen-vless"))

CLEAN_IPS = [
    "104.17.0.1",
    "104.18.0.1",
    "104.19.0.1",
    "172.67.203.220",
    "188.114.96.1",
    "188.114.97.1",
]


def api(token, method, path, body=None, raw=None, content_type=None):
    url = API + path
    headers = {"Authorization": "Bearer " + token}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if raw is not None:
        data = raw
        headers["Content-Type"] = content_type or "application/octet-stream"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            text = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {text[:500]}") from None
    except Exception as e:
        raise RuntimeError(f"{method} {path} -> {e}") from None
    if not text:
        return {}
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return {"raw": text}
    if isinstance(parsed, dict) and parsed.get("success") is False:
        raise RuntimeError(f"{method} {path} failed: {json.dumps(parsed.get('errors'))}")
    return parsed


def multipart(fields):
    """fields: list of (name, filename, content_type, bytes)."""
    boundary = "----shen" + secrets.token_hex(12)
    out = bytearray()
    for name, filename, ctype, content in fields:
        out += f"--{boundary}\r\n".encode()
        disp = f'Content-Disposition: form-data; name="{name}"'
        if filename:
            disp += f'; filename="{filename}"'
        out += disp.encode() + b"\r\n"
        if ctype:
            out += f"Content-Type: {ctype}\r\n".encode()
        out += b"\r\n"
        out += content
        out += b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def get_account(token, wanted):
    if wanted:
        return wanted
    try:
        r = api(token, "GET", "/accounts")
    except RuntimeError as e:
        raise RuntimeError(
            "Could not list accounts. Give the token Account:Account Settings:Read, "
            "or pass --account <ACCOUNT_ID> explicitly. " + str(e)
        ) from None
    accounts = r.get("result") or []
    if not accounts:
        raise RuntimeError("This token has access to no Cloudflare accounts.")
    if len(accounts) > 1:
        sys.stderr.write("Multiple accounts; using the first. Pass --account to choose:\n")
        for a in accounts:
            sys.stderr.write(f"  --account {a.get('id')}   {a.get('name', '')}\n")
    return accounts[0]["id"]


def get_or_create_subdomain(token, account):
    try:
        r = api(token, "GET", f"/accounts/{account}/workers/subdomain")
        sub = (r.get("result") or {}).get("subdomain")
        if sub:
            return sub
    except RuntimeError:
        pass
    last = None
    for i in range(6):
        cand = ("shen-" + secrets.token_hex(3)) if i else ("shen-" + secrets.token_hex(4))
        try:
            r = api(token, "PUT", f"/accounts/{account}/workers/subdomain",
                    body={"subdomain": cand})
            return (r.get("result") or {}).get("subdomain") or cand
        except RuntimeError as e:
            last = e
    raise RuntimeError(f"Could not create a workers.dev subdomain: {last}")


BAD_NAME_PARTS = (
    "vless", "vmess", "trojan", "shadow", "vpn", "proxy", "proxies",
    "config", "cfg", "clash", "v2ray", "xray", "singbox", "warp",
    "tunnel", "socks", "websocket", "socket", "shen", "sub", "worker",
)


def neutral_name(length=8):
    """Random worker script name with no proxy/config-domain words."""
    alphabet = string.ascii_lowercase + string.digits
    while True:
        cand = secrets.choice(string.ascii_lowercase) + "".join(
            secrets.choice(alphabet) for _ in range(length - 1)
        )
        if not any(part in cand for part in BAD_NAME_PARTS):
            return cand


def validate_worker_name(name):
    low = name.lower()
    for part in BAD_NAME_PARTS:
        if part in low:
            raise SystemExit(
                f"worker name {name!r} contains proxy/config-domain word {part!r}; "
                "use a neutral name (or omit --name for a random one)"
            )
    return name


def deploy(token, account, name, region="aws:us-east-1"):
    src = (HERE / "worker.js").read_text(encoding="utf-8")
    if "__SHEN_UUID__" not in src or "__SHEN_PATH__" not in src:
        raise RuntimeError("worker.js is missing placeholder markers.")

    uid = str(uuidlib.uuid4())
    ws_token = secrets.token_hex(8)
    ws_path = "/" + ws_token
    code = src.replace("__SHEN_UUID__", uid).replace("__SHEN_PATH__", ws_path)

    meta = {"main_module": "worker.js", "compatibility_date": time.strftime("%Y-%m-%d", time.gmtime())}
    if region and region.lower() != "none":
        meta["placement"] = {"region": region}
    body, ctype = multipart([
        ("metadata", None, "application/json", json.dumps(meta).encode()),
        ("worker.js", "worker.js", "application/javascript+module", code.encode()),
    ])

    api(token, "PUT", f"/accounts/{account}/workers/scripts/{name}", raw=body, content_type=ctype)

    # Enable the workers.dev route for the script (legacy endpoint, still supported).
    try:
        api(token, "POST", f"/accounts/{account}/workers/scripts/{name}/subdomain",
            body={"enabled": True, "previews_enabled": False})
    except RuntimeError as e:
        sys.stderr.write(
            "Warning: could not auto-enable workers.dev subdomain. "
            "Enable it manually in the dashboard (Workers & Pages -> " + name +
            " -> Settings). " + str(e) + "\n"
        )

    sub = get_or_create_subdomain(token, account)
    return {"uuid": uid, "path": ws_path, "token": ws_token, "subdomain": sub}


def build_configs(uid, ws_token, host):
    path_enc = quote("/" + ws_token, safe="")
    base = (
        f"vless://{uid}@{host}:443"
        f"?encryption=none&security=tls&sni={host}&fp=chrome"
        f"&type=ws&host={host}&path={path_enc}&alpn=http%2F1.1"
    )
    frag = quote("SHΞN™")
    configs = [base + "#" + frag]

    ed_path = quote("/" + ws_token, safe="") + "%3Fed%3D2048"
    configs.append(
        f"vless://{uid}@{host}:443"
        f"?encryption=none&security=tls&sni={host}&fp=chrome"
        f"&type=ws&host={host}&path={ed_path}&alpn=http%2F1.1"
        f"#{quote('SHΞN™-ED')}"
    )

    for ip in CLEAN_IPS:
        tag = quote("SHΞN™-" + ip.replace(".", "-"))
        configs.append(
            f"vless://{uid}@{ip}:443"
            f"?encryption=none&security=tls&sni={host}&fp=chrome"
            f"&type=ws&host={host}&path={path_enc}&alpn=http%2F1.1"
            f"#{tag}"
        )
    return configs


def discover_token(explicit):
    """Find a Cloudflare API token without asking the user.

    Order: --token, env, ~/.shen-vless/token, ~/.config/terminux/config.json.
    Returns (token, source) or (None, None).
    """
    if explicit and explicit.strip():
        return explicit.strip(), "--token"
    for env in ("CF_API_TOKEN", "CLOUDFLARE_API_TOKEN"):
        v = os.environ.get(env)
        if v and v.strip():
            return v.strip(), "env:" + env
    tf = SHEN_HOME / "token"
    try:
        if tf.exists():
            t = tf.read_text(encoding="utf-8").strip()
            if t:
                return t, str(tf)
    except OSError:
        pass
    cfg = pathlib.Path.home() / ".config/terminux/config.json"
    try:
        d = json.loads(cfg.read_text(encoding="utf-8"))
        for k in ("cloudflareToken", "cloudflare_token"):
            v = d.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip(), f"{cfg}:{k}"
    except Exception:
        pass
    return None, None


def verify_token(token, account):
    """Return the token status, handling both account-owned and user tokens."""
    if account:
        try:
            v = api(token, "GET", f"/accounts/{account}/tokens/verify")
            return (v.get("result") or {}).get("status")
        except RuntimeError:
            pass
    try:
        v = api(token, "GET", "/user/tokens/verify")
        return (v.get("result") or {}).get("status")
    except RuntimeError:
        return None


def main():
    ap = argparse.ArgumentParser(description="Deploy SHΞN™ Worker")
    ap.add_argument("--token", default=None,
                    help="Cloudflare API token (auto-detected if omitted)")
    ap.add_argument("--account", default=os.environ.get("CF_ACCOUNT_ID"),
                    help="Cloudflare account id (auto-detected if omitted)")
    ap.add_argument("--name", default=None,
                    help="Neutral Worker script name (default: random; no proxy/config words)")
    ap.add_argument("--region", default="aws:us-east-1",
                    help="Placement region for egress location (default: aws:us-east-1 = US; "
                         "e.g. gcp:asia-south1 = India; 'none' = nearest to user)")
    ap.add_argument("--save", default=str(SHEN_HOME / "configs.txt"),
                    help="Where to save the configs (default: ~/.shen-vless/configs.txt)")
    ap.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = ap.parse_args()

    token, source = discover_token(args.token)
    if not token:
        ap.error(
            "no Cloudflare token found. Pass --token, set CF_API_TOKEN, "
            "or save it in ~/.shen-vless/token"
        )

    account = get_account(token, args.account)
    status = verify_token(token, account)
    if status is None:
        raise SystemExit("Token check failed: token is invalid for this account/user.")
    if status != "active":
        raise SystemExit(f"token status is {status!r}, expected 'active'")

    # Remember the token so the next run does not need to ask again.
    try:
        SHEN_HOME.mkdir(parents=True, exist_ok=True)
        tf = SHEN_HOME / "token"
        tf.write_text(token + "\n", encoding="utf-8")
        os.chmod(tf, 0o600)
    except OSError:
        pass
    if not args.json:
        print(f"token: ok ({source})")

    name = validate_worker_name(args.name) if args.name else neutral_name()
    info = deploy(token, account, name, args.region)

    host = f"{name}.{info['subdomain']}.workers.dev"
    configs = build_configs(info["uuid"], info["token"], host)

    state = {
        "host": host,
        "uuid": info["uuid"],
        "path": info["path"],
        "name": name,
        "subdomain": info["subdomain"],
        "region": args.region,
    }
    try:
        SHEN_HOME.mkdir(parents=True, exist_ok=True)
        sp = SHEN_HOME / "state.json"
        sp.write_text(json.dumps(state, indent=2), encoding="utf-8")
        try:
            os.chmod(sp, 0o600)
        except OSError:
            pass
    except OSError:
        pass

    result = {
        "ok": True,
        "host": host,
        "panel": f"https://{host}",
        "uuid": info["uuid"],
        "path": info["path"],
        "configs": configs,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("✅ Deployed")
        print(f"   host : {host}")
        print(f"   uuid : {info['uuid']}")
        print(f"   path : {info['path']}")
        print(f"   region: {args.region}")
        print()
        print("── SHΞN™ configs ─────────────────────────────")
        for c in configs:
            print(c)
        print("──────────────────────────────────────────────")

    if args.save:
        try:
            p = pathlib.Path(args.save)
            p.write_text("\n".join([result["panel"], ""] + configs) + "\n", encoding="utf-8")
            try:
                os.chmod(p, 0o600)
            except OSError:
                pass
            if not args.json:
                print(f"saved to {p} (chmod 600)", file=sys.stderr)
        except OSError as e:
            print(f"could not save configs: {e}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        raise SystemExit(f"error: {e}")
