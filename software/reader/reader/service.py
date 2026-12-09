"""The reader's start, loop and end (bata/SOFTWARE.md, *Storož*, Mamka's reader).

- **The start,** once the map's bring-up is done (its unit ready, this one after it): the map's
  units with a number, each one's table read, its kind and its IMUs; those that answered sent
  *get ready*, those that did not answer it asked once more; then the first *start*, cycle 0, to
  every unit, which Mamka sends down all lines at her timer's tick, reporting event 6. The
  settings are the map's, written at that bring-up.
- **The loop:** her datagrams through the link, her cycles in order, a jump asked for again; the
  counts to the journal once a minute.
- **The end:** *stop* at the cycle after the newest, Mamka reporting event 7; her event 5, a power
  command taken, ends the measuring, and a new start waits for the map's next bring-up.

Where the pages leave a detail to the code: a unit that has not answered *get ready* twice is
left out and said in the journal; with none ready there is no *start*, and the reader ends with
an error, so that systemd tries again and, the start limit spent, Storož halts with reason 8.
"""
from __future__ import annotations

import select
import sys
import time
from typing import Callable

from ci import stp
from mamkalink import Client, notify
from suitmap import Map
from suitmap.link import Link, Local

from .cycles import Cycles

REPORT_S = 60.0


class Reader:
    def __init__(self, map_path: str, link: str = stp.LINK_SOCKET, report_s: float = REPORT_S,
                 on_cycle: Callable[[int, dict[int, bytes]], None] | None = None,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.map_path = map_path
        self.link_path = link
        self.link = Client(link)
        self.report_s = report_s
        self.on_cycle = on_cycle
        self.clock = clock
        self.cycles: Cycles | None = None
        self.measuring = False
        self.ready: list[str] = []
        self.problems: list[str] = []
        self.running = False

    # --- the start -------------------------------------------------------------------------------

    def start(self) -> bool:
        """The tables, *get ready* and the first *start*; True once it is sent."""
        m = Map(self.map_path)
        numbers = {u: e.number for u, e in m.units.items() if e.number}
        local = Local(self.link_path)
        try:
            ex = Link(m, local.send, local.receive)
            tables = ex.tables(list(numbers), numbers)
            units = {numbers[u]: (t.kind, sum(1 for n, _ in t.chips if n >= stp.CHIP_IMU))
                     for u, t in tables.items()}
            waiting = list(tables)
            for _ in range(2):
                got = ex.exchange([stp.get_ready(numbers[u]) for u in waiting])
                done = {waiting[i] for i, a in got.items()
                        if stp.Frame.unpack(a).body[0] == stp.DONE}
                self.ready += [u for u in waiting if u in done]
                waiting = [u for u in waiting if u not in done]
                if not waiting:
                    break
            self.problems = [f"{u[-4:].upper()}: not ready" for u in waiting]
            self.problems += [f"{u[-4:].upper()}: no table" for u in numbers if u not in tables]
            if not self.ready:
                return False
            self.cycles = Cycles({numbers[u]: units[numbers[u]] for u in self.ready},
                                 self.on_cycle)
            self.link.connect()                   # before *start*, so no cycle goes by
            self.link.send([stp.start(0)])
            self.measuring = True
            return True
        finally:
            local.close()

    def stop_measuring(self) -> None:
        if self.measuring and self.cycles is not None:
            self.link.send([stp.stop(self.cycles.newest + 1)])
        self.measuring = False

    # --- the loop --------------------------------------------------------------------------------

    def serve(self) -> bool:
        """False when no unit was ready and nothing started: the unit fails before it is ready,
        and systemd tries again."""
        started = self.start()
        for p in self.problems:
            print(p, file=sys.stderr)
        if not started:
            self.link.close()
            return False
        notify(b"READY=1")
        self.running = True
        next_report = self.clock() + self.report_s
        while self.running:
            self.listen(min(1.0, max(0.0, next_report - self.clock())))
            notify(b"WATCHDOG=1")
            if self.clock() >= next_report:
                print(self.report(), file=sys.stderr)
                next_report += self.report_s
        self.stop_measuring()
        self.link.close()
        return True

    def stop(self) -> None:
        self.running = False

    def listen(self, wait: float) -> None:
        if not self.link.up and not self.link.connect():
            time.sleep(wait)
            return
        ready, _, _ = select.select([self.link], [], [], wait)
        if not ready:
            return
        for d in self.link.datagrams():
            self.datagram(d)
        if self.cycles is not None:
            asks = self.cycles.requests()
            if asks:
                self.link.send(asks)

    def datagram(self, d: bytes) -> None:
        try:
            kind, cycle, payload = stp.parse_datagram(d)
        except ValueError:
            return
        if kind in (stp.D_CYCLE, stp.D_AGAIN):
            if self.measuring and self.cycles is not None:
                self.cycles.take(kind, cycle, payload)
            return
        try:
            frames = stp.parse_frames(payload)
        except ValueError:
            return
        for f in frames:
            ev = stp.parse_event(f)
            if ev is not None and ev[0] == stp.EV_POWER:
                self.measuring = False            # the lines go down: a new bring-up first

    def report(self) -> str:
        c = self.cycles.count if self.cycles is not None else {}
        return ", ".join(f"{k} {v}" for k, v in c.items())
