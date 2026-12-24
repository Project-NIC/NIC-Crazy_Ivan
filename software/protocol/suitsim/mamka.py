"""Mamka's bring-up on paper (porjadok/SOFTWARE.md, *Bring-up*): *discover* in its two rounds on
every line, every unit without a number answering in both, each UID up to Baťa once with its line
and event 3 at the end with how many; Baťa's *assign* down the line its UID answered on, with the
slot she deals there; whatever else Baťa sends, down the line of the number it is for, or down
every line when it is for every unit or a whole type; the answers up, all in datagrams of kind 3.

**Measuring:** *start* to every unit sets her counting cycles from its number, event 6 first;
then each `tick` is a cycle, its datagram as the suit's, kept in her ring for *send cycles again*;
*stop* ends it with event 7.

No time is counted: the answers come in the order of their waits, each unit's wait starting again
at another's edge, and two units whose waits end together collide and wait anew by the attempt's
number."""
from __future__ import annotations

from dataclasses import dataclass, field

from ci import stp

from .suit import Suit, Unit

POWER_TAKEN = (stp.POWER_OFF,) + stp.LINES_UP       # the commands that stop the cycles: event 5


@dataclass
class Mamka:
    units: list[Unit]
    line_of: dict = field(default_factory=dict)     # a UID -> the line it answered on
    where: dict = field(default_factory=dict)       # a number -> its line, from *assign*
    dealt: dict = field(default_factory=dict)       # a line -> {a UID: the slot dealt it}
    collisions: int = 0
    regs: dict = field(default_factory=lambda: {stp.REG_STATE: 0x04})   # her own: the link up
    measuring: bool = False
    bms: bytes = stp.bms_block([3300] * 4, 13200, -2000, [250, 260, 240], 0, 80, 9000)
    boot: list = field(default_factory=list)        # her boot log, the newest first
    boot_at: int = 0                                # the record her chip 0x05 shows

    def __post_init__(self) -> None:
        self.suit = Suit(self.units)
        if not self.boot and stp.bootlog:  # this start, and a run before it stopped in order
            rsr, steps = 0b11 << 26, [1, None, 1, 17]                # PINRSTF and BORRSTF
            self.boot = [stp.mamka_start(2, rsr, 0x0100, steps, 13200),
                         stp.mamka_end(stp.mamka_start(1, rsr, 0x0100, steps, 13300), "command",
                                       5400, len(self.units), 0)]

    def boot_read(self, reg: int, count: int) -> bytes:
        """The record asked on her chip 0x05; 0xFF where none is kept."""
        at = reg - stp.REG_BOOT
        if not 0 <= at < stp.BOOT_LEN or self.boot_at >= len(self.boot):
            return b"\xff" * count
        return stp.bootlog.pack(self.boot[self.boot_at])[at:at + count].ljust(count, b"\xff")

    def tick(self) -> list[bytes]:
        """A cycle while measuring: its datagram; none otherwise."""
        if not self.measuring:
            return []
        d = self.suit.cycle()
        return [d] if d is not None else []

    def start(self) -> list[bytes]:
        """The lines up, as at power command 3 or 6: every unit started again with no number, then
        *discover*."""
        for u in self.units:
            u.restart()
        self.line_of, self.where, self.dealt = {}, {}, {}
        return self.discover()

    def discover(self) -> list[bytes]:
        """*Discover*'s two rounds, at power command 2 alone, with nothing powered off: who holds a
        number stays silent, and every other unit answers in both rounds, so an answer lost in the
        first comes in the second. Each UID goes up once, then event 3 with how many."""
        found: dict[bytes, bytes] = {}
        for _ in range(2):                  # the second round after the first's 700 ms silence
            for line in sorted({u.line for u in self.units}):
                for answer in self._round(line):
                    uid = stp.parse_discover_answer(answer)[0]
                    self.line_of[uid] = line
                    found.setdefault(uid, stp.with_line(answer, line))
        return stp.frames_datagrams([*found.values(), stp.event(stp.EV_FOUND, len(found), 0)])

    def _round(self, line: int) -> list[bytes]:
        waiting = [u for u in self.units if u.line == line and not u.number]
        attempt = {id(u): 0 for u in waiting}
        out = []
        while waiting:
            wait = {id(u): stp.wait_us(u.uid, attempt[id(u)]) for u in waiting}
            first = min(wait.values())
            talking = [u for u in waiting if wait[id(u)] == first]
            if len(talking) > 1:            # a bad CRC: each waits anew by its attempt's number
                self.collisions += 1
                for u in talking:
                    attempt[id(u)] += 1
                    if attempt[id(u)] > 0xFF:   # the attempt's one byte spent: silent this round
                        waiting.remove(u)
                continue
            waiting.remove(talking[0])
            answer = self.suit.arrive(talking[0].hear(stp.discover()))
            if answer is not None:
                out.append(answer)
        return out

    def _slot(self, uid: bytes, line: int) -> int | None:
        """The slot dealt to the UID on its line: the same again for an *assign* again, else the
        next free; None when the line's four are dealt."""
        on_line = self.dealt.setdefault(line, {})
        if uid not in on_line:
            if len(on_line) == 4:
                return None
            on_line[uid] = len(on_line) + 1
        return on_line[uid]

    def down(self, datagram: bytes) -> list[bytes]:
        """A datagram of kind 3 from Baťa: each frame down its line, the answers up."""
        kind, _, payload = stp.parse_datagram(datagram)
        if kind != stp.D_FRAMES:
            raise ValueError("frames come down in a datagram of kind 3")
        answers: list[bytes] = []
        again: list[bytes] = []
        for frame in stp.parse_frames(payload):
            f = stp.Frame.unpack(frame)
            if f.unit == stp.EVERY and f.kind in (stp.K_START, stp.K_STOP):
                c = stp.widen(self.suit.cycle_no, stp.short_value(frame))
                if f.kind == stp.K_START:
                    self.suit.cycle_no, self.measuring = c, True
                    for u in self.units:
                        u.active = u.active or bool(u.number)
                    answers.append(stp.event(stp.EV_STARTED, 0, c))
                else:
                    self.measuring = False
                    answers.append(stp.event(stp.EV_STOPPED, 0, c))
                continue
            if f.unit == stp.MAMKA and f.kind == stp.K_AGAIN:
                again += self.suit.down(stp.frames_datagram([frame]))
                continue
            if f.unit == stp.MAMKA:
                if f.kind == stp.K_READ:
                    chip, reg, count = f.body[:3]
                    if chip == stp.CHIP_BMS:
                        values = self.bms[reg:reg + count].ljust(count, b"\0")
                    elif chip == stp.CHIP_BOOT:
                        values = self.boot_read(reg, count)
                    else:
                        values = bytes(self.regs.get(reg + i, 0) for i in range(count))
                    answers.append(stp.read_answer(f, values))
                elif f.kind == stp.K_WRITE and f.body[0] == stp.CHIP_BOOT:
                    self.boot_at = f.body[2]                # the record asked
                    answers.append(stp.result(f))
                elif f.kind == stp.K_WRITE_MANY:
                    r = stp.Registers.unpack(frame)
                    self.regs.update({r.reg + i: v for i, v in enumerate(r.values)})
                    answers.append(stp.result(f))
                elif f.kind == stp.K_WRITE:
                    self.regs[f.body[1]] = f.body[2]
                    command = f.body[2] if f.body[1] == stp.REG_POWER else 0
                    if command == stp.POWER_DISCOVER and any(u.active for u in self.units):
                        answers.append(stp.result(f, stp.REFUSED))      # the service mode only
                        continue
                    answers.append(stp.result(f))
                    if command in POWER_TAKEN:
                        self.measuring = False
                        answers.append(stp.event(stp.EV_POWER, command, 0))
                    if command in stp.LINES_UP:
                        return stp.frames_datagrams(answers) + self.start()
                    if command == stp.POWER_DISCOVER:
                        return stp.frames_datagrams(answers) + self.discover()
                continue
            if f.kind == stp.K_ASSIGN:
                uid, new, _ = stp.parse_assign(frame)
                line = self.line_of.get(uid)
                slot = None if line is None else self._slot(uid, line)
                if slot is None:
                    continue                # a UID not found, or its line full: no answer
                frame = stp.with_slot(frame, slot)
                self.where[new] = line
            elif f.unit in self.where:
                line = self.where[f.unit]
            elif not f.unit & 0x1F:
                line = None                 # every unit, or a whole type: down every line
            else:
                continue                    # a number no unit took
            for u in self.units:
                if line in (None, u.line):
                    a = u.hear(frame)
                    if a is not None:
                        answers.append(a)
        return (stp.frames_datagrams(answers) if answers else []) + again
