"""The Mamka link: Baťa's side of a bring-up over Mamka's datagrams of kind 3
(porjadok/SOFTWARE.md, *Bring-up*; bata/SOFTWARE.md, *The map*).

- **`Exchange`,** questions down and their answers up, each answer matched by its unit, its number
  and its kind; Mamka's reader uses it too.
- **`Link`,** the map's listener, which hears everything she sends for as long as the map runs.
  Mamka finds the units by herself, after her power commands 2, 3 and 6 and after a reset of her
  own, and sends up each *discover* answer with its line, then event 3; at every event 3 Baťa
  gives each unit its number from the map in an *assign*, Mamka writing in the slot she deals on
  its line, reads its table and the newest start of its boot log, puts the suit against the map,
  sends each unit its settings and writes the units that are up into a file, `UP`: the word for
  Mamka's reader to begin. Her event 5, a power command taken, and her event 8, a reset, take the
  file away and leave no unit up. An event 3 that does not come within `patience` is a problem
  said, and the bring-up goes on with what was found.
- **`Hands`,** what a person asks for on the page: a unit's LED, the bring-up again, the bus test.

The transport is two callables: `send(datagram)`, and `receive()`, the datagrams that came since
or within a short wait, None when nothing more can come; `Local` through the Mamka link on Baťa,
the one owner of the UDP socket to her (software/link), `Simulated` to the simulator's Mamka.
"""
from __future__ import annotations

import json
import os
import select
import struct
import threading
import time
from typing import Callable, Optional

from ci import stp
from mamkalink import Client, Router

from .core import KIND_NAMES, Map, SENSING_KINDS, Seen, write_whole

UP = "/run/suit/units.json"     # the units up now, from a bring-up's end to their lines' power off
KEPT = ("uid", "line", "kind", "ads", "firmware", "diagnostics", "number")     # of each unit in it

Send = Callable[[bytes], None]
Receive = Callable[[], Optional[list[bytes]]]


def read_up(path: str = UP) -> tuple[list[Seen], list[tuple[int, int, str]]] | None:
    """The units that are up and the cycle's order, (line, slot, UID), from the file of the last
    bring-up; None when there is none."""
    try:
        with open(path) as f:
            kept = json.load(f)
    except FileNotFoundError:
        return None
    return [Seen(**u) for u in kept["units"]], [tuple(o) for o in kept["order"]]


