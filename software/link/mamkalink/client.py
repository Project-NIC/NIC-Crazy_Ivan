"""A service's side of the link: its Unix socket, a connection a subscription (the link's
daemon.py); every datagram of Mamka's comes in, the service's frames go down in datagrams of kind
3, and the link gone, it is tried again at the next send."""
from __future__ import annotations

import socket

from ci import stp


class Client:
    def __init__(self, path: str = stp.LINK_SOCKET) -> None:
        self.path = path
        self.sock: socket.socket | None = None

    @property
    def up(self) -> bool:
        return self.sock is not None

    def fileno(self) -> int:
        assert self.sock is not None
        return self.sock.fileno()

    def connect(self) -> bool:
        """True when it connected now; False when it was up already or the link is not there."""
        if self.sock is not None:
            return False
        s = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        try:
            s.connect(self.path)
        except OSError:
            s.close()
            return False
        s.setblocking(False)
        self.sock = s
        return True

    def send(self, frames: list[bytes]) -> None:
        self.connect()
        if self.sock is None:
            return
        try:
            for d in stp.frames_datagrams(frames):
                self.sock.send(d)
        except OSError:
            self.close()

    def datagrams(self) -> list[bytes]:
        """Every datagram waiting; the link gone, it is closed."""
        out: list[bytes] = []
        while self.sock is not None:
            try:
                d = self.sock.recv(2048)
            except BlockingIOError:
                break
            except OSError:
                d = b""
            if not d:
                self.close()
                break
            out.append(d)
        return out

    def close(self) -> None:
        if self.sock is not None:
            self.sock.close()
        self.sock = None
