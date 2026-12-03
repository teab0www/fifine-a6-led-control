#!/usr/bin/env python3
"""One-shot: press the mic's mute button first (LEDs off), then run this."""
import sys

from fifine import send_unmute

try:
    send_unmute()
    print("Unmute sent. The mic is live and the LEDs should stay off.")
except Exception as e:
    print(f"Failed: {e}", file=sys.stderr)
    sys.exit(1)
