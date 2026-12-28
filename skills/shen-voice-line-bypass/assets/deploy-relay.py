#!/usr/bin/env python3
# ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass
# Copyright (c) 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
# Trademark / brand: SHΞN™ · Strategist: SHΞЯVIN™
# Proprietary source; see repository LICENSE. Keep this notice intact.
#
"""Deploy the private Gemini Live relay Worker to the user's Cloudflare account.

The Worker source is cf-gemini-relay.mjs in this directory. A random secret
path is generated, injected into the source, and stored only in the local
cf-relay.json (mode 600). The secret is never printed.

Cloudflare token detection order:
  --token, CF_API_TOKEN / CLOUDFLARE_API_TOKEN,
  ~/.config/cloudflare/credentials.env, ~/.config/terminux/config.json

Usage:
  python3 deploy-relay.py [--token CF_API_TOKEN] [--account ACCOUNT_ID]
                          [--name NAME] [--out PATH] [--region REGION]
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

API = "https://api.cloudflare.com/client/v4"
HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "cf-gemini-relay.mjs"
DEFAULT_OUT = pathlib.Path.home() / ".config" / "opencode" / "voice-bridge" / "cf-relay.json"


def api(token, method, path, body=None, raw=None, content_type=None):
    url = API + path
    headers = {"Authorization": "Bearer " + token}
    data = None
    if raw is not None:
        data = raw
        headers["Content-Type"] = content_type or "application/octet-stream"
    elif body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            text = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"Cloudflare HTTP {e.code} on {method} {path}: {text[:400]}")
    except Exception as e:
        raise RuntimeError(f"Cloudflare request failed on {method} {path}: {e}")
    try:
        obj = json.loads(text)
    except Exception:
        raise RuntimeError(f"Cloudflare returned non-JSON on {method} {path}: {text[:200]}")
    if isinstance(obj, dict) and obj.get("success") is False:
        raise RuntimeError(f"Cloudflare error on {method} {path}: {json.dumps(obj.get('errors', []))[:400]}")
    return obj


def multipart(fields):
    boundary = "----gemini-relay-" + secrets.token_hex(12)
    chunks = []
    for name, filename, ctype, data in fields:
        chunks.append(f"--{boundary}\r\n".encode())
        if filename is None:
            chunks.append(f'Content-Disposition: form-data; name="{name}"\r\n'.encode())
        else:
            chunks.append(
                f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode()
            )
        chunks.append(f"Content-Type: {ctype}\r\n\r\n".encode())
        chunks.append(data)
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode())
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def parse_env_file(path):
    out = {}
    try:
        for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return out


def discover_token(explicit):
    if explicit and explicit.strip():
        return explicit.strip(), "--token"
    for env in ("CF_API_TOKEN", "CLOUDFLARE_API_TOKEN"):
        v = os.environ.get(env)
        if v and v.strip():
            return v.strip(), "env:" + env
    cfg = pathlib.Path.home() / ".config" / "cloudflare" / "credentials.env"
    env = parse_env_file(cfg)
    for k in ("CLOUDFLARE_API_TOKEN", "CF_API_TOKEN"):
        if env.get(k):
            return env[k], f"{cfg}:{k}"
    cfg2 = pathlib.Path.home() / ".config" / "terminux" / "config.json"
    try:
        d = json.loads(cfg2.read_text(encoding="utf-8"))
        for k in ("cloudflareToken", "cloudflare_token"):
            if isinstance(d.get(k), str) and d[k].strip():
                return d[k].strip(), f"{cfg2}:{k}"
    except Exception:
        pass
    return None, None


def discover_account(explicit):
    if explicit and explicit.strip():
        return explicit.strip()
    for env in ("CF_ACCOUNT_ID", "CLOUDFLARE_ACCOUNT_ID"):
        v = os.environ.get(env)
        if v and v.strip():
            return v.strip()
    cfg = pathlib.Path.home() / ".config" / "cloudflare" / "credentials.env"
    env = parse_env_file(cfg)
    for k in ("CLOUDFLARE_ACCOUNT_ID", "CF_ACCOUNT_ID"):
        if env.get(k):
            return env[k]
    return None


def get_account(token, wanted):
    if wanted:
        return wanted
    try:
        r = api(token, "GET", "/accounts")
    except RuntimeError as e:
        raise RuntimeError(
            "Could not list Cloudflare accounts. Give the token Account:Account Settings:Read "
            "or pass --account <ACCOUNT_ID>. " + str(e)
        ) from None
    accounts = r.get("result") or []
    if not accounts:
        raise RuntimeError("This Cloudflare token has access to no accounts.")
    if len(accounts) > 1:
        sys.stderr.write("Multiple accounts; using the first. Pass --account to choose:\n")
        for a in accounts:
            sys.stderr.write(f"  --account {a.get('id')}   {a.get('name', '')}\n")
    return accounts[0]["id"]


def verify_token(token, account):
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
        cand = ("gv-" + secrets.token_hex(3)) if i else ("gv-" + secrets.token_hex(4))
        try:
            r = api(token, "PUT", f"/accounts/{account}/workers/subdomain", body={"subdomain": cand})
            return (r.get("result") or {}).get("subdomain") or cand
        except RuntimeError as e:
            last = e
    raise RuntimeError(f"Could not create a workers.dev subdomain: {last}")


def random_worker_name():
    alphabet = string.ascii_lowercase + string.digits
    return "gemini-live-relay-" + "".join(secrets.choice(alphabet) for _ in range(6))


def deploy(token, account, name, region):
    if not TEMPLATE.exists():
        raise RuntimeError(f"missing worker template: {TEMPLATE}")
    src = TEMPLATE.read_text(encoding="utf-8")
    if "__RELAY_SECRET__" not in src:
        raise RuntimeError("cf-gemini-relay.mjs is missing the __RELAY_SECRET__ placeholder")
    secret = secrets.token_hex(16)
    code = src.replace("__RELAY_SECRET__", secret)

    meta = {
        "main_module": "worker.mjs",
        "compatibility_date": time.strftime("%Y-%m-%d", time.gmtime()),
    }
    if region and region.lower() != "none":
        meta["placement"] = {"region": region}
    body, ctype = multipart([
        ("metadata", None, "application/json", json.dumps(meta).encode("utf-8")),
        ("worker.mjs", "worker.mjs", "application/javascript+module", code.encode("utf-8")),
    ])
    api(token, "PUT", f"/accounts/{account}/workers/scripts/{name}", raw=body, content_type=ctype)

    try:
        api(
            token,
            "POST",
            f"/accounts/{account}/workers/scripts/{name}/subdomain",
            body={"enabled": True, "previews_enabled": False},
        )
    except RuntimeError as e:
        sys.stderr.write(
            "Warning: could not auto-enable workers.dev. Enable it in Cloudflare dashboard "
            f"(Workers & Pages -> {name} -> Settings). {e}\n"
        )
    sub = get_or_create_subdomain(token, account)
    host = f"{name}.{sub}.workers.dev"
    return {
        "name": name,
        "subdomain": sub,
        "secret": secret,
        "url": f"https://{host}",
        "ws_url": f"wss://{host}",
    }


def main():
    ap = argparse.ArgumentParser(description="Deploy the private Gemini Live relay Worker")
    ap.add_argument("--token", default=None, help="Cloudflare API token (auto-detected)")
    ap.add_argument("--account", default=None, help="Cloudflare account id (auto-detected)")
    ap.add_argument("--name", default=None, help="Worker name (default: random)")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Where to write cf-relay.json")
    ap.add_argument("--region", default=os.environ.get("CF_WORKER_REGION", "aws:us-east-1"),
                    help="Cloudflare placement region (default aws:us-east-1; 'none' = auto)")
    args = ap.parse_args()

    token, source = discover_token(args.token)
    if not token:
        raise SystemExit(
            "no Cloudflare API token found. Set CF_API_TOKEN or CLOUDFLARE_API_TOKEN, "
            "save it in ~/.config/cloudflare/credentials.env, or pass --token."
        )
    try:
        account = get_account(token, discover_account(args.account))
        status = verify_token(token, account)
        if status and status != "active":
            raise SystemExit(f"Cloudflare token status is {status!r}, expected 'active'.")
        name = args.name or random_worker_name()
        info = deploy(token, account, name, args.region)
    except RuntimeError as e:
        raise SystemExit(f"relay deploy failed: {e}")

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(out.parent, 0o700)
    out.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    os.chmod(out, 0o600)
    print(f"relay: {info['url']} (secret saved in {out}, mode 600)")
    print(f"token source: {source}")


if __name__ == "__main__":
    main()
