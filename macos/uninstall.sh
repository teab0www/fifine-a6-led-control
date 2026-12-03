#!/bin/bash
# Removes the Fifine A6 LED watcher.
set -u
LABEL="com.fifine.led-off"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
rm -rf "$HOME/.fifine-led"
echo "Uninstalled. (libusb from Homebrew was left in place: 'brew uninstall libusb' to remove it.)"
