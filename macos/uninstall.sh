#!/bin/bash
# Removes the Fifine A6 unmute script.
set -u
rm -rf "$HOME/.fifine-led"
# Older versions installed a background LaunchAgent: remove it if present.
launchctl bootout "gui/$(id -u)/com.fifine.led-off" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/com.fifine.led-off.plist"
echo "Uninstalled."
echo "Delete the \"Fifine LEDs Off\" shortcut in the Shortcuts app yourself."
echo "(libusb from Homebrew was left in place: 'brew uninstall libusb' to remove it.)"
