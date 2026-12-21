#!/usr/bin/env bash
# SHΞN™ VLESS — setup installer (installs both skills at once, idempotent)
#
# Without options: installs the two skills; the first «کانفیگ بساز» needs a Cloudflare token.
# With worker details: also seeds ~/.shen-vless/state.json so «کانفیگ بساز» works
# from then on with NO token (the probe scans the local network each time):
#   --host=<name.sub.workers.dev> --uuid=<uuid> --path=/<secret>
#   or paste an existing config:  --config='vless://<uuid>@<host>:443?...'
#   optional: --name=<worker> --subdomain=<sub> --region=<cf-region>
set -euo pipefail

SRC="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"

say(){ printf '\033[36m[shen]\033[0m %s\n' "$*"; }
err(){ printf '\033[31m[shen]\033[0m %s\n' "$*" >&2; }

CFG=""
HOST=""
UUID_=""
WPATH=""
WNAME=""
WSUB=""
WREGION=""
for a in "$@"; do
  case "$a" in
    --config=*)    CFG="${a#*=}" ;;
    --host=*)      HOST="${a#*=}" ;;
    --uuid=*)      UUID_="${a#*=}" ;;
    --path=*)      WPATH="${a#*=}" ;;
    --name=*)      WNAME="${a#*=}" ;;
    --subdomain=*) WSUB="${a#*=}" ;;
    --region=*)    WREGION="${a#*=}" ;;
  esac
done

if [ -n "$CFG" ]; then
  # vless://<uuid>@<host>:<port>?...&path=<urlencoded>...#label
  _rest="${CFG#vless://}"
  if [ -z "$UUID_" ]; then UUID_="${_rest%%@*}"; fi
  _hp="${_rest#*@}"; _hp="${_hp%%\?*}"
  if [ -z "$HOST" ]; then HOST="${_hp%%:*}"; fi
  if [ -z "$WPATH" ]; then
    _p="${CFG#*path=}"
    _p="${_p%%&*}"; _p="${_p%%#*}"
    _p="${_p%%\%3F*}"; _p="${_p//%2F//}"; _p="${_p//%2f//}"
    WPATH="$_p"
  fi
  say "parsed worker from config: $HOST"
fi

for id in shen-vless shen-autoconfig; do
  if [ -f "$SRC/skills/$id/SKILL.md" ]; then
    mkdir -p "$DEST/$id"
    cp -a "$SRC/skills/$id/." "$DEST/$id/"
    rm -f "$DEST/$id/README.md"
    chmod +x "$DEST/$id"/*.py 2>/dev/null || true
    say "installed skill '$id' → $DEST/$id"
  else
    err "missing $SRC/skills/$id/SKILL.md"
    exit 1
  fi
done

mkdir -p "$HOME/.shen-vless"
chmod 700 "$HOME/.shen-vless" 2>/dev/null || true

SEEDED=0
if [ -n "$HOST" ] && [ -n "$UUID_" ] && [ -n "$WPATH" ]; then
  case "$WPATH" in /*) ;; *) WPATH="/$WPATH" ;; esac
  WNAME="${WNAME:-${HOST%%.*}}"
  if [ -z "$WSUB" ]; then
    WSUB="$(printf '%s' "$HOST" | sed -n 's/^[^.][^.]*\.\(.*\)\.workers\.dev$/\1/p')"
  fi
  WREGION="${WREGION:-none}"
  cat > "$HOME/.shen-vless/state.json" <<EOF
{
  "host": "$HOST",
  "uuid": "$UUID_",
  "path": "$WPATH",
  "name": "$WNAME",
  "subdomain": "$WSUB",
  "region": "$WREGION"
}
EOF
  chmod 600 "$HOME/.shen-vless/state.json"
  SEEDED=1
  say "worker state saved → ~/.shen-vless/state.json (chmod 600)"
elif [ -n "$HOST$UUID_$WPATH" ]; then
  err "to seed the worker state, pass all three: --host= --uuid= --path=  (or --config='vless://…')"
  exit 1
fi

if [ "$SEEDED" = 1 ]; then
cat <<'EOF'

  Ready.

  1) Restart OpenCode / start a new session.
  2) Say: کانفیگ بساز

  Your worker is already registered, so no token is needed. Each time it
  tests YOUR network, picks the fastest working Cloudflare port, re-verifies
  it, and returns two configs: SHΞN™-AUTO and SHΞN™-AUTO-ED.
  (If no path works, it says why and does not hand out a fake config.)
EOF
else
cat <<'EOF'

  Ready.

  1) Restart OpenCode / start a new session.
  2) Give your Cloudflare API token (Workers Scripts:Edit + Account Settings:Read).
  3) Say: کانفیگ بساز  — or run the deploy once:
       python3 ~/.config/opencode/skills/shen-vless/deploy.py --token "<CF_API_TOKEN>"

  After the first deploy, «کانفیگ بساز» needs no token:
  it scans the live network and picks the config that works right now.
EOF
fi
