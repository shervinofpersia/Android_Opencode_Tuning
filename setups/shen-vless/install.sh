#!/usr/bin/env bash
# SHΞN™ VLESS — setup installer (installs both skills at once, idempotent)
set -euo pipefail

SRC="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"

say(){ printf '\033[36m[shen]\033[0m %s\n' "$*"; }
err(){ printf '\033[31m[shen]\033[0m %s\n' "$*" >&2; }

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

cat <<'EOF'

  Ready.

  1) Restart OpenCode / start a new session.
  2) Give your Cloudflare API token (Workers Scripts:Edit + Account Settings:Read).
  3) Say: کانفیگ بساز  — or run the deploy once:
       python3 ~/.config/opencode/skills/shen-vless/deploy.py --token "<CF_API_TOKEN>"

  After the first deploy, «کانفیگ بساز» needs no token:
  it scans the live network and picks the config that works right now.
EOF
