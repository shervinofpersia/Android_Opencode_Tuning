#!/usr/bin/env bash
# ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass
# Copyright (c) 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
# Trademark / brand: SHΞN™ · Strategist: SHΞЯVIN™
# Proprietary source; see repository LICENSE. Keep this notice intact.
#
# Idempotent launcher/watchdog for the OpenCode Gemini Live voice gateway.
# Reads optional gateway.env next to this script. Safe to run by hand or cron.
set -u
DIR="${VOICE_DIR:-$(cd "$(dirname "$0")" && pwd)}"
cd "$DIR" || exit 1

if [ -f "$DIR/gateway.env" ]; then
  set -a
  # shellcheck disable=SC1091
  . "$DIR/gateway.env"
  set +a
fi

HOST="${VOICE_GW_HOST:-127.0.0.1}"
PORT="${VOICE_GW_PORT:-28571}"
HEALTH="http://$HOST:$PORT/__voice_gw_health"

if curl -sf -m 2 "$HEALTH" >/dev/null 2>&1; then
  exit 0
fi

if [ -f "$DIR/gateway.pid" ]; then
  OLD_PID="$(cat "$DIR/gateway.pid" 2>/dev/null || true)"
  if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
    kill "$OLD_PID" 2>/dev/null || true
    sleep 0.3
  fi
fi

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is required (pkg install nodejs or install Node 18+)." >&2
  exit 1
fi

if command -v setsid >/dev/null 2>&1; then
  setsid nohup node "$DIR/voice-gateway.js" >> "$DIR/gateway.out" 2>&1 < /dev/null &
else
  nohup node "$DIR/voice-gateway.js" >> "$DIR/gateway.out" 2>&1 < /dev/null &
fi
echo $! > "$DIR/gateway.pid"
chmod 600 "$DIR/gateway.pid" 2>/dev/null || true

for _ in $(seq 1 30); do
  if curl -sf -m 2 "$HEALTH" >/dev/null 2>&1; then
    exit 0
  fi
  sleep 0.25
done

echo "gateway did not become healthy; see $DIR/gateway.log and $DIR/gateway.out" >&2
exit 1
