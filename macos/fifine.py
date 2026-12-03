"""Shared helpers: find the Fifine A6 mic and send the USB "unmute" command."""
import glob

import usb.core
import usb.backend.libusb1 as libusb1

VID, PID = 0x3142, 0xA601

# HID SET_REPORT (bmRequestType 0x21, bRequest 9), report type Output (0x02),
# report id 0, sent to interface 3. Padded to 256 bytes.
UNMUTE = bytes.fromhex("a5 5a 8e 03 01 00 00 16").ljust(256, b"\0")

_LIBUSB_PATHS = [
    "/opt/homebrew/lib/libusb-1.0.dylib",  # Homebrew, Apple Silicon
    "/usr/local/lib/libusb-1.0.dylib",     # Homebrew, Intel
    "/opt/local/lib/libusb-1.0.dylib",     # MacPorts
]


def _backend():
    for path in _LIBUSB_PATHS + glob.glob("/opt/homebrew/Cellar/libusb/*/lib/libusb-1.0.dylib"):
        backend = libusb1.get_backend(find_library=lambda _, p=path: p)
        if backend is not None:
            return backend
    return libusb1.get_backend()  # let pyusb search on its own


_BACKEND = _backend()


def find_mic():
    return usb.core.find(idVendor=VID, idProduct=PID, backend=_BACKEND)


def send_unmute(mic=None):
    mic = mic or find_mic()
    if mic is None:
        raise RuntimeError("Fifine A6 mic (3142:a601) not found")
    mic.ctrl_transfer(0x21, 9, 0x0200, 3, UNMUTE)
