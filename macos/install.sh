#!/bin/bash
# Installs the Fifine A6 unmute script and an Apple Shortcut that runs it.
# Nothing runs in the background: you trigger it yourself after pressing mute.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.fifine-led"
SHORTCUT_NAME="Fifine LEDs Off"

if ! command -v brew >/dev/null; then
  echo "Homebrew is required: https://brew.sh" >&2
  exit 1
fi

echo "==> Installing libusb"
brew list libusb >/dev/null 2>&1 || brew install libusb

echo "==> Copying scripts to $DEST"
mkdir -p "$DEST"
cp "$SRC/fifine.py" "$SRC/unmute.py" "$DEST/"

echo "==> Creating Python environment"
[ -x "$DEST/venv/bin/python" ] || python3 -m venv "$DEST/venv"
"$DEST/venv/bin/pip" install -q --upgrade pyusb

echo "==> Building the Apple Shortcut"
TMP="$(mktemp -d)"
"$DEST/venv/bin/python" "$SRC/make_shortcut.py" "$DEST" "$TMP/unsigned.shortcut" >/dev/null
shortcuts sign --mode anyone --input "$TMP/unsigned.shortcut" --output "$TMP/$SHORTCUT_NAME.shortcut" 2>/dev/null
open "$TMP/$SHORTCUT_NAME.shortcut"

cat <<EOF

Done. The Shortcuts app opened: click "Add Shortcut".

One-time setup in Shortcuts:
  - Shortcuts > Settings > Advanced > enable "Allow Running Scripts"
  - Optional: open the shortcut > (i) > Add Keyboard Shortcut

Use: press the mic's mute button (LEDs off), then run "$SHORTCUT_NAME".
Terminal alternative: $DEST/venv/bin/python $DEST/unmute.py
EOF
