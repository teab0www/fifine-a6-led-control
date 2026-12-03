# Fifine A6 (A6V A6T) LED control

Turn off the always-on RGB lighting of the **Fifine A6 / A6T / A6V** USB microphone while keeping the mic working. Tested on macOS.

## Why

The Fifine A6 series has built-in RGB lighting that you can't switch off. The only way to make the lights go dark is to press the **mute button**, but that also mutes the mic. Fifine's software doesn't offer an "LEDs off" option.

## How it works

The mute state can also be changed **over USB**, and the firmware doesn't touch the LEDs when the mute state changes that way. So the trick is:

1. Press the physical **mute button**. The LEDs turn off and the mic is muted.
2. Send the **"unmute" command over USB**. The mic is live again and the LEDs **stay off**.

**In plain words:** the mic's state has two separate parts, the **mute** and the **LEDs**. The physical button changes both at once: mute means LEDs off, unmute means LEDs on. The USB command changes **only the mute**. So you press the button to get "muted + LEDs off", and the USB command flips just the mute back. The result is a state the button alone can never give you: **unmuted + LEDs off**.

In practice, the mute button becomes an "LEDs off" button right after you plug in the mic. Nothing is reprogrammed on the mic itself, and nothing is permanent. Once the 2-minute window is over, the button works as a normal mute button again, but pressing it brings the LEDs back. Unplugging resets everything to the factory behavior.

The command is a standard HID `SET_REPORT` (Output report, ID 0) sent to interface 3 of the device:

```python
import usb.core
mic = usb.core.find(idVendor=0x3142, idProduct=0xa601)
mic.ctrl_transfer(
    0x21, 9, 0x0200, 3,
    bytes.fromhex("a5 5a 8e 03 01 00 00 16").ljust(256, b"\0"),
)
```

### Credit

All credit for the trick goes to YouTube user **@indipoint**, who posted this workaround and the USB command in a YouTube comment. Thank you for the hint! This repo only packages it and automates it for macOS.

## macOS: automatic setup

Requirements: [Homebrew](https://brew.sh) and Python 3 (the one from Homebrew or Xcode tools works).

```bash
git clone https://github.com/teab0www/fifine-a6-led-control.git
cd fifine-a6-led-control
./macos/install.sh
```

The installer:
- installs `libusb` with Homebrew,
- copies the scripts to `~/.fifine-led/` with their own Python virtualenv (`pyusb`),
- installs a LaunchAgent (`~/Library/LaunchAgents/com.fifine.led-off.plist`) that starts at login.

**Daily use:**
1. Plug in the mic. You'll get a notification: *"Press the mute button to turn the RGB off."*
2. Press the mute button within **2 minutes**.
3. The LEDs go off and, within a second, the mic is unmuted. Done.

During those 2 minutes the watcher sends "unmute" every second, which is what catches your button press. It doesn't need to detect the press itself. After that it stays idle, only checking every 2 seconds whether the mic was replugged. If you miss the window, just unplug and replug.

No admin rights (sudo) are needed. macOS lets user-space apps send this control transfer without detaching any driver.

**Manual one-shot** (without the automation): press mute, then run

```bash
~/.fifine-led/venv/bin/python ~/.fifine-led/unmute.py
```

**Logs:** `~/.fifine-led/watch.log`

**Uninstall:**

```bash
./macos/uninstall.sh
```

### Limitations

- You still have to press the button once per plug-in. It's the only thing that turns the LEDs off.
- During the 2-minute window you can't keep the mic muted, because the watcher unmutes it again.
- After the window, the mute button works normally, but muting and unmuting with the button turns the LEDs back on. Replug to do the trick again.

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
- **Automation:** port `watch.py` (polling every 2 s plus the 2-minute unmute window) and start it at logon with Task Scheduler using `pythonw.exe`. Alternatively, trigger it from a Task Scheduler event on device connect (`Microsoft-Windows-Kernel-PnP/Configuration`, event ID 400).

Linux should work like macOS with `pyusb`, but you'll likely need a udev rule for access and to detach the `usbhid` driver from interface 3.

## Device info

| | |
|---|---|
| Vendor ID | `0x3142` |
| Product ID | `0xA601` |
| USB name | `fifine Microphone` |
| Interfaces | 0–1: USB Audio, 2: HID (media keys), 3: HID (control, no endpoints) |

## Disclaimer

Not affiliated with Fifine. It sends an undocumented vendor command to your device, so use it at your own risk. It worked fine on an A6 (firmware `bcdDevice 0x0100`) on macOS.

## License

MIT
