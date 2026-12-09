"""The Mamka link: Baťa's side of a bring-up over Mamka's datagrams of kind 3
(porjadok/SOFTWARE.md, *Bring-up*; bata/SOFTWARE.md, *The map*).

Mamka finds the units by herself and sends up each *discover* answer with its line, then event 3.
Baťa gives each unit its number from the map in an *assign*, Mamka writing in the slot she deals
on its line; Baťa then reads each unit's table and the newest start of its boot log, puts the suit
against the map and sends each unit its settings.

The transport is two callables: `send(datagram)`, and `receive()`, the datagrams that came since
or within a short wait, None when nothing more can come; `udp` over Baťa's port to Mamka at
their fixed addresses (mamka/SOFTWARE.md, *The Ethernet to Baťa*), `loopback` to the simulator's
Mamka.
"""
from __future__ import annotations

import socket
import time
from typing import Callable, Optional

from ci import stp

from .core import Map, Seen, SENSING_KINDS

LAST = ("the supply", "the IWDG", "a fault", "an ECC error", "the clock lost", "asked", "the pin")


def reset_name(code: int) -> str:
    return LAST[code] if code < len(LAST) else f"code {code}"


class Link:
    def __init__(self, m: Map, send: Callable[[bytes], None],
                 receive: Callable[[], Optional[list[bytes]]], patience: float = 10.0,
                 answer_wait: float = 0.5) -> None:
        self.m, self.send, self.receive = m, send, receive
        self.patience = patience          # s for *discover*'s two rounds, a few seconds
        self.answer_wait = answer_wait    # s for the answers to one exchange
        self.order: list[tuple[int, int, str]] = []   # (line, slot, UID): the cycle's places
        self.problems: list[str] = []                 # what went wrong in the last bring-up
        self.blinking: str | None = None
        self._count = 0

    # --- question and answer --------------------------------------------------------------

    def _exchange(self, frames: list[bytes]) -> dict[int, bytes]:
        """The frames down, each with a command's number of its own; the answers up, by their
        unit and that number, as {the frame's index: its answer}."""
        want, out = {}, []
        for i, frame in enumerate(frames):
            self._count = self._count % 255 + 1       # 1-255, the short frame's one byte
            f = stp.Frame.unpack(frame)
            f.number = self._count
            unit = stp.parse_assign(frame)[1] if f.kind == stp.K_ASSIGN else f.unit
            want[(unit, self._count)] = i
            out.append(f.pack())
        for d in stp.frames_datagrams(out):
            self.send(d)
        got: dict[int, bytes] = {}
        deadline = time.monotonic() + self.answer_wait
        while len(got) < len(want) and time.monotonic() < deadline:
            batch = self.receive()
            if batch is None:
                break
            for d in batch:
                kind, _, payload = stp.parse_datagram(d)
                if kind != stp.D_FRAMES:
                    continue
                for a in stp.parse_frames(payload):
                    fa = stp.Frame.unpack(a)
                    i = want.get((fa.unit, fa.number & 0xFF))
                    if i is not None and fa.is_answer:
                        got[i] = a
        return got

    def _found(self) -> dict[str, tuple[int, int]]:
        """*Discover*'s answers until event 3: {UID: (line, kind)}."""
        found: dict[str, tuple[int, int]] = {}
        deadline = time.monotonic() + self.patience
        while time.monotonic() < deadline:
            batch = self.receive()
            if batch is None:
                break
            for d in batch:
                kind, _, payload = stp.parse_datagram(d)
                if kind != stp.D_FRAMES:
                    continue
                for frame in stp.parse_frames(payload):
                    if frame[1] == stp.K_DISCOVER | stp.ANSWER:
                        uid, line, k = stp.parse_discover_answer(frame)
                        found[uid.hex()] = (line, k)
                    ev = stp.parse_event(frame)
                    if ev and ev[0] == stp.EV_FOUND:
                        if ev[1] != len(found):
                            self.problems.append(f"Mamka found {ev[1]}, {len(found)} came")
                        return found
        self.problems.append("no event 3: the discover's end did not come")
        return found

    # --- the bring-up ---------------------------------------------------------------------------

    def bring_up(self, again: bool = False) -> list[Seen]:
        """After Mamka's *discover*: the numbers, the tables, the boot logs' newest start, the map,
        the settings; `again` asks her first for the lines off and on (power command 3), every
        unit starting with no number. Returns what was seen; `order` is the cycle's places,
        `problems` what failed."""
        self.problems = []
        if again:
            self.send(stp.frames_datagram([stp.power(3)]))
        found = {u: lk for u, lk in self._found().items() if lk[1] in SENSING_KINDS}
        numbers = self.m.numbers([(u, k) for u, (_, k) in found.items()])
        uids = list(found)
        got = self._exchange([stp.assign(bytes.fromhex(u), numbers[u]) for u in uids])
        slots: dict[str, int] = {}
        for i, u in enumerate(uids):
            if i not in got:
                self.problems.append(f"{u[-4:].upper()}: no answer to assign")
                continue
            _, code, slot = stp.parse_assign_answer(got[i])
            if code != stp.DONE:
                self.problems.append(f"{u[-4:].upper()}: assign refused, {code}")
                continue
            slots[u] = slot
        named = [u for u in uids if u in slots]
        tables = self._tables(named, numbers)
        boots = self._boot([u for u in named if u in tables], numbers)
        seen = []
        for u in named:
            if u not in tables:
                continue
            t = tables[u]
            ads = sum(1 for n, p in t.chips if n < stp.CHIP_IMU and p == stp.PART_ADS1298)
            seen.append(Seen(u, found[u][0], t.kind, ads, t.version, boots.get(u, {}),
                             numbers[u]))
        self.m.bring_up(seen)
        self.order = sorted((found[s.uid][0], slots[s.uid], s.uid) for s in seen)
        self.settings([s.uid for s in seen])
        return seen

    def _tables(self, uids: list[str], numbers: dict[str, int]) -> dict[str, stp.UnitTable]:
        """Each unit's table from register 0x40, one read of 25 B, a second where its length
        needs it."""
        first = self._exchange([stp.read(numbers[u], stp.CHIP_UNIT, stp.REG_TABLE, stp.VALUES)
                                for u in uids])
        raw: dict[str, bytes] = {}
        for i, u in enumerate(uids):
            if i in first:
                raw[u] = stp.Registers.unpack(first[i]).values
            else:
                self.problems.append(f"{u[-4:].upper()}: no answer to the table's read")
        more = [u for u in raw if raw[u][0] > stp.VALUES]
        second = self._exchange([stp.read(numbers[u], stp.CHIP_UNIT, stp.REG_TABLE + stp.VALUES,
                                          min(stp.VALUES, raw[u][0] - stp.VALUES)) for u in more])
        for i, u in enumerate(more):
            if i in second:
                raw[u] += stp.Registers.unpack(second[i]).values
            else:
                self.problems.append(f"{u[-4:].upper()}: no answer to the table's second read")
                del raw[u]
        out = {}
        for u, b in raw.items():
            try:
                t = stp.UnitTable.unpack(b[:b[0]])
            except (ValueError, IndexError):
                self.problems.append(f"{u[-4:].upper()}: its table does not read")
                continue
            if t.uid.hex() != u:
                self.problems.append(f"{u[-4:].upper()}: its table gives another UID")
                continue
            out[u] = t
        return out

    def _boot(self, uids: list[str], numbers: dict[str, int]) -> dict[str, dict]:
        """The boot log's record 0, this start's half, and record 1's run's half, how the run
        before it ended: the map's diagnostics."""
        frames = []
        for u in uids:
            n = numbers[u]
            frames += [stp.boot_ask(n, 0), stp.boot_read(n), stp.boot_ask(n, 1, True),
                       stp.boot_read(n)]
        got = self._exchange(frames)
        ff = b"\xff" * stp.BOOT_HALF
        out = {}
        for k, u in enumerate(uids):
            if not all(4 * k + j in got for j in range(4)):
                self.problems.append(f"{u[-4:].upper()}: its boot log did not read")
                continue
            start = stp.Registers.unpack(got[4 * k + 1]).values
            run = stp.Registers.unpack(got[4 * k + 3]).values
            d = {}
            if start != ff:
                r = stp.BootRecord.unpack(start + ff)
                d["start"] = f"#{r.number}, reset by {reset_name(r.last)}"
                if r.failed:
                    d["steps failed"] = [i for i in range(stp.BOOT_STEPS) if r.failed >> i & 1]
            before = stp.BootRecord.unpack(ff + run).run
            if before is not None:
                end, _, minutes, pc, _ = before
                d["the run before"] = reset_name(end) + (
                    "" if minutes == stp.MINUTES_UNKNOWN else f", {minutes} min") + (
                    f", PC 0x{pc:08X}" if pc else "")
            out[u] = d
        return out

    # --- the settings and the LED -----------------------------------------------------------------

    def settings(self, uids: list[str]) -> None:
        """Each unit's settings from the map, as at every start; a write not done is a problem."""
        frames, whose = [], []
        for u in uids:
            for f in self.m.start_writes(u):
                frames.append(f)
                whose.append(u)
        got = self._exchange(frames)
        for i, u in enumerate(whose):
            code = stp.Frame.unpack(got[i]).body[0] if i in got else stp.NO_ANSWER
            if code != stp.DONE:
                self.problems.append(f"{u[-4:].upper()}: a setting not written, {code}")

    def blink(self, uid: str | None) -> None:
        """The LED of the unit asked about blinks (chip 0x00 register 0x02), the one before
        stops."""
        frames = []
        for u, on in ((self.blinking, False), (uid, True)):
            e = self.m.units.get(u) if u else None
            if e and e.number and u in self.m.present:
                frames.append(stp.blink(e.number, on))
        self.blinking = uid
        if frames:
            self._exchange(frames)


