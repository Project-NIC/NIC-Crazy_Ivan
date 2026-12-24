"""Her cycles in order (porjadok/SOFTWARE.md, *Into Baťa*), from the first that *start* gave: a
jump in the full numbers, the first cycles' too, asked for again (*send cycles again*, at most 255
a frame), a cycle missing longer than HOLD cycles counted lost; each cycle's places by the frames'
own units, the IMU steps put together.

Where the pages leave a detail to the code: the places of data are the payload less the seven
places of 34 B, in places of 60 B, each frame's unit in its own first byte, so the reader needs no
table of the order; a frame whose 16-bit number is not its cycle's is counted, not used.
"""
from __future__ import annotations

from typing import Callable

from ci import stp

HOLD = 16                     # cycles a lost one is waited for, ~8 ms at 1 920 SPS


class Cycles:
    def __init__(self, units: dict[int, tuple[int, int]],
                 on_cycle: Callable[[int, dict[int, bytes]], None] | None = None,
                 first: int = 0) -> None:
        """`units`: a unit's number -> its kind and its IMUs, from its table; `first`: the full
        number of the first cycle that counts."""
        self.assemblers = {n: stp.StepAssembler(imus, stp.END_IMU if kind == stp.KIND_END
                                                else stp.MODULE_IMU)
                           for n, (kind, imus) in units.items()}
        self.on_cycle = on_cycle
        self.waiting: dict[int, bytes] = {}    # a cycle's full number -> its payload
        self.next = first                      # the next cycle to go on
        self.newest = first - 1
        self.asks: list[tuple[int, int]] = []
        self.count = {"cycles": 0, "lost": 0, "again": 0, "empty": 0, "out of step": 0,
                      "steps": 0}

    def take(self, kind: int, cycle: int, payload: bytes) -> None:
        """A cycle as it came, kind 1 or 2."""
        if kind == stp.D_AGAIN:
            self.count["again"] += 1
        if cycle >= self.next and cycle not in self.waiting:
            self.waiting[cycle] = payload
        if kind == stp.D_CYCLE and cycle > self.newest + 1:
            first = self.newest + 1
            while first < cycle:
                n = min(cycle - first, stp.AGAIN_MAX)
                self.asks.append((first, n))
                first += n
        self.newest = max(self.newest, cycle)
        self._release()

    def requests(self) -> list[bytes]:
        """*Send cycles again* for every jump seen since."""
        out = [stp.send_again(first & 0xFFFF, n) for first, n in self.asks]
        self.asks = []
        return out

    def _release(self) -> None:
        while True:
            if self.next in self.waiting:
                self._cycle(self.next, self.waiting.pop(self.next))
            elif self.newest - self.next >= HOLD:
                self.count["lost"] += 1
            else:
                return
            self.next += 1

    def _cycle(self, c: int, payload: bytes) -> None:
        self.count["cycles"] += 1
        n = (len(payload) - stp.EXTRA * stp.PLACE) // stp.DATA2_LEN
        try:
            data, _ = stp.parse_cycle(payload, [stp.DATA2_LEN] * n)
        except ValueError:
            return
        frames: dict[int, bytes] = {}
        for f in data:
            if f is None:
                self.count["empty"] += 1
                continue
            if stp.widen(c, f[2] | f[3] << 8) != c:
                self.count["out of step"] += 1
                continue
            frames[f[0]] = f
            a = self.assemblers.get(f[0])
            if a is not None:
                before = len(a.steps)
                a.feed(c, stp.Frame.unpack(f).body[-a.per:])
                self.count["steps"] += len(a.steps) - before
                del a.steps[:-a.imus or None]      # the latest step of each IMU kept
        if self.on_cycle is not None:
            self.on_cycle(c, frames)
