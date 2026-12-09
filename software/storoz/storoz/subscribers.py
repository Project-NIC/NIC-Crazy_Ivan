"""Storož's side of CI-BTP while the suit is halted (bata/SOFTWARE.md, *Storož*): Baťa's port,
which systemd holds in ci-btp.socket and hands to him and to the output service, its subscribers
heard and answered as Baťa answers them, and once a second a frame to each, the halted event to
those who asked for events and alive and empty to the rest. While the suit runs the output service
reads the port and he leaves it alone."""
from __future__ import annotations

import os
import socket

from ci import btp

KEEP_S = 5.0                  # Baťa stops five seconds after a subscriber's last subscribe
EVENT_SIZE = 4 + 8            # the event packet with its header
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
    def __init__(self, sock: socket.socket) -> None:
        self.sock = sock
        self.sock.setblocking(False)
        self.who: dict[tuple, tuple[int, int, float]] = {}   # address -> types, class, last heard

    def fileno(self) -> int:
        return self.sock.fileno()

    def hear(self, now: float) -> None:
        """Every *subscribe* waiting on the port, answered with the same 8 B as Baťa answers it."""
        while True:
            try:
                b, addr = self.sock.recvfrom(64)
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                return
            try:
                answer = btp.answer_subscribe(b, {btp.P_EVENT: EVENT_SIZE})
            except ValueError:
                continue
            types, _, cls = btp.unpack_subscribe(answer)
            self.who[addr] = (types, cls, now)
            self._send(answer, addr)

    def tell(self, sample: int, count: int, what: int, which: int, now: float) -> None:
        """One frame to each subscriber heard in the last KEEP_S, in the class he asked for."""
        self.who = {a: w for a, w in self.who.items() if now - w[2] <= KEEP_S}
        for addr, (types, cls, _) in self.who.items():
            if types >> btp.P_EVENT & 1:
                f = btp.Frame(sample, [btp.event(count, what, which)], cls)
            else:
                f = btp.alive(sample, cls)
            self._send(f.pack(), addr)

    def forget(self) -> None:
        self.who = {}

    def _send(self, b: bytes, addr) -> None:
        try:
            self.sock.sendto(b, addr)
        except OSError:
            pass                  # a subscriber gone: his subscribes stop and he lapses
