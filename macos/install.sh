#!/bin/bash
# Installs the Fifine A6 LED watcher as a macOS LaunchAgent (runs at login).
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.fifine-led"
LABEL="com.fifine.led-off"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"

if ! command -v brew >/dev/null; then
  echo "Homebrew is required: https://brew.sh" >&2
  exit 1
fi

echo "==> Installing libusb"
brew list libusb >/dev/null 2>&1 || brew install libusb

echo "==> Copying scripts to $DEST"
mkdir -p "$DEST"
cp "$SRC/fifine.py" "$SRC/unmute.py" "$SRC/watch.py" "$DEST/"

echo "==> Creating Python environment"
[ -x "$DEST/venv/bin/python" ] || python3 -m venv "$DEST/venv"
"$DEST/venv/bin/pip" install -q --upgrade pyusb

echo "==> Installing LaunchAgent"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key><string>$LABEL</string>
    <key>ProgramArguments</key>
    <array>
        <string>$DEST/venv/bin/python</string>
        <string>$DEST/watch.py</string>
    </array>
    <key>WorkingDirectory</key><string>$DEST</string>
    <key>RunAtLoad</key><true/>
    <key>KeepAlive</key><true/>
    <key>StandardOutPath</key><string>$DEST/watch.log</string>
    <key>StandardErrorPath</key><string>$DEST/watch.log</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"

echo
echo "Done. Plug in the mic (or replug it), then press its mute button within 2 minutes."
echo "Log: $DEST/watch.log"
