# opencode-watchdog — زنده نگه‌داشتن بک‌اندهای محلی

If your OpenCode setup depends on local helper services (a proxy, a small
API server, a worker…) they tend to die quietly: Android kills background
processes, the terminal closes, the server restarts and takes its children
with it. This setup is the generic pattern that fixes that:

- **`watchdog.sh`** — run from cron every 5 minutes. For each service in
  `services.conf` it probes health (HTTP URL or TCP port); only if the
  probe fails does it (re)start the service, detached with `setsid` so an
  OpenCode/terminal restart doesn't signal the child.
- **`start-backends.sh`** — run once when your OpenCode server starts. Same
  checks, but waits for each started service to become healthy before
  returning, so the server doesn't race ahead of its backends. Already-up
  services are left untouched.
- **`services.conf`** — the only file you edit. One line per service:
  `name | health-check | start-command`.

Everything is plain bash + `curl`/`nc` (with a bash `/dev/tcp` fallback),
no dependencies, works in Termux and on desktop Linux.

## Install

```bash
bash install.sh          # scripts only; prints the crontab line
bash install.sh --cron   # scripts + adds the 5-minute cron entry
```

Scripts land in `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/watchdog/`,
logs in `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/logs/`. An existing
`services.conf` is never overwritten. **Your crontab is not touched unless
you pass `--cron`** (and even then, re-running won't duplicate the entry).

The cron line it adds/prints:

```cron
*/5 * * * * $HOME/.config/opencode/watchdog/watchdog.sh >>$HOME/.config/opencode/logs/watchdog-cron.log 2>&1 # opencode-watchdog
```

(With your real `$HOME` expanded.) On Termux, make sure a cron daemon is
actually running — e.g. `pkg install cronie` plus termux-services so
`crond` survives restarts — and hold a wake-lock if Android aggressively
kills background work on your device.

## Configure

Edit `~/.config/opencode/watchdog/services.conf`:

```ini
# name     | health-check               | start-command
my-api     | http://127.0.0.1:8080/health | $HOME/bin/my-api-server --port 8080
my-proxy   | 1080                         | $HOME/bin/my-proxy --listen 127.0.0.1:1080
my-worker  | tcp:127.0.0.1:9000           | cd $HOME/my-worker && ./run.sh
```

Health-check forms: `http(s)://…` URL (curl, 5 s timeout), `tcp:HOST:PORT`,
a bare `PORT` (= `tcp:127.0.0.1:PORT`), or `none` (no probe — the start
command then runs on every pass and **must be idempotent itself**; prefer a
real probe).

The start command should run the service in the **foreground**; the
watchdog detaches it (`setsid`, stdin closed, output appended to
`logs/<name>.log`). It may contain `|` pipes.

Then test before trusting cron:

```bash
~/.config/opencode/watchdog/watchdog.sh --dry-run   # what would start?
~/.config/opencode/watchdog/watchdog.sh --check     # up/down report only
~/.config/opencode/watchdog/start-backends.sh       # bring everything up now
```

Hook `start-backends.sh` into however you launch OpenCode, e.g.:

```bash
"$HOME/.config/opencode/watchdog/start-backends.sh"
opencode serve
```

## How it behaves

- **Restart only if down.** A passing health probe means "leave it alone" —
  no duplicate processes, no needless restarts.
- **Detached children.** `setsid` puts each backend in its own session, so
  restarting OpenCode or closing the launching terminal doesn't kill it.
- **No races.** A `flock` lock makes overlapping runs (cron + manual) safe;
  the second run exits quietly.
- **Logs.** `logs/watchdog.log` records every check/decision (rotated once
  past ~1 MiB); each service's own output goes to `logs/<name>.log`.
- **No-op by default.** The shipped `services.conf` is all comments;
  nothing runs until you define a service.

## Safety notes

- `services.conf` is **code**: every start command runs as your user, every
  5 minutes, unattended. Only put commands you wrote and trust in it, and
  never paste a `services.conf` from someone else without reading it.
- Keep secrets out of `services.conf` where you can (read them from the
  environment or a `chmod 600` file your service loads itself). The
  installer creates it with mode `600`; keep it that way.
- Cron runs with a minimal `PATH` and no shell profile: use absolute paths
  or `$HOME/...` in start commands, and set any needed env vars inline
  (`FOO=bar $HOME/bin/server`).
- Health probes should point at `127.0.0.1` — probing a remote URL makes
  the watchdog restart your local service whenever the network blips.
- A service that crash-loops will be restarted every 5 minutes forever.
  Check `logs/<name>.log` if `watchdog.log` shows repeated restarts, and
  fix the root cause instead of letting it spin.
- The watchdog never kills anything. To stop a backend, kill it yourself
  and comment out its line, or it will be revived within 5 minutes.

## Files

| File | Purpose |
|---|---|
| `watchdog.sh` | Health-check + restart engine (`--dry-run`, `--check`, `--wait`, `--config`) |
| `start-backends.sh` | Server-start wrapper: same engine, waits for health |
| `services.conf.example` | Commented template; copied to `services.conf` on install |
| `install.sh` | Idempotent installer (`--cron`, `--uninstall`, `--help`) |

Environment overrides: `OPENCODE_CONFIG_DIR`, `WATCHDOG_SERVICES_CONF`,
`WATCHDOG_LOG_DIR`.

## Uninstall

```bash
bash install.sh --uninstall
```

Removes the installed scripts and the cron entry; keeps `services.conf`
and logs, and does not stop already-running backends.
