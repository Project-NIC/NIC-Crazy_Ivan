"""What goes where: Mamka's datagrams up to the clients, a client's commands down to her.

- **Up:** every datagram she sends goes to every client, a cycle as it came; an answer to a
  client's command goes to that client alone, its number given back, in a datagram of kind 3,
  whether it came among frames of kind 3 or in a cycle's seven places.
- **Down:** a client's datagram of kind 3, each command that is answered numbered anew, so two
  clients' numbers never meet; the other frames, the bus test's and the firmware's among them,
  whose number is no command's, as they came.

A read's answer is matched by its chip and register too: what a unit sends unasked is a read's
answer with the cycle's number in it, and the number's low byte alone could meet a command's.
"""
from __future__ import annotations

from ci import stp

ASKED = frozenset((stp.K_ASSIGN, stp.K_READ, stp.K_WRITE, stp.K_WRITE_MANY, stp.K_GET_READY))


class Router:
    def __init__(self) -> None:
        # (the answering unit, the link's number) -> (the client, its number, the read's chip
        # and register or None)
        self.waiting: dict[tuple[int, int], tuple[object, int, tuple[int, int] | None]] = {}
        self._count = 0

    def down(self, client: object, datagram: bytes) -> list[bytes]:
        """A client's datagram of kind 3 as datagrams to Mamka; ValueError for any other."""
        kind, cycle, payload = stp.parse_datagram(datagram)
        if kind != stp.D_FRAMES:
            raise ValueError("a client sends frames, a datagram of kind 3")
        out = []
        for frame in stp.parse_frames(payload):
            if frame[1] in ASKED:
                f = stp.Frame.unpack(frame)
                self._count = self._count % 255 + 1          # 1-255: a short frame's one byte
                unit = stp.parse_assign(frame)[1] if f.kind == stp.K_ASSIGN else f.unit
                where = (f.body[0], f.body[1]) if f.kind == stp.K_READ else None
                self.waiting[(unit, self._count)] = (client, f.number, where)
                f.number = self._count
                frame = f.pack()
            out.append(frame)
        return stp.frames_datagrams(out, cycle)

    def up(self, datagram: bytes) -> tuple[list[bytes], dict[object, list[bytes]]]:
        """Mamka's datagram: the datagrams for every client, and each asker's answers."""
        kind, cycle, payload = stp.parse_datagram(datagram)
        mine: dict[object, list[bytes]] = {}
        if kind == stp.D_FRAMES:
            rest = [f for f in stp.parse_frames(payload) if not self._answer(f, mine)]
            to_all = stp.frames_datagrams(rest, cycle) if rest else []
        else:
            to_all = [datagram]
            for f in self._seven(payload):
                self._answer(f, mine)
        return to_all, {c: stp.frames_datagrams(fs, cycle) for c, fs in mine.items()}

    def forget(self, client: object) -> None:
        """A client gone: its commands' answers go nowhere."""
        self.waiting = {k: v for k, v in self.waiting.items() if v[0] is not client}

    def _answer(self, frame: bytes, mine: dict[object, list[bytes]]) -> bool:
        """An answer to a command that is waiting, given to its client with its number."""
        if not frame[1] & stp.ANSWER or frame[1] & 0x7F not in ASKED:
            return False
        f = stp.Frame.unpack(frame)
        key = (f.unit, f.number & 0xFF)
        who = self.waiting.get(key)
        if who is None:
            return False
        client, number, where = who
        if where is not None and (f.body[0], f.body[1]) != where:
            return False
        del self.waiting[key]
        f.number = number
        mine.setdefault(client, []).append(f.pack())
        return True

    @staticmethod
    def _seven(payload: bytes) -> list[bytes]:
        """A cycle's seven places of 34 B, its last: the diagnostics, the answers, Mamka's own."""
        tail = payload[-stp.EXTRA * stp.PLACE:]
        if len(tail) != stp.EXTRA * stp.PLACE:
            return []
        try:
            places = stp.parse_places(tail, [stp.PLACE] * stp.EXTRA)
        except ValueError:
            return []
        out = []
        for p in places:
            try:
                if p is not None:
                    out.append(stp.check(p))
            except ValueError:
                pass
        return out
