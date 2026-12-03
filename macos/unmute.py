#!/usr/bin/env python3
"""Press the mic's mute button first (LEDs off), then run this.

Sends the USB "unmute" command once: the mic is live again, the LEDs stay off.
Pass --notify to show a macOS notification with the result (used by the
Apple Shortcut).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fifine import send_unmute  # noqa: E402


def notify(msg):
    if "--notify" in sys.argv:
        subprocess.run(
            ["osascript", "-e", f'display notification "{msg}" with title "Fifine mic"'],
            check=False,
        )


try:
    send_unmute()
    print("Unmute sent. The mic is live and the LEDs should stay off.")
    notify("Mic unmuted, LEDs stay off.")
except Exception as e:
    print(f"Failed: {e}", file=sys.stderr)
    notify(f"Failed: {e}".replace('"', "'"))
    sys.exit(1)
