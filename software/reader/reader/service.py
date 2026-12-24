"""The reader's start, loop and end (bata/SOFTWARE.md, *Storož*, Mamka's reader).

- **The start,** at every bring-up's end: the map's file of the units that are up, written then,
  is the word for it. Each unit's table is read, its kind and its IMUs; each is sent *get ready*,
  and when one has not answered, all are sent it once more, so that no unit's 1 s of waiting runs
  out before *start*; then the first *start*, cycle 0, to every unit, which Mamka sends down all
  lines at her timer's tick. Her event 6 or the first cycle says it was taken; neither within 1 s,
  *get ready* and *start* go again.
- **The loop:** her datagrams through the link, her cycles in order from the first, a jump asked
  for again; the counts to the journal once a minute; the map's file written anew, a new start.
- **The end:** *stop* at the cycle after the newest, Mamka reporting event 7; her event 5, a power
  command taken, or her event 8, a reset, ends the measuring, and a new start waits for the next
  bring-up's end.
- **Started again while she measures,** after a crash of its own: it reads on from the cycle that
  comes, with no *start*, the suit untouched.

Where the pages leave a detail to the code: *get ready* answered 0 or 2, an IMU missing, whose
steps then come as zeros, is ready; 1, 3 and no answer are not, and said in the journal; answered
4, refused, as by a unit that measured before and was stopped, the next bring-up's end is the
start, and Mamka is asked for the lines off and on if they do not go within 3 s by themselves, as
they do at Storož's resume; with none ready, *start* not taken in three tries, or no bring-up ended
within 20 s, the reader ends with an error, so that systemd tries again and, the start limit spent,
Storož halts with reason 8.
"""
from __future__ import annotations

import os
import select
import sys
import time
from typing import Callable

from ci import stp
from mamkalink import Client, notify
from suitmap import Seen
from suitmap.link import UP, Exchange, Local, read_up

from .cycles import Cycles

REPORT_S = 60.0
UP_S = 20.0             # s for a bring-up to end; under half the unit's StartLimitIntervalSec
TAKEN_S = 1.0           # s for event 6 or the first cycle after *start*
AGAIN_S = 3.0           # s for the lines of a stopped suit to go off before she is asked for it
TRIES = 3
NOT_READY = {stp.READY_NO_ADS: "an ADS1298 does not answer",
             stp.READY_NO_SETTINGS: "its settings are missing"}


