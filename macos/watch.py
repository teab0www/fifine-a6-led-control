#!/usr/bin/env python3
"""Background watcher (run by launchd).

When the mic is plugged in (or at login if it already is), shows a
notification asking you to press the mute button, then sends the USB
"unmute" command every second for WINDOW seconds. As soon as you press
mute (LEDs off), the next command unmutes the mic and the LEDs stay off.
"""
import subprocess
import time

from fifine import find_mic, send_unmute

WINDOW = 120  # seconds after plug-in during which the button press is caught
POLL = 2      # seconds between plug-in checks


def notify(msg):
    subprocess.run(
        ["osascript", "-e", f'display notification "{msg}" with title "Fifine mic"'],
        check=False,
    )


def unmute_window():
    notify("Press the mute button to turn the RGB off.")
    end = time.time() + WINDOW
    while time.time() < end:
        mic = find_mic()
        if mic is None:  # unplugged during the window
            return
        try:
            send_unmute(mic)
        except Exception as e:
            print("send failed:", e, flush=True)
        time.sleep(1)


def main():
    was_present = False
    while True:
        present = find_mic() is not None
        if present and not was_present:
            print(time.strftime("%Y-%m-%d %H:%M:%S"), "mic plugged in", flush=True)
            unmute_window()
        was_present = present
        time.sleep(POLL)


if __name__ == "__main__":
    main()
