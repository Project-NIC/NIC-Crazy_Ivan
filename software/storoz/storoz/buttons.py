"""The headband's main button, held to resume (bata/SOFTWARE.md#storož).

Her buttons are a USB HID device on Baťa, a third function of her USB gadget beside the sound
card and the network card (natasa/SOFTWARE.md#the-usb-to-baťa), so Linux's hid-input gives them
as an input device's events; her main button is HID Consumer 0x0CF, KEY_VOICECOMMAND. Storož
finds her device by its name, which holds her gadget's product string, opens it only while he
is halted for a reason a hold may clear, and reads `struct input_event` from it: a press, then
no release for 3 s.
"""
from __future__ import annotations

import os
import struct

INPUT, DEV = "/sys/class/input", "/dev/input"
NAME = "Natasa"                       # her gadget's product string, in the device's name
EV_KEY = 0x01                         # linux/input-event-codes.h
KEY_VOICECOMMAND = 0x246
HOLD_S = 3.0
BY_HOLD = (8, 9, 10)                  # a service that keeps dying, by hand, an unclean start
EVENT = struct.Struct("@llHHi")       # struct input_event on a 64-bit kernel, 24 B


def find(sysfs: str = INPUT, name: str = NAME) -> str | None:
    """The event device whose name holds hers, as `event7`, or None."""
    try:
        entries = sorted(os.listdir(sysfs))
    except OSError:
        return None
    for e in entries:
        if not e.startswith("event"):
            continue
        try:
            with open(os.path.join(sysfs, e, "device", "name")) as f:
                if name in f.read():
                    return e
        except OSError:
            continue
    return None


class Hold:
    """Her main button, read while it is open: `held` true once a press has lasted `hold_s`."""

    def __init__(self, sysfs: str = INPUT, dev: str = DEV, name: str = NAME,
                 key: int = KEY_VOICECOMMAND, hold_s: float = HOLD_S) -> None:
        self.sysfs, self.dev, self.name, self.key, self.hold_s = sysfs, dev, name, key, hold_s
        self.fd: int | None = None
        self.down: float | None = None    # when the press came, while it is held

    def fileno(self) -> int:
        assert self.fd is not None
        return self.fd

    def open(self) -> None:
        """Her device opened if it is there; a press before it is not seen."""
        if self.fd is not None:
            return
        e = find(self.sysfs, self.name)
        if e is None:
            return
        try:
            self.fd = os.open(os.path.join(self.dev, e), os.O_RDONLY | os.O_NONBLOCK)
        except OSError:
            self.fd = None
        self.down = None

    def close(self) -> None:
        if self.fd is not None:
            os.close(self.fd)
        self.fd = None
        self.down = None

    def read(self, now: float) -> None:
        """Every event waiting; her device gone (unplugged), it is closed and looked for again."""
        while self.fd is not None:
            try:
                b = os.read(self.fd, EVENT.size * 16)
            except BlockingIOError:
                return
            except OSError:
                b = b""
            if not b:
                self.close()
                return
            for i in range(0, len(b) - EVENT.size + 1, EVENT.size):
                _, _, kind, code, value = EVENT.unpack_from(b, i)
                if kind != EV_KEY or code != self.key:
                    continue
                if value == 1 and self.down is None:
                    self.down = now
                elif value == 0:
                    self.down = None           # 2, the kernel's repeat, changes nothing

    def held(self, now: float) -> bool:
        """True once for a press that has lasted `hold_s`."""
        if self.down is None or now - self.down < self.hold_s:
            return False
        self.down = None
        return True