class Reader:
    def __init__(self, up: str = UP, link: str = stp.LINK_SOCKET, report_s: float = REPORT_S,
                 on_cycle: Callable[[int, dict[int, bytes]], None] | None = None,
                 clock: Callable[[], float] = time.monotonic, up_s: float = UP_S,
                 taken_s: float = TAKEN_S, again_s: float = AGAIN_S) -> None:
        self.up_path = up
        self.link_path = link
        self.link = Client(link)
        self.report_s, self.up_s, self.taken_s, self.again_s = report_s, up_s, taken_s, again_s
        self.on_cycle = on_cycle
        self.clock = clock
        self.cycles: Cycles | None = None
        self.measuring = False
        self.ready: list[str] = []
        self.problems: list[str] = []
        self.running = False
        self.began: tuple[int, int] | None = None   # the map's file the last start was from
        self.since = clock()                        # not measuring since, for a bring-up's end
        self.again: float | None = None             # when to ask for the lines off and on

    # --- the start -------------------------------------------------------------------------------

    def up(self) -> tuple[int, int] | None:
        """The map's file as it stands, None while no bring-up has ended: a new one at every
        bring-up's end, renamed over the old."""
        try:
            s = os.stat(self.up_path)
        except FileNotFoundError:
            return None
        return s.st_ino, s.st_mtime_ns

    def start(self, units: list[Seen]) -> bool:
        """The tables, *get ready* and *start*; True once she measures, or when a new bring-up
        must come first."""
        self.cycles, self.measuring, self.ready, self.problems = None, False, [], []
        numbers = {s.uid: s.number for s in units}
        local = Local(self.link_path)
        try:
            self.link.connect()                 # before *start*, so no cycle goes by
            ex = Exchange(*local.way())
            tables = ex.tables(list(numbers), numbers)
            self.problems += ex.problems
            imus = {numbers[u]: (t.kind, sum(1 for n, _ in t.chips if n >= stp.CHIP_IMU))
                    for u, t in tables.items()}
            running = [stp.parse_datagram(d) for d in self.link.datagrams()]
            came = [c for kind, c, _ in running if kind == stp.D_CYCLE]
            if came:                            # she measures already: read on
                self.ready = list(tables)
                self._begin(imus, came[-1] + 1)
                return True
            for _ in range(TRIES):
                if self._get_ready(ex, list(tables), numbers):
                    self.again = self.clock() + self.again_s
                    return True
                if not self.ready:
                    return False
                self.link.datagrams()           # from before *start*
                self.link.send([stp.start(0)])
                if self._taken(imus):
                    return True
            self.problems.append("*start* was not taken")
            return False
        finally:
            local.close()

    def _get_ready(self, ex: Exchange, uids: list[str], numbers: dict[str, int]) -> bool:
        """*Get ready* to each unit, and to each again when one has not answered: every one then
        has its 1 s of waiting before it. Its answers into `ready` and `problems`; True when one
        refuses, in the active mode still."""
        said: dict[str, int] = {}
        for _ in range(2):
            notify(b"WATCHDOG=1")
            got = ex.exchange([stp.get_ready(numbers[u]) for u in uids])
            said.update({uids[i]: stp.Frame.unpack(a).body[0] for i, a in got.items()})
            if len(got) == len(uids):
                break
        if stp.REFUSED in said.values():
            self.problems.append("the units are in the active mode still: a new bring-up first")
            return True
        self.ready = [u for u in uids if said.get(u) in (stp.READY, stp.READY_IMU_MISSING)]
        for u in uids:
            why = ("an IMU missing" if said.get(u) == stp.READY_IMU_MISSING else
                   "" if u in self.ready else
                   "not ready, " + NOT_READY.get(said.get(u), "no answer"))
            p = f"{u[-4:].upper()}: {why}"
            if why and p not in self.problems:
                self.problems.append(p)
        return False

    def _taken(self, imus: dict[int, tuple[int, int]]) -> bool:
        """Her event 6 with the first cycle's full number, or a cycle, *start*'s own number being
        0: the measuring begins there, whatever came with it taken in."""
        end = time.monotonic() + self.taken_s
        while time.monotonic() < end:
            if not self.link.up and not self.link.connect():
                time.sleep(0.02)
                continue
            select.select([self.link], [], [], max(0.0, end - time.monotonic()))
            batch = self.link.datagrams()
            for d in batch:
                kind, cycle, payload = stp.parse_datagram(d)
                first = cycle - (cycle & 0xFFFF) if kind == stp.D_CYCLE else None
                for f in stp.parse_frames(payload) if kind == stp.D_FRAMES else []:
                    ev = stp.parse_event(f)
                    if ev is not None and ev[0] == stp.EV_STARTED:
                        first = ev[2]
                if first is not None:
                    self._begin(imus, first)
                    for x in batch:
                        self.datagram(x)
                    return True
        return False

    def _begin(self, imus: dict[int, tuple[int, int]], first: int) -> None:
        self.cycles = Cycles(imus, self.on_cycle, first)
        self.measuring = True

    def stop_measuring(self) -> None:
        if self.measuring and self.cycles is not None:
            self.link.send([stp.stop(self.cycles.newest + 1)])
        self.measuring = False

    # --- the loop --------------------------------------------------------------------------------

    def serve(self) -> bool:
        """False when a bring-up did not end, or none of its units could be started: the unit
        fails, and systemd tries again."""
        notify(b"READY=1")                      # up at once: a bring-up's end is waited for below
        self.running, ok = True, True
        next_report = self.clock() + self.report_s
        while self.running:
            ok = self.keep_up()
            if not ok:
                break
            self.listen(min(0.2, max(0.0, next_report - self.clock())))
            notify(b"WATCHDOG=1")
            if self.clock() >= next_report:
                if self.measuring:
                    print(self.report(), file=sys.stderr)
                next_report = self.clock() + self.report_s
        self.stop_measuring()
        self.link.close()
        return ok

    def keep_up(self) -> bool:
        """A bring-up ended since the last start: the measuring started anew; False when that
        fails, or when none ends in its time."""
        if self.measuring:
            self.since = self.clock()
        now = self.up()
        if self.again is not None and (now != self.began or self.clock() >= self.again):
            if now == self.began:
                self.link.send([stp.power(stp.POWER_AGAIN)])
            self.again = None
        if now is None or now == self.began:
            if self.clock() - self.since > self.up_s:
                print("no bring-up ended", file=sys.stderr)
                return False
            return True
        self.began = now
        units = read_up(self.up_path)
        started = units is not None and self.start(units[0])
        if started or self.up() != now:         # gone or written anew meanwhile: the next one
            self.since = self.clock()
        for p in self.problems:
            print(p, file=sys.stderr)
        return started or self.up() != now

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
            frames = (stp.parse_frames(payload) if kind == stp.D_FRAMES
                      else stp.cycle_extra(payload))
        except ValueError:
            return
        if kind != stp.D_FRAMES and self.measuring and self.cycles is not None:
            self.cycles.take(kind, cycle, payload)
        for f in frames:
            ev = stp.parse_event(f) if f[0] == stp.MAMKA else None
            if ev is not None and ev[0] in (stp.EV_POWER, stp.EV_RESET):
                self.measuring = False            # the lines go down: a new bring-up first

    def report(self) -> str:
        c = self.cycles.count if self.cycles is not None else {}
        return ", ".join(f"{k} {v}" for k, v in c.items())
