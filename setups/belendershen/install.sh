#!/usr/bin/env bash
# belendershen setup installer.
# Builds the BelenderSHEN headless 3D engine (Rust) from source and installs
# the binary + the belendershen OpenCode skill. Safe to re-run.
#
# Source resolution, in order:
#   1. $BELENDERSHEN_SRC          existing source tree
#   2. $HOME/dev/belendershen     default location
#   3. $BELENDERSHEN_REPO         git URL to clone into $BELENDERSHEN_SRC
#                                 (default: https://github.com/shervinofpersia/belendershen)
#      (only used when the source tree is missing)
#
# Usage:
#   bash install.sh              build + install binary and skill
#   bash install.sh --check      report status only, build nothing
#   bash install.sh --skill-only install only the OpenCode skill
#   bash install.sh --uninstall  remove installed binary + skill (source kept)
#
# Env:
#   BELENDERSHEN_SRC       source tree      (default: $HOME/dev/belendershen)
#   BELENDERSHEN_REPO      git URL to clone when source is missing
#                          (default: https://github.com/shervinofpersia/belendershen)
#   BELENDERSHEN_BIN_DIR   binary install dir (default: $HOME/.local/bin)
set -eu

MODE="install"
for a in "$@"; do
  case "$a" in
    --check) MODE="check" ;;
    --skill-only) MODE="skill" ;;
    --uninstall) MODE="uninstall" ;;
    -h|--help)
      cat <<'EOF'
Usage: bash install.sh [--check|--skill-only|--uninstall]

  (no flag)     Build BelenderSHEN from source (cargo build --release),
                install the binary to ${BELENDERSHEN_BIN_DIR:-$HOME/.local/bin}
                and the skill to your OpenCode skills directory.
  --check       Print source/toolchain/binary status; change nothing.
  --skill-only  Install only the OpenCode skill.
  --uninstall   Remove the installed binary and skill. Source is kept.

Source: $BELENDERSHEN_SRC (default $HOME/dev/belendershen), or cloned from
$BELENDERSHEN_REPO when missing. Requires Rust >= 1.82 (Termux: pkg install rust).
EOF
      exit 0 ;;
    *) printf 'unknown option: %s (try --help)\n' "$a" >&2; exit 2 ;;
  esac
done

SRC="${BELENDERSHEN_SRC:-$HOME/dev/belendershen}"
BIN_DIR="${BELENDERSHEN_BIN_DIR:-$HOME/.local/bin}"
SKILL_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/belendershen"
SETUP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$SETUP_DIR/../../skills/belendershen"

say(){ printf '[belendershen] %s\n' "$*"; }
err(){ printf '[belendershen] %s\n' "$*" >&2; }

install_skill(){
  if [ -f "$SKILL_SRC/SKILL.md" ]; then
    mkdir -p "$SKILL_DIR"
    cp -a "$SKILL_SRC/." "$SKILL_DIR/"
    rm -f "$SKILL_DIR/README.md"
    say "skill installed -> $SKILL_DIR/SKILL.md"
  else
    err "skill source not found next to this setup ($SKILL_SRC); skipping skill"
  fi
}

case "$MODE" in
  check)
    say "source: $SRC $([ -f "$SRC/Cargo.toml" ] && echo '(found)' || echo '(missing)')"
    say "cargo:  $(command -v cargo || echo 'missing (Termux: pkg install rust)')"
    say "binary: $(command -v belendershen || echo 'not on PATH')"
    say "skill:  $([ -f "$SKILL_DIR/SKILL.md" ] && echo "$SKILL_DIR" || echo 'not installed')"
    exit 0 ;;
  skill)
    install_skill
    exit 0 ;;
  uninstall)
    rm -f "$BIN_DIR/belendershen"
    rm -rf "$SKILL_DIR"
    say "removed binary + skill (source kept at $SRC)"
    exit 0 ;;
esac

if [ ! -f "$SRC/Cargo.toml" ]; then
  BELENDERSHEN_REPO="${BELENDERSHEN_REPO:-https://github.com/shervinofpersia/belendershen}"
  if [ -n "$BELENDERSHEN_REPO" ]; then
    say "cloning $BELENDERSHEN_REPO -> $SRC"
    git clone "$BELENDERSHEN_REPO" "$SRC"
  else
    err "BelenderSHEN source not found at $SRC"
    err "set BELENDERSHEN_SRC to your checkout, or BELENDERSHEN_REPO to a git URL to clone"
    exit 1
  fi
fi

command -v cargo >/dev/null 2>&1 || {
  err "cargo not found. Install Rust >= 1.82 first (Termux: pkg install rust)"
  exit 1
}

say "building release binary in $SRC (first build can take a while)..."
(cd "$SRC" && cargo build --release)

mkdir -p "$BIN_DIR"
cp "$SRC/target/release/belendershen" "$BIN_DIR/belendershen"
chmod +x "$BIN_DIR/belendershen"
say "binary installed -> $BIN_DIR/belendershen"

install_skill

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) say "note: $BIN_DIR is not on your PATH; add it to your shell rc" ;;
esac
say "verify: belendershen version && belendershen spec | head"
say "restart OpenCode / start a new session so the skill becomes available."
