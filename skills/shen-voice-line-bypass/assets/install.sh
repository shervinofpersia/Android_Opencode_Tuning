#!/usr/bin/env bash
# ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass
# Copyright (c) 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
# Trademark / brand: SHΞN™ · Strategist: SHΞЯVIN™
# Proprietary source; see repository LICENSE. Keep this notice intact.
#
# Install/refresh the OpenCode Gemini Live voice gateway.
# Usage:
#   bash install.sh [upstream_port] [gateway_port]
#   GEMINI_API_KEY="..." bash install.sh
# The key is read from GEMINI_API_KEY, an existing voice-bridge/gemini.key, or
# prompted silently. It is never printed.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DIR="${VOICE_DIR:-$HOME/.config/opencode/voice-bridge}"
UPSTREAM_PORT="${UPSTREAM_PORT:-${1:-28570}}"
GATEWAY_PORT="${GATEWAY_PORT:-${2:-28571}}"

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is required (pkg install nodejs or install Node 18+)." >&2
  exit 1
fi

mkdir -p "$DIR"
chmod 700 "$DIR"

if [ -n "${GEMINI_API_KEY:-}" ]; then
  umask 077
  printf '%s' "$GEMINI_API_KEY" > "$DIR/gemini.key"
  chmod 600 "$DIR/gemini.key"
elif [ ! -s "$DIR/gemini.key" ]; then
  read -r -s -p "Gemini API key: " KEY
  echo ""
  if [ -z "${KEY:-}" ]; then
    echo "No Gemini API key provided." >&2
    exit 1
  fi
  umask 077
  printf '%s' "$KEY" > "$DIR/gemini.key"
  chmod 600 "$DIR/gemini.key"
fi
chmod 600 "$DIR/gemini.key"

cp "$SCRIPT_DIR/voice-gateway.js" "$DIR/voice-gateway.js"
cp "$SCRIPT_DIR/start-gateway.sh" "$DIR/start-gateway.sh"
chmod 700 "$DIR/voice-gateway.js" "$DIR/start-gateway.sh"

umask 077
cat > "$DIR/gateway.env" <<EOF
VOICE_GW_HOST=127.0.0.1
VOICE_GW_PORT=$GATEWAY_PORT
VOICE_GW_UPSTREAM_HOST=127.0.0.1
VOICE_GW_UPSTREAM_PORT=$UPSTREAM_PORT
EOF
chmod 600 "$DIR/gateway.env"

# Stop an older gateway from this same directory so updated code is loaded.
if [ -f "$DIR/gateway.pid" ]; then
  OLD_PID="$(cat "$DIR/gateway.pid" 2>/dev/null || true)"
  if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
    kill "$OLD_PID" 2>/dev/null || true
    sleep 0.3
  fi
fi
if command -v pkill >/dev/null 2>&1; then
  pkill -f "$DIR/voice-gateway.js" 2>/dev/null || true
  sleep 0.2
fi

bash "$DIR/start-gateway.sh"
echo "gateway healthy: http://127.0.0.1:$GATEWAY_PORT (upstream 127.0.0.1:$UPSTREAM_PORT)"
curl -sS -m 3 "http://127.0.0.1:$GATEWAY_PORT/__voice_gw_health"
echo ""
