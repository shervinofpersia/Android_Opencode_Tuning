#!/usr/bin/env bash
# Terminux Charcoal — OpenCode TUI theme installer.
# Safe to re-run. Copies the theme JSON into the OpenCode themes directory.
# It never overwrites your tui.json unless you explicitly pass --set-theme.
#
# Usage:
#   bash install.sh              install theme file, print tui.json snippet
#   bash install.sh --set-theme  also merge "theme" into tui.json (with backup)
#   bash install.sh --uninstall  remove the installed theme file
set -eu

MODE="install"
for a in "$@"; do
  case "$a" in
    --set-theme) MODE="set-theme" ;;
    --uninstall) MODE="uninstall" ;;
    -h|--help)
      cat <<'EOF'
Usage: bash install.sh [--set-theme|--uninstall]

  (no flag)     Copy terminux-charcoal.json to
                ${XDG_CONFIG_HOME:-$HOME/.config}/opencode/themes/
                and print the tui.json snippet to add yourself.
  --set-theme   Same, plus merge {"theme": "Terminux Charcoal"} into
                tui.json. An existing tui.json is backed up first
                (tui.json.bak-<timestamp>) and other keys are kept.
                Requires python3 for a safe JSON merge.
  --uninstall   Remove the installed theme file (tui.json is left alone;
                remove the "theme" key yourself if you added it).
EOF
      exit 0 ;;
    *) printf 'unknown option: %s (try --help)\n' "$a" >&2; exit 2 ;;
  esac
done

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THEME_SRC="$SRC/terminux-charcoal.json"
CFG="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
THEMES_DIR="$CFG/themes"
THEME_DST="$THEMES_DIR/terminux-charcoal.json"
TUI_JSON="$CFG/tui.json"
THEME_NAME="Terminux Charcoal"

say() { printf '\033[36m[terminux-charcoal]\033[0m %s\n' "$*"; }
err() { printf '\033[31m[terminux-charcoal]\033[0m %s\n' "$*" >&2; }

if [ "$MODE" = "uninstall" ]; then
  if [ -f "$THEME_DST" ]; then
    rm -f "$THEME_DST"
    say "removed $THEME_DST"
  else
    say "nothing to remove: $THEME_DST does not exist"
  fi
  say "note: $TUI_JSON was not touched; remove its \"theme\" key manually if needed."
  exit 0
fi

[ -f "$THEME_SRC" ] || { err "missing $THEME_SRC"; exit 1; }

mkdir -p "$THEMES_DIR"
if [ -f "$THEME_DST" ] && cmp -s "$THEME_SRC" "$THEME_DST"; then
  say "theme already up to date: $THEME_DST"
else
  if [ -f "$THEME_DST" ]; then
    BACKUP="$THEME_DST.bak-$(date +%Y%m%d-%H%M%S)"
    cp "$THEME_DST" "$BACKUP"
    say "existing theme backed up to $BACKUP"
  fi
  cp "$THEME_SRC" "$THEME_DST"
  say "installed theme -> $THEME_DST"
fi

if [ "$MODE" = "set-theme" ]; then
  command -v python3 >/dev/null 2>&1 || {
    err "--set-theme needs python3 for a safe JSON merge; add the snippet manually instead."
    exit 1
  }
  if [ -f "$TUI_JSON" ]; then
    BACKUP="$TUI_JSON.bak-$(date +%Y%m%d-%H%M%S)"
    cp "$TUI_JSON" "$BACKUP"
    say "existing tui.json backed up to $BACKUP"
  fi
  THEME_NAME="$THEME_NAME" TUI_JSON="$TUI_JSON" python3 - <<'PY'
import json, os, sys

path = os.environ["TUI_JSON"]
data = {}
if os.path.exists(path):
    with open(path, encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except json.JSONDecodeError as exc:
            sys.exit(f"tui.json is not valid JSON ({exc}); fix it or merge manually")
    if not isinstance(data, dict):
        sys.exit("tui.json top level is not a JSON object; merge manually")
data["theme"] = os.environ["THEME_NAME"]
with open(path, "w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"[terminux-charcoal] theme set in {path}")
PY
else
  say "your tui.json was NOT modified. Add this key to $TUI_JSON"
  say "(create the file if it does not exist, or merge into the existing object):"
  printf '\n  {"theme": "%s"}\n\n' "$THEME_NAME"
  say "or re-run with --set-theme to merge it automatically (backup first)."
fi

say "done. Restart OpenCode (or reopen the TUI) to load the theme."
say "if your OpenCode build lists themes by file name, pick: terminux-charcoal"
