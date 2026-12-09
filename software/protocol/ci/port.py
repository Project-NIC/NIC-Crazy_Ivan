"""Baťa's port, UDP 61001 (porjadok/SOFTWARE.md, *CI-BTP*; bata/SOFTWARE.md, *Storož*): systemd
holds it in ci-btp.socket and hands it to the output service and to Storož; whichever has it
hears the subscribers, answers each as Baťa answers, and sends each the packets of the types it
asked for in its class, and once a second an alive frame to each that got nothing else.

Where the pages leave a detail to the code: the packets of one moment go in as few frames as hold
them, in their order; a subscriber lapses KEEP_S after its last *subscribe*.
"""
from __future__ import annotations

import os
import socket

from . import btp

KEEP_S = 5.0                  # Baťa stops five seconds after a subscriber's last subscribe
LISTEN_FDS_START = 3          # sd_listen_fds(3): the first socket systemd hands over


def from_systemd() -> socket.socket | None:
    """The socket systemd handed over (`Sockets=ci-btp.socket`), or None when it handed none."""
    if os.environ.get("LISTEN_PID") != str(os.getpid()):
        return None
    if int(os.environ.get("LISTEN_FDS", "0")) < 1:
        return None
    s = socket.socket(fileno=LISTEN_FDS_START)
    s.setblocking(False)
    return s


class Subscribers:
    def __init__(self, sock: socket.socket, largest: dict[int, int] = btp.LARGEST) -> None:
        self.sock = sock
        self.sock.setblocking(False)
        self.largest = largest
        self.who: dict[tuple, list] = {}   # address -> [types, class, last heard, sent since]

    def fileno(self) -> int:
        return self.sock.fileno()

    def hear(self, now: float) -> None:
        """Every *subscribe* waiting on the port, answered with the same 8 B as Baťa answers it."""
        while True:
            try:
                b, addr = self.sock.recvfrom(64)
            except OSError:
                return
            try:
                answer = btp.answer_subscribe(b, self.largest)
            except ValueError:
                continue
            types, _, cls = btp.unpack_subscribe(answer)
            sent = self.who[addr][3] if addr in self.who else False
            self.who[addr] = [types, cls, now, sent]
            self._send(answer, addr)

    def send(self, sample: int, packets: list[btp.Packet], now: float) -> None:
        """To each subscriber the packets of its types, in frames of its class."""
        self._lapse(now)
        for addr, w in self.who.items():
            mine = [p for p in packets if w[0] >> p.type & 1]
            for f in frames(sample, mine, w[1]):
                self._send(f.pack(), addr)
                w[3] = True

    def alive(self, sample: int, now: float) -> None:
        """The pass once a second: an alive frame to each subscriber that got nothing since the
        last."""
        self._lapse(now)
        for addr, w in self.who.items():
            if not w[3]:
                self._send(btp.alive(sample, w[1]).pack(), addr)
            w[3] = False

    def forget(self) -> None:
        self.who = {}

    def _lapse(self, now: float) -> None:
        self.who = {a: w for a, w in self.who.items() if now - w[2] <= KEEP_S}

    def _send(self, b: bytes, addr) -> None:
        try:
            self.sock.sendto(b, addr)
        except OSError:
            pass                  # a subscriber gone: his subscribes stop and he lapses


def frames(sample: int, packets: list[btp.Packet], cls: int) -> list[btp.Frame]:
    """The packets in their order, as few frames of the class as hold them."""
    out: list[btp.Frame] = []
    part: list[btp.Packet] = []
    for p in packets:
        if part and not fits(part + [p], cls):
            out.append(btp.Frame(sample, part, cls))
            part = []
        part.append(p)
    if part:
        out.append(btp.Frame(sample, part, cls))
    return out


def fits(packets: list[btp.Packet], cls: int) -> bool:
    return sum(p.size for p in packets) <= btp.data_len(cls) and len(packets) <= 255
