#!/usr/bin/env bash
# start-backends — bring local backends up when the OpenCode server starts.
#
# Thin wrapper around watchdog.sh: same services.conf, same health checks,
# but it waits (default 30s per service) for each started service to become
# healthy, so the server doesn't race ahead of its backends. Services that
# are already up are left untouched, so running this on every server start
# is safe.
#
# Usage: start-backends.sh [--dry-run] [--wait SECONDS] [--config FILE]
#   (extra arguments are passed through to watchdog.sh)
#
# Hook it into however you launch OpenCode, e.g. in your start script:
#   "$HOME/.config/opencode/watchdog/start-backends.sh"
#   opencode serve ...
# Or from a shell profile / Termux boot script. Children are started with
# setsid by watchdog.sh, so restarting OpenCode won't kill them; the cron
# watchdog (every 5 min) revives anything that dies later.
set -eu

WAIT_SECS=30
PASS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --wait) shift; WAIT_SECS="${1:-30}" ;;
    -h|--help)
      sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *) PASS+=("$1") ;;
  esac
  shift
done

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CFG="${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}"

if [ -x "$SELF_DIR/watchdog.sh" ]; then
  WATCHDOG="$SELF_DIR/watchdog.sh"
elif [ -x "$CFG/watchdog/watchdog.sh" ]; then
  WATCHDOG="$CFG/watchdog/watchdog.sh"
else
  printf 'start-backends: watchdog.sh not found next to this script or in %s/watchdog/\n' "$CFG" >&2
  printf 'run install.sh first.\n' >&2
  exit 1
fi

exec bash "$WATCHDOG" --wait "$WAIT_SECS" "${PASS[@]+"${PASS[@]}"}"
