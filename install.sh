#!/usr/bin/env bash
# Install focus-timer: symlinks 'focus' to /usr/local/bin

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="/usr/local/bin/focus"

if [ -L "$TARGET" ]; then
    echo "Updating symlink: $TARGET"
    sudo ln -sf "$SCRIPT_DIR/focus" "$TARGET"
elif [ -e "$TARGET" ]; then
    echo "Error: $TARGET already exists and is not a symlink. Remove it manually."
    exit 1
else
    echo "Installing: $TARGET -> $SCRIPT_DIR/focus"
    sudo ln -s "$SCRIPT_DIR/focus" "$TARGET"
fi

echo "Done. Try: focus 25"
