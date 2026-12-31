#!/usr/bin/env bash
# opencode-watchdog installer.
# Safe to re-run. Installs watchdog.sh + start-backends.sh into
#   ${XDG_CONFIG_HOME:-$HOME/.config}/opencode/watchdog/
# and creates services.conf there if you don't have one yet (an existing
# services.conf is NEVER overwritten).
#
# Your crontab is NOT touched unless you pass --cron.
#
# Usage:
#   bash install.sh            install scripts, print the crontab line
#   bash install.sh --cron     also add the 5-minute cron entry (idempotent)
#   bash install.sh --uninstall  remove scripts + cron entry (keeps
#                              services.conf and logs)
set -eu

MODE="install"
for a in "$@"; do
  case "$a" in
    --cron) MODE="cron" ;;
    --uninstall) MODE="uninstall" ;;
    -h|--help)
      cat <<'EOF'
Usage: bash install.sh [--cron|--uninstall]

  (no flag)     Install watchdog.sh + start-backends.sh into
                ${XDG_CONFIG_HOME:-$HOME/.config}/opencode/watchdog/,
                create services.conf if missing, and print the crontab
                line for you to add yourself.
  --cron        Same, plus add the every-5-minutes entry to your crontab
                (skipped if already present).
  --uninstall   Remove the installed scripts and the cron entry.
                services.conf and logs are kept.
EOF
      exit 0 ;;
    *) printf 'unknown option: %s (try --help)\n' "$a" >&2; exit 2 ;;
  esac
done

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CFG="${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}"
DEST="$CFG/watchdog"
LOG_DIR="$CFG/logs"
CRON_MARKER="# opencode-watchdog"
CRON_LINE="*/5 * * * * $DEST/watchdog.sh >>$LOG_DIR/watchdog-cron.log 2>&1 $CRON_MARKER"

say() { printf '\033[36m[opencode-watchdog]\033[0m %s\n' "$*"; }
err() { printf '\033[31m[opencode-watchdog]\033[0m %s\n' "$*" >&2; }

if [ "$MODE" = "uninstall" ]; then
  rm -f "$DEST/watchdog.sh" "$DEST/start-backends.sh" "$DEST/services.conf.example"
  say "removed scripts from $DEST (services.conf and logs kept)"
  if command -v crontab >/dev/null 2>&1 && crontab -l 2>/dev/null | grep -Fq "$CRON_MARKER"; then
    crontab -l 2>/dev/null | grep -Fv "$CRON_MARKER" | crontab -
    say "removed watchdog entry from crontab"
  fi
  say "note: already-running backends were not stopped."
  exit 0
fi

for f in watchdog.sh start-backends.sh services.conf.example; do
  [ -f "$SRC/$f" ] || { err "missing $SRC/$f"; exit 1; }
done

mkdir -p "$DEST" "$LOG_DIR"
cp "$SRC/watchdog.sh" "$DEST/watchdog.sh"
cp "$SRC/start-backends.sh" "$DEST/start-backends.sh"
cp "$SRC/services.conf.example" "$DEST/services.conf.example"
chmod +x "$DEST/watchdog.sh" "$DEST/start-backends.sh"
say "installed scripts -> $DEST/"

if [ -f "$DEST/services.conf" ]; then
  say "keeping your existing $DEST/services.conf (not overwritten)"
else
  cp "$SRC/services.conf.example" "$DEST/services.conf"
  chmod 600 "$DEST/services.conf"
  say "created $DEST/services.conf — edit it and uncomment your services"
fi

if [ "$MODE" = "cron" ]; then
  if ! command -v crontab >/dev/null 2>&1; then
    err "crontab not found. Install cron (Termux: pkg install cronie) or add this line manually:"
    printf '\n  %s\n\n' "$CRON_LINE"
    exit 1
  fi
  if crontab -l 2>/dev/null | grep -Fq "$CRON_MARKER"; then
    say "cron entry already present; leaving crontab unchanged"
  else
    { crontab -l 2>/dev/null || true; printf '%s\n' "$CRON_LINE"; } | crontab -
    say "added cron entry (every 5 minutes)"
  fi
  say "make sure a cron daemon is actually running (Termux: crond,"
  say "ideally via termux-services so it survives restarts), and keep a"
  say "wake-lock if Android kills background work on your device."
else
  say "crontab NOT modified. To run the watchdog every 5 minutes, either"
  say "re-run with --cron, or add this line yourself (crontab -e):"
  printf '\n  %s\n\n' "$CRON_LINE"
fi

say "next steps:"
say "  1. edit $DEST/services.conf"
say "  2. test:  $DEST/watchdog.sh --dry-run"
say "  3. hook $DEST/start-backends.sh into your OpenCode start script"
say "logs: $LOG_DIR/watchdog.log (+ one <name>.log per service)"
