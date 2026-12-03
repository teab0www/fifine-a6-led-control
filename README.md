# Fifine A6 (A6V A6T) LED control

Turn off the always-on RGB lighting of the **Fifine A6 / A6T / A6V** USB microphone while keeping the mic working. On macOS it's a small script you run from an **Apple Shortcut** (or a keyboard shortcut). Nothing runs in the background.

## Daily use (after setup)

1. **Plug in the mic.** The LEDs are on.
2. **Press the mute button on the mic.** The LEDs turn off and the mic is muted for now.
3. **Run the "Fifine LEDs Off" shortcut** (from the Shortcuts app, the menu bar, Spotlight, or your keyboard shortcut).
4. A notification says *"Mic unmuted, LEDs stay off"*. **The mic is live and the LEDs stay off.**

The LEDs stay off until you press the mute button again or unplug the mic. Then just repeat steps 2–3.

> Order matters: press the button **first**, then run the shortcut. Running the shortcut alone does nothing to the LEDs. See [How it works](#how-it-works) and [Findings](#findings-and-dead-ends) for why.

## Why

The Fifine A6 series has built-in RGB lighting that you can't switch off. Fifine's own documentation says the A6T's light mode "cannot be changed by any button on the mic or any app on the computer". The only way to make the lights go dark is the **mute button**, but that also mutes the mic.

## How it works

The mic has two states that the button always changes together:

| | Mic | LEDs |
|---|---|---|
| Button: unmuted | live | **on** |
| Button: muted | muted | off |
| **Button mute + USB unmute** | **live** | **off** |

The mute state can also be changed **over USB**, and the firmware doesn't touch the LEDs when it changes that way. So:

1. Press the physical **mute button**. The LEDs turn off and the mic is muted.
2. Send the **"unmute" command over USB**. The mic is live again and the LEDs **stay off**.

Nothing is reprogrammed on the mic and nothing is permanent. The LEDs stay off until you press the button again or unplug the mic.

The command is a standard HID `SET_REPORT` (Output report, ID 0) sent to interface 3:

```python
import usb.core
mic = usb.core.find(idVendor=0x3142, idProduct=0xa601)
mic.ctrl_transfer(
    0x21, 9, 0x0200, 3,
    bytes.fromhex("a5 5a 8e 03 01 00 00 16").ljust(256, b"\0"),
)
```

### Credit

All credit for the trick goes to YouTube user **@indipoint**, who posted this workaround and the USB command in a YouTube comment. Thank you for the hint! This repo only packages it for macOS and documents what we found while trying to automate it.

## macOS setup

Requirements: [Homebrew](https://brew.sh) and Python 3.

```bash
git clone https://github.com/teab0www/fifine-a6-led-control.git
cd fifine-a6-led-control
./macos/install.sh
```

The installer:
- installs `libusb` with Homebrew,
- copies the scripts to `~/.fifine-led/` with their own Python virtualenv (`pyusb`),
- builds an Apple Shortcut called **"Fifine LEDs Off"** and opens it in the Shortcuts app. Click **Add Shortcut**.

One-time setup in the Shortcuts app:
- **Shortcuts → Settings → Advanced → enable "Allow Running Scripts"**. This is needed for the shortcut's "Run Shell Script" action.
- Optional: open the shortcut, click **ⓘ → Add Keyboard Shortcut**, and pick a key combination.

**Use:** press the mic's mute button (LEDs off), then run **Fifine LEDs Off**. A notification confirms "Mic unmuted, LEDs stay off". No admin rights (sudo) are needed.

From Terminal instead:

```bash
~/.fifine-led/venv/bin/python ~/.fifine-led/unmute.py
```

**Uninstall:** run `./macos/uninstall.sh`, then delete the shortcut in the Shortcuts app.

## Findings and dead ends

I tried to make this fully automatic. Here's what I found, so nobody has to repeat it.

### The mute button does not signal the computer

Pressing the mute button sends **nothing** to the host. It's handled entirely inside the mic.
- **HID (interface 2):** I listened to it while pressing the button and got no input reports. Its report descriptor (`05 0c 09 01 a1 01 … 09 e9 09 ea 09 b5 09 b6 09 e2 09 b3 09 cd 09 b7 … c0`) is a 1-byte Consumer Control report: Volume +/−, Next/Prev, Mute, Fast Forward, Play/Pause, Stop. The physical mic-mute button doesn't use it.
- **USB Audio:** the audio control interface has **no interrupt endpoint**, so the mic has no channel to tell the host that its Mute control changed. Reading the Mute control (feature unit 5, `GET_CUR`) from user space on macOS returns "access denied", since the audio driver owns it. Even if it worked, it would only be polling.

**Consequence:** a script can't wait for the button press and react to it. It can only send the unmute command blindly, either on a timer or when you trigger it.

### No "RGB off" command is known

The only known vendor command is the unmute above (`a5 5a 8e …`). No published command controls the LEDs directly, and Fifine documents none. Finding one would mean sending unknown values in the same command format and watching the lights. I didn't do that: unknown commands could trigger a factory reset or a firmware-update mode and brick the mic. If you sniff the USB traffic of an official Fifine app that controls the RGB on a related model, please open an issue.

### Approaches tried and dropped

- **Background watcher with a 2-minute window:** a LaunchAgent polled for the mic. On plug-in it sent "unmute" every second for 2 minutes to catch the button press. It worked, but it's a process running all the time just to poll.
- **Always-on mode:** sending "unmute" every 0.5 s for as long as the mic is plugged in turns the button into a pure LED on/off switch. The trade-off is that the button can never mute the mic. It also means constant pinging, so I rejected it as not a proper solution.
- **Sending a command at plug-in only:** it doesn't work, because the LEDs only go off on a physical button press, which has to happen first. The unmute command alone doesn't change the LEDs.

So the manual trigger (Apple Shortcut or keyboard shortcut) is the cleanest option: one command, sent only when you ask for it.

## Windows: possible direction (untested)

Nothing here is tested on Windows. Pull requests are welcome. Some leads:

- **Interface 3 is a HID interface with no endpoints**, so Windows' built-in HID driver should expose it. With no interrupt-OUT endpoint, Windows sends output reports as a `SET_REPORT` control transfer, which is exactly the command above. So [`hidapi`](https://pypi.org/project/hidapi/) (`pip install hidapi`) may work with **no driver changes**:
  ```python
  import hid
  for d in hid.enumerate(0x3142, 0xA601):
      if d["interface_number"] == 3:
          h = hid.device(); h.open_path(d["path"])
          h.write(b"\x00" + bytes.fromhex("a5 5a 8e 03 01 00 00 16").ljust(256, b"\0"))
          h.close()
  ```
  If the write fails or is ignored, the report length may need to match the HID descriptor, so try different padding lengths. Using `HidD_SetOutputReport` directly is another option.
- **Fallback:** use [Zadig](https://zadig.akeo.ie/) to put the WinUSB driver on *interface 3 only* (never the audio interfaces 0 and 1), then use the same `pyusb` code as on macOS.
- **Trigger:** a desktop shortcut or a hotkey (for example AutoHotkey) that runs the script with `pythonw.exe`, the equivalent of the Apple Shortcut.

Linux should work like macOS with `pyusb`, but you'll likely need a udev rule for access and to detach the `usbhid` driver from interface 3.

## Device info

| | |
|---|---|
| Vendor ID | `0x3142` |
| Product ID | `0xA601` |
| USB name | `fifine Microphone` |
| Firmware | `bcdDevice 0x0100` |
| Interface 0 | USB Audio control (feature unit 5, no endpoints) |
| Interface 1 | USB Audio streaming (EP `0x82` in) |
| Interface 2 | HID Consumer Control (EP `0x81` in, 1-byte report) |
| Interface 3 | HID, no endpoints: receives the vendor command |

## Disclaimer

Not affiliated with Fifine. It sends an undocumented vendor command to your device, so use it at your own risk. It worked fine on an A6 on macOS.

## License

MIT
