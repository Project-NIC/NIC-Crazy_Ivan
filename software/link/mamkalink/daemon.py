"""The link's loop: the UDP socket to Mamka, the local socket its clients connect to, systemd's
readiness and watchdog.

- **The clients** connect to a Unix socket of kind SOCK_SEQPACKET, each message one datagram of
  Mamka's: a connection is a subscription, its end the client gone. A client that does not read
  in time loses datagrams, counted, and never holds the others: every send is non-blocking.
- **The UDP socket** is bound to Baťa's address on his port to her and takes datagrams from her
  address alone; its receive buffer holds well over the ~0.4 s of her ring (bata/SOFTWARE.md,
  *Cores on the ROCK 5T*).
- **systemd:** READY=1 once both sockets are up, WATCHDOG=1 at every pass of the loop, which
  never waits longer than half the watchdog's time (sd_notify(3), systemd.service(5)).
"""
from __future__ import annotations

import os
import selectors
import socket
import sys

from ci import stp

from .router import Router

RCVBUF = 4 << 20          # B asked for: 0.4 s is ~770 datagrams, whatever the kernel counts each


def notify(state: bytes) -> None:
    """A line to systemd's notification socket, if the service has one."""
    path = os.environ.get("NOTIFY_SOCKET")
    if not path:
        return
    if path.startswith("@"):
        path = "\0" + path[1:]
    with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as s:
        s.sendto(state, path)


class Daemon:
    def __init__(self, path: str = stp.LINK_SOCKET, address: str = stp.BATA_ADDRESS,
                 port: int = stp.UDP_PORT, mamka: str = stp.MAMKA_ADDRESS,
                 mamka_port: int = stp.UDP_PORT) -> None:
        self.mamka = (mamka, mamka_port)
        self.udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:                                    # past rmem_max, as root (socket(7))
            self.udp.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUFFORCE, RCVBUF)
        except (AttributeError, PermissionError):
            self.udp.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, RCVBUF)
        self.udp.bind((address, port))
        self.udp.setblocking(False)
        if os.path.exists(path):
            os.unlink(path)                     # a socket left by a link that died
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        self.listener.bind(path)
        self.listener.listen()
        self.listener.setblocking(False)
        self.path = path
        self.router = Router()
        self.clients: set[socket.socket] = set()
        self.dropped: dict[socket.socket, int] = {}
        self.sel = selectors.DefaultSelector()
        self.sel.register(self.udp, selectors.EVENT_READ, self._from_mamka)
        self.sel.register(self.listener, selectors.EVENT_READ, self._accept)
        self.running = False
        usec = int(os.environ.get("WATCHDOG_USEC", "0"))
        self.tick = min(1.0, usec / 2e6) if usec else 1.0

    def serve(self) -> None:
        self.running = True
        notify(b"READY=1")
        while self.running:
            for key, _ in self.sel.select(self.tick):
                key.data(key.fileobj)
            notify(b"WATCHDOG=1")
        self.close()

    def stop(self) -> None:
        self.running = False

    def close(self) -> None:
        for c in list(self.clients):
            self._gone(c)
        self.sel.close()
        self.udp.close()
        self.listener.close()
        if os.path.exists(self.path):
            os.unlink(self.path)

    def _accept(self, listener: socket.socket) -> None:
        try:
            c, _ = listener.accept()
        except BlockingIOError:
            return
        c.setblocking(False)
        self.clients.add(c)
        self.dropped[c] = 0
        self.sel.register(c, selectors.EVENT_READ, self._from_client)

    def _gone(self, c: socket.socket) -> None:
        if c not in self.clients:
            return
        if self.dropped.get(c):
            print(f"a client gone, {self.dropped[c]} datagrams lost on it", file=sys.stderr)
        self.clients.discard(c)
        self.dropped.pop(c, None)
        self.router.forget(c)
        self.sel.unregister(c)
        c.close()

    def _from_client(self, c: socket.socket) -> None:
        try:
            d = c.recv(stp.DATAGRAM_MAX + 64)
        except BlockingIOError:
            return
        except OSError:
            d = b""
        if not d:
            self._gone(c)
            return
        try:
            out = self.router.down(c, d)
        except ValueError as e:
            print(f"a client's datagram refused: {e}", file=sys.stderr)
            return
        for x in out:
            try:
                self.udp.sendto(x, self.mamka)
            except OSError as e:                # her port down: the link's state is Storož's
                print(f"to Mamka: {e}", file=sys.stderr)

    def _from_mamka(self, udp: socket.socket) -> None:
        while True:
            try:
                d, (host, _) = udp.recvfrom(2048)
            except BlockingIOError:
                return
            if host != self.mamka[0]:
                continue
            try:
                to_all, answers = self.router.up(d)
            except ValueError as e:
                print(f"from Mamka, a datagram refused: {e}", file=sys.stderr)
                continue
            for c in list(self.clients):
                for x in to_all:
                    self._send(c, x)
            for c, xs in answers.items():
                for x in xs:
                    self._send(c, x)

    def _send(self, c: socket.socket, d: bytes) -> None:
        if c not in self.clients:
            return
        try:
            c.send(d)
        except BlockingIOError:
            self.dropped[c] += 1
        except OSError:
            self._gone(c)