def loopback(mamka) -> tuple[Callable[[bytes], None], Callable[[], list[bytes]]]:
    """A transport to the simulator's Mamka (`suitsim.Mamka`): what she sends up is queued, her
    first bring-up's datagrams too, and `receive` takes the queue."""
    queue: list[bytes] = list(mamka.start())

    def send(d: bytes) -> None:
        queue.extend(mamka.down(d))

    def receive() -> Optional[list[bytes]]:
        if not queue:
            return None                  # she answers at once: nothing more will come
        out = queue[:]
        queue.clear()
        return out

    return send, receive


class Udp:
    """A transport over UDP: bound to Baťa's address on his port to Mamka, datagrams taken from
    her address alone; `receive` waits `wait` s for the first and takes what came with it."""

    def __init__(self, address: str = stp.BATA_ADDRESS, port: int = stp.UDP_PORT,
                 mamka: str = stp.MAMKA_ADDRESS, mamka_port: int = stp.UDP_PORT,
                 wait: float = 0.02) -> None:
        self.mamka, self.mamka_port, self.wait = mamka, mamka_port, wait
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind((address, port))

    def send(self, d: bytes) -> None:
        self.s.sendto(d, (self.mamka, self.mamka_port))

    def receive(self) -> list[bytes]:
        out: list[bytes] = []
        self.s.settimeout(self.wait)
        try:
            while True:
                d, (host, _) = self.s.recvfrom(2048)
                if host == self.mamka:
                    out.append(d)
                self.s.settimeout(0)          # the rest that came, without waiting
        except (TimeoutError, BlockingIOError):
            pass
        return out

    def close(self) -> None:
        self.s.close()
