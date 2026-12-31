#!/usr/bin/env bash
# opencode-watchdog — keep your local backends alive.
#
# Reads a user-edited services.conf (one service per line):
#   name | health-check | start-command
# For each service: if the health check passes, do nothing; if it fails,
# start the service detached with setsid so restarting OpenCode (or closing
# the terminal that launched it) does not kill the child.
#
# Designed to run from cron every 5 minutes, and once at server start via
# start-backends.sh. Safe to run by hand any time; a lock prevents two
# overlapping runs from double-starting a service.
#
# Usage:
#   watchdog.sh [--dry-run] [--check] [--wait SECONDS] [--config FILE]
#     --dry-run   print what would be started, start nothing
#     --check     only report up/down status, start nothing (exit 1 if any down)
#     --wait N    after starting a service, poll its health up to N seconds
#     --config F  use F instead of the default services.conf
#
# Environment overrides:
#   OPENCODE_CONFIG_DIR     default: ${XDG_CONFIG_HOME:-$HOME/.config}/opencode
#   WATCHDOG_SERVICES_CONF  default: $OPENCODE_CONFIG_DIR/watchdog/services.conf
#   WATCHDOG_LOG_DIR        default: $OPENCODE_CONFIG_DIR/logs
set -u

CFG="${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}"
CONF="${WATCHDOG_SERVICES_CONF:-$CFG/watchdog/services.conf}"
LOG_DIR="${WATCHDOG_LOG_DIR:-$CFG/logs}"
LOG_FILE="$LOG_DIR/watchdog.log"
DRY_RUN=0
CHECK_ONLY=0
WAIT_SECS=0

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --check) CHECK_ONLY=1 ;;
    --wait) shift; WAIT_SECS="${1:-0}" ;;
    --config) shift; CONF="${1:-$CONF}" ;;
    -h|--help)
      sed -n '2,26p' "$0" | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *) printf 'unknown option: %s (try --help)\n' "$1" >&2; exit 2 ;;
  esac
  shift
done

mkdir -p "$LOG_DIR"

log() {
  local line
  line="$(date '+%Y-%m-%d %H:%M:%S') $*"
  printf '%s\n' "$line"
  # Keep the log bounded: rotate once past ~1 MiB.
  if [ -f "$LOG_FILE" ] && [ "$(wc -c <"$LOG_FILE" 2>/dev/null || echo 0)" -gt 1048576 ]; then
    mv -f "$LOG_FILE" "$LOG_FILE.1" 2>/dev/null || true
  fi
  printf '%s\n' "$line" >>"$LOG_FILE" 2>/dev/null || true
}

trim() {
  local s="$1"
  s="${s#"${s%%[![:space:]]*}"}"
  s="${s%"${s##*[![:space:]]}"}"
  printf '%s' "$s"
}

# health_ok <spec> — spec is one of:
#   http://127.0.0.1:PORT/path   (any http/https URL; curl, 5s timeout)
#   tcp:HOST:PORT                (TCP connect; nc if present, else /dev/tcp)
#   PORT                         (bare number = tcp:127.0.0.1:PORT)
#   none                         (no probe; treated as always down, so the
#                                 start command must be idempotent itself)
health_ok() {
  local spec="$1" host port
  case "$spec" in
    http://*|https://*)
      command -v curl >/dev/null 2>&1 || return 1
      curl -fsS -m 5 -o /dev/null "$spec" 2>/dev/null
      ;;
    tcp:*)
      host="${spec#tcp:}"; port="${host##*:}"; host="${host%:*}"
      tcp_ok "$host" "$port"
      ;;
    ''|*[!0-9]*)
      return 1 ;;
    *)
      tcp_ok "127.0.0.1" "$spec"
      ;;
  esac
}

tcp_ok() {
  local host="$1" port="$2"
  if command -v nc >/dev/null 2>&1; then
    nc -z -w 3 "$host" "$port" >/dev/null 2>&1
  else
    # bash built-in TCP probe (works in Termux bash too)
    (exec 3<>"/dev/tcp/$host/$port") >/dev/null 2>&1
  fi
}

start_service() {
  local name="$1" cmd="$2"
  local svc_log="$LOG_DIR/$name.log"
  if [ "$DRY_RUN" = 1 ]; then
    log "[dry-run] would start $name: $cmd"
    return 0
  fi
  log "starting $name: $cmd"
  # setsid: new session, so OpenCode/terminal restarts don't signal the child.
  # Output goes to a per-service log; stdin is detached.
  if command -v setsid >/dev/null 2>&1; then
    setsid bash -c "$cmd" >>"$svc_log" 2>&1 </dev/null &
  else
    nohup bash -c "$cmd" >>"$svc_log" 2>&1 </dev/null &
  fi
  log "started $name (launcher pid $!, output: $svc_log)"
}

wait_healthy() {
  local name="$1" spec="$2" waited=0
  [ "$WAIT_SECS" -gt 0 ] 2>/dev/null || return 0
  [ "$spec" = "none" ] && return 0
  while [ "$waited" -lt "$WAIT_SECS" ]; do
    if health_ok "$spec"; then
      log "$name healthy after ~${waited}s"
      return 0
    fi
    sleep 2
    waited=$((waited + 2))
  done
  log "WARNING: $name still not healthy after ${WAIT_SECS}s (check $LOG_DIR/$name.log)"
  return 1
}

if [ ! -f "$CONF" ]; then
  log "no services file at $CONF — nothing to do (run install.sh, then edit it)"
  exit 0
fi

# Single-instance lock so a slow cron run and a manual run can't race.
# --check/--dry-run are read-only, so they don't need the lock.
if [ "$DRY_RUN" = 0 ] && [ "$CHECK_ONLY" = 0 ] && command -v flock >/dev/null 2>&1; then
  exec 9>"$LOG_DIR/.watchdog.lock"
  if ! flock -n 9; then
    log "another watchdog run is in progress; exiting"
    exit 0
  fi
fi

down=0
seen=0
# IFS='|' with three vars: the start command keeps any '|' of its own.
while IFS='|' read -r raw_name raw_health raw_cmd || [ -n "${raw_name:-}" ]; do
  name="$(trim "${raw_name:-}")"
  case "$name" in ''|'#'*) continue ;; esac
  health="$(trim "${raw_health:-}")"
  cmd="$(trim "${raw_cmd:-}")"
  seen=$((seen + 1))

  if [ -z "$cmd" ]; then
    log "WARNING: $name has no start command in $CONF; skipping"
    down=$((down + 1))
    continue
  fi

  if [ "$health" != "none" ] && health_ok "$health"; then
    log "ok: $name ($health)"
    continue
  fi

  down=$((down + 1))
  if [ "$CHECK_ONLY" = 1 ]; then
    log "DOWN: $name ($health)"
    continue
  fi
  log "down: $name ($health) — restarting"
  start_service "$name" "$cmd"
  [ "$DRY_RUN" = 1 ] || wait_healthy "$name" "$health" || true
done <"$CONF"

if [ "$seen" = 0 ]; then
  log "no services defined in $CONF (all lines commented?) — nothing to do"
  exit 0
fi

if [ "$CHECK_ONLY" = 1 ] && [ "$down" -gt 0 ]; then
  exit 1
fi
exit 0