class Exchange:
    """Questions down and their answers up."""

    def __init__(self, send: Send, receive: Receive, answer_wait: float = 0.5) -> None:
        self.send, self.receive = send, receive
        self.answer_wait = answer_wait    # s for the answers to one exchange
        self.problems: list[str] = []     # what went wrong
        self._count = 0

    def heard(self, datagram: bytes) -> None:
        """Every datagram that comes, an exchange's answers among them; the listener's to note."""

    def exchange(self, frames: list[bytes]) -> dict[int, bytes]:
        """The frames down, each with a command's number of its own; the answers up, by their
        unit, that number and their kind, a read's by its chip and register too, as {the frame's
        index: its answer}."""
        want, out = {}, []
        for i, frame in enumerate(frames):
            self._count = self._count % 255 + 1       # 1-255, the short frame's one byte
            f = stp.Frame.unpack(frame)
            f.number = self._count
            unit = stp.parse_assign(frame)[1] if f.kind == stp.K_ASSIGN else f.unit
            where = f.body[:2] if f.kind == stp.K_READ else None      # the read's chip and register
            want[(unit, self._count, f.kind | stp.ANSWER)] = i, where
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
                self.heard(d)
                kind, _, payload = stp.parse_datagram(d)
                if kind != stp.D_FRAMES:
                    continue
                for a in stp.parse_frames(payload):
                    fa = stp.Frame.unpack(a)
                    i, where = want.get((fa.unit, fa.number & 0xFF, fa.kind), (None, None))
                    if i is not None and where in (None, fa.body[:2]):
                        got[i] = a
        return got

    def tables(self, uids: list[str], numbers: dict[str, int]) -> dict[str, stp.UnitTable]:
        """Each unit's table from register 0x40, one read of 25 B, a second where its length
        needs it."""
        first = self.exchange([stp.read(numbers[u], stp.CHIP_UNIT, stp.REG_TABLE, stp.VALUES)
                                for u in uids])
        raw: dict[str, bytes] = {}
        for i, u in enumerate(uids):
            if i in first:
                raw[u] = stp.Registers.unpack(first[i]).values
            else:
                self.problems.append(f"{u[-4:].upper()}: no answer to the table's read")
        more = [u for u in raw if raw[u][0] > stp.VALUES]
        second = self.exchange([stp.read(numbers[u], stp.CHIP_UNIT, stp.REG_TABLE + stp.VALUES,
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


class Link(Exchange):
    def __init__(self, m: Map, send: Send, receive: Receive, patience: float = 10.0,
                 answer_wait: float = 0.5, up: str | None = None,
                 say: Callable[[str], None] = lambda line: None) -> None:
        super().__init__(send, receive, answer_wait)
        self.m = m
        self.up = up                      # the file of the units that are up, None for none
        self.say = say                    # a line for the journal
        self.patience = patience          # s for *discover*'s two rounds, a few seconds
        self.found: dict[str, tuple[int, int]] = {}   # *discover*'s answers: {UID: (line, kind)}
        self.ended: int | None = None                 # event 3 and how many she found
        self.due: float | None = None                 # by when event 3 should come
        self.fell = 0                                 # how many times the lines went down
        self.order: list[tuple[int, int, str]] = []   # (line, slot, UID): the cycle's places
        self.mamka: dict = {}                         # Mamka's own two newest starts, as lines
        self.passed = time.monotonic()                # the listener's last pass, for the watchdog
        self.running = False

    # --- what comes -------------------------------------------------------------------------------

    def heard(self, datagram: bytes) -> None:
        kind, _, payload = stp.parse_datagram(datagram)
        if kind == stp.D_CYCLE:
            self.m.cycled()
        for f in stp.parse_frames(payload) if kind == stp.D_FRAMES else stp.cycle_extra(payload):
            if f[1] == stp.K_DISCOVER | stp.ANSWER:
                uid, line, k = stp.parse_discover_answer(f)
                self.found[uid.hex()] = (line, k)
                self.due = time.monotonic() + self.patience
            elif f[1] == stp.K_DIAGNOSTICS:
                with self.m.lock:
                    self.m.diagnosed(f)
            elif f[0] == stp.MAMKA and (ev := stp.parse_event(f)):
                self._event(*ev[:2])

    def _event(self, what: int, which: int) -> None:
        if what == stp.EV_FOUND:
            self.ended = which
        elif what == stp.EV_POWER or what == stp.EV_RESET:
            self._down(up_again=what == stp.EV_RESET or which in stp.LINES_UP)
        elif what == stp.EV_STARTED:
            self.m.cycled()
        elif what == stp.EV_STOPPED:
            self.m.still()

    def _down(self, up_again: bool) -> None:
        """The lines went down: no unit is up; `up_again`: she raises them and *discovers*."""
        self.fell += 1
        self.found, self.ended, self.order = {}, None, []
        self.due = time.monotonic() + self.patience if up_again else None
        with self.m.lock:
            self.m.down()
        if self.up and os.path.exists(self.up):
            os.unlink(self.up)

    # --- the listener -----------------------------------------------------------------------------

    def serve(self) -> None:
        """The listener's loop, a thread of its own beside the page's server."""
        self.running = True
        self.restore()
        while self.running:
            self.listen()
            self.passed = time.monotonic()

    def stop(self) -> None:
        self.running = False

    def listen(self) -> None:
        """One pass: what came, and a *discover* that ended, or did not in its time, finished."""
        batch = self.receive()
        if batch is None:                       # the simulator, nothing queued
            time.sleep(0.02)
        for d in batch or []:
            self.heard(d)
        if self.ended is not None or (self.due is not None and time.monotonic() > self.due):
            seen = self.finish()
            self.say(f"brought up: {len(seen)} units")
            for p in self.problems:
                self.say(p)
            for which in ("start", "the run before"):
                if which in self.mamka:
                    self.say(f"Mamka, {which}: {self.mamka[which]}")

    # --- the bring-up ---------------------------------------------------------------------------

    def bring_up(self, again: bool = False) -> list[Seen]:
        """A bring-up in one call, for the tests: `again` asks her for the lines off and on first
        (power command 3); then *discover*'s end waited for, and the rest."""
        if again:
            self.send(stp.frames_datagram([stp.power(stp.POWER_AGAIN)]))
        deadline = time.monotonic() + self.patience
        while self.ended is None and time.monotonic() < deadline:
            batch = self.receive()
            if batch is None:
                break
            for d in batch:
                self.heard(d)
        return self.finish()

    def finish(self) -> list[Seen]:
        """*Discover* ended: the numbers, the tables, the boot logs' newest start, the map, the
        settings, and the file. The units up before, a *discover* alone (power command 2) having
        found others, stay up beside them. Returns what was found; `order` is the cycle's places,
        `problems` what failed. The lines gone down meanwhile, nothing of it holds: the next event
        3 begins anew."""
        found, ended, fell = self.found, self.ended, self.fell
        self.found, self.ended, self.due = {}, None, None
        self.problems = []
        if ended is None:
            self.problems.append("no event 3: the discover's end did not come")
        elif ended != len(found):
            self.problems.append(f"Mamka found {ended}, {len(found)} came")
        found = {u: lk for u, lk in found.items() if lk[1] in SENSING_KINDS}
        with self.m.lock:
            numbers = self.m.numbers([(u, k) for u, (_, k) in found.items()])
        uids = list(found)
        got = self.exchange([stp.assign(bytes.fromhex(u), numbers[u]) for u in uids])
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
        tables = self.tables(named, numbers)
        boots = self._boot([u for u in named if u in tables], numbers, tables)
        seen = []
        for u in named:
            if u not in tables:
                continue
            t = tables[u]
            ads = sum(1 for n, p in t.chips if n < stp.CHIP_IMU and p == stp.PART_ADS1298)
            seen.append(Seen(u, found[u][0], t.kind, ads, t.version, boots.get(u, {}),
                             numbers[u]))
        if self.fell != fell:
            return []
        new = {s.uid for s in seen}
        with self.m.lock:
            still = [s for s in self.m.present.values() if s.uid not in new]
            self.m.bring_up(still + seen)
        self.order = sorted([o for o in self.order if o[2] not in new]
                            + [(found[u][0], slots[u], u) for u in new])
        self.settings([s.uid for s in seen])
        with self.m.lock:
            self.m.problems = list(self.problems)
        if self.fell != fell:
            return []
        self._write_up()
        return seen

    def _write_up(self) -> None:
        if self.up:
            with self.m.lock:
                units = [{k: getattr(s, k) for k in KEPT} for s in self.m.present.values()]
            write_whole(self.up, {"units": units, "order": self.order})

    def restore(self) -> None:
        """The map started again while the units are up: those of the file, each asked for its
        table; whoever answers is up still, and nothing is sent that would change it."""
        kept = read_up(self.up) if self.up else None
        if kept is None:
            return
        units, order = kept
        fell = self.fell
        tables = self.tables([s.uid for s in units], {s.uid: s.number for s in units})
        if self.fell != fell:
            return
        self.order = [o for o in order if o[2] in tables]
        with self.m.lock:
            self.m.bring_up([s for s in units if s.uid in tables])
            self.m.problems = list(self.problems)
        if not tables:
            os.unlink(self.up)

    def _boot(self, uids: list[str], numbers: dict[str, int], tables: dict) -> dict[str, dict]:
        """The boot log's two newest records, each NIC-SDK's 64 B in three reads: this start, and
        the run before it with its end — the map's diagnostics, as the lines a `BOOT.LOG` holds;
        Mamka's own two the same way, kept in `mamka`."""
        if stp.bootlog is None:
            self.problems.append("the boot logs not read: NIC-SDK's tools/bootlog.py not found")
            return {}
        asked = [(u, numbers[u]) for u in uids] + [(None, stp.MAMKA)]      # Mamka's own the last
        frames = []
        for _, n in asked:
            frames += [stp.boot_ask(n, 0), *stp.boot_reads(n), stp.boot_ask(n, 1),
                       *stp.boot_reads(n)]
        got = self.exchange(frames)
        out, self.mamka = {}, {}
        for k, (u, _) in enumerate(asked):
            if not all(8 * k + j in got for j in range(8)):
                self.problems.append(f"{u[-4:].upper()}: its boot log did not read" if u else
                                     "Mamka: her boot log did not read")
                continue
            names = stp.boot_names(tables[u].kind) if u else stp.BOOT_NAMES_MAMKA
            start, before = (stp.bootlog.unpack(b"".join(
                stp.Registers.unpack(got[8 * k + j]).values for j in at)) for at in
                ((1, 2, 3), (5, 6, 7)))
            d = {}
            if start is not None:
                d["start"] = stp.bootlog.line(start, names, running=True).strip()
                failed = [name for name, word in zip(names["step"], start["step"]) if name
                          and word >> 13 not in (stp.bootlog.GOOD, stp.bootlog.NOT_REACHED)]
                if failed:
                    d["steps failed"] = failed
            if before is not None:
                d["the run before"] = stp.bootlog.line(before, names).strip()
            if u:
                out[u] = d
            else:
                self.mamka = d
                if "steps failed" in d:
                    self.problems.append("Mamka: failed at her start: "
                                         + ", ".join(d["steps failed"]))
        return out

    # --- the settings -----------------------------------------------------------------------------

    def settings(self, uids: list[str]) -> None:
        """Each unit's settings from the map, as at every start; a write not done is a problem."""
        frames, whose = [], []
        with self.m.lock:
            for u in uids:
                for f in self.m.start_writes(u):
                    frames.append(f)
                    whose.append(u)
        got = self.exchange(frames)
        for i, u in enumerate(whose):
            code = stp.Frame.unpack(got[i]).body[0] if i in got else stp.NO_ANSWER
            if code != stp.DONE:
                self.problems.append(f"{u[-4:].upper()}: a setting not written, {code}")


class Hands:
    """What a person asks for on the page, over connections of their own beside the listener's:
    `way()` opens one, a transport's two callables."""

    TEST_MAX = 0x10000                  # a test's frames a unit: the running number's two bytes

    def __init__(self, m: Map, way: Callable[[], tuple[Send, Receive]]) -> None:
        self.m, self.way = m, way
        self.ex = Exchange(*way())
        self.lock = threading.Lock()                # one exchange at a time
        self.blinking: str | None = None
        self.test: dict[int, dict] = {}             # the bus test's rows, by the unit's number
        self.tester: threading.Thread | None = None
        self.test_until = 0.0

    def blink(self, uid: str | None) -> None:
        """The LED of the unit asked about blinks (chip 0x00 register 0x02), the one before
        stops."""
        frames = []
        with self.m.lock:
            for u, on in ((self.blinking, False), (uid, True)):
                e = self.m.units.get(u) if u else None
                if e and e.number and u in self.m.present:
                    frames.append(stp.blink(e.number, on))
        self.blinking = uid
        if frames:
            with self.lock:
                self.ex.exchange(frames)

    def power(self, command: int) -> None:
        """Mamka's power command, 2 *discover* alone or 3 the lines off and on; ValueError when
        she refuses it or says nothing. The listener hears what comes of it."""
        with self.lock:
            got = self.ex.exchange([stp.power(command)])
        code = stp.Frame.unpack(got[0]).body[0] if 0 in got else stp.NO_ANSWER
        if code == stp.NO_ANSWER:
            raise ValueError("no answer from Mamka")
        if code != stp.DONE:
            raise ValueError("Mamka refuses it in the active mode")

    # --- the bus test -----------------------------------------------------------------------------

    @property
    def testing(self) -> bool:
        return self.tester is not None and self.tester.is_alive()

    def test_start(self, seconds: float) -> None:
        """The bus test to every unit that is up, for this long, in the service mode."""
        with self.m.lock:
            if not self.m.service:
                raise PermissionError("the bus test only in the service mode")
            up = {s.number: s for s in self.m.present.values()}
        if self.testing:
            raise ValueError("a test is running")
        if not up:
            raise ValueError("no unit is up")
        self.test = {n: {"unit": s.uid[-4:].upper(), "line": s.line,
                         "kind": KIND_NAMES.get(s.kind, str(s.kind)), "sent": 0, "received": 0,
                         "wrong": 0, "back": 0} for n, s in sorted(up.items())}
        self.test_until = time.monotonic() + seconds
        self.tester = threading.Thread(target=self._test, daemon=True)
        self.tester.start()

    def test_stop(self) -> None:
        self.test_until = 0.0

    def _test(self) -> None:
        """Frame after frame of the test to every unit, the next once the last came back from them
        all or did not in time; once a second, and at the end, each unit's counters: the frames it
        received and its bytes in error. What is missing of those it received was lost on the way
        up, a frame damaged there failing its CRC at Mamka."""
        ex = Exchange(*self.way())
        n, count_at = 0, time.monotonic() + 1.0
        while time.monotonic() < self.test_until and n < self.TEST_MAX and self.m.service:
            for d in stp.frames_datagrams([stp.bus_test(u, n) for u in self.test]):
                ex.send(d)
            for row in self.test.values():
                row["sent"] += 1
            missing, late = set(self.test), time.monotonic() + 0.05
            while missing and time.monotonic() < late:
                batch = ex.receive()
                if batch is None:
                    break
                for d in batch:
                    kind, _, payload = stp.parse_datagram(d)
                    for f in stp.parse_frames(payload) if kind == stp.D_FRAMES else []:
                        if f[1] == stp.K_BUS_TEST and f[0] in missing and f == stp.bus_test(
                                f[0], n):
                            missing.discard(f[0])
                            self.test[f[0]]["back"] += 1
            n += 1
            if time.monotonic() >= count_at:
                self._counters(ex)
                count_at = time.monotonic() + 1.0
        self._counters(ex)

    def _counters(self, ex: Exchange) -> None:
        units = list(self.test)
        got = ex.exchange([stp.read(u, stp.CHIP_UNIT, stp.REG_BUS_TEST, stp.BUS_TEST_LEN)
                           for u in units])
        for i, a in got.items():
            r = stp.Registers.unpack(a)
            if len(r.values) == stp.BUS_TEST_LEN:
                row = self.test[units[i]]
                row["received"], row["wrong"] = struct.unpack("<HH", r.values)


class Simulated:
    """The simulator's Mamka (`suitsim.Mamka`) behind the link's router, in one process: `way()`
    is a client's transport, her answers to it alone and whatever else she sends to every client,
    her first bring-up's datagrams, queued from the start, to the first."""

    def __init__(self, mamka) -> None:
        self.mamka = mamka
        self.router = Router()
        self.first: list[bytes] = list(mamka.start())
        self.queues: list[list[bytes]] = []
        self.lock = threading.Lock()

    def way(self) -> tuple[Send, Receive]:
        queue: list[bytes] = self.first
        self.first = []
        self.queues.append(queue)
        who = len(self.queues) - 1

        def send(d: bytes) -> None:
            with self.lock:
                self._up([u for x in self.router.down(who, d) for u in self.mamka.down(x)])

        def receive() -> Optional[list[bytes]]:
            with self.lock:
                out = queue[:]
                queue.clear()
            return out or None           # she answers at once: nothing more will come

        return send, receive

    def tick(self) -> None:
        """A cycle of hers, while measuring."""
        with self.lock:
            self._up(self.mamka.tick())

    def _up(self, datagrams: list[bytes]) -> None:
        for d in datagrams:
            to_all, answers = self.router.up(d)
            for i, q in enumerate(self.queues):
                q.extend(to_all + answers.get(i, []))


class Local(Client):
    """A transport through the Mamka link on Baťa, its local socket (software/link): datagrams of
    Mamka's both ways, every one she sends coming here too; `receive` waits `wait` s for the first
    and takes what came with it; the link gone, it is connected again once it is back."""

    def __init__(self, path: str = stp.LINK_SOCKET, wait: float = 0.02) -> None:
        super().__init__(path)
        self.wait = wait
        self.connect()

    def send(self, d: bytes) -> None:
        super().send(stp.parse_frames(stp.parse_datagram(d)[2]))

    def receive(self) -> list[bytes]:
        if not self.up and not self.connect():
            time.sleep(self.wait)
            return []
        select.select([self], [], [], self.wait)
        return self.datagrams()

    def way(self) -> tuple[Send, Receive]:
        return self.send, self.receive
