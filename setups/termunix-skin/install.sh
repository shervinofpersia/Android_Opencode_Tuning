#!/usr/bin/env bash
# Install the Termunix GUI skin plugin into the OpenCode config dir.
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}/plugins/termunix"

mkdir -p "$DEST"
cp "$SRC_DIR/gui-experimental.cjs" "$SRC_DIR/package.json" "$DEST/"

echo "Installed to $DEST"
echo "Add the plugin to your OpenCode config, e.g.:"
echo '  "plugin": ["./plugins/termunix"]'
echo "Then restart OpenCode."
