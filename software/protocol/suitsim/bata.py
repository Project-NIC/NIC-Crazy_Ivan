"""Baťa's side: Mamka's datagrams in, a cycle lost asked for again, the output frames out."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from ci import btp, stp

ECG_DECIMATION = 4      # 1 920 SPS to 480, the ECG's default
HOLD = 16               # cycles a lost one is waited for before it counts as lost


@dataclass
class Bata:
    table: list                        # Mamka's units in her table's order
    rate: int = btp.RATE_128
    cls: int = btp.CLASS_512
    frames_out: list[bytes] = field(default_factory=list)
    events: int = 0
    pending: list[btp.Packet] = field(default_factory=list)
    waiting: dict = field(default_factory=dict)     # a cycle's full number -> its data places
    next: int = 0                      # the next cycle to go on
    newest: int = -1                   # the newest cycle seen
    asks: list = field(default_factory=list)        # (the first cycle, how many) to ask again
    diagnostics: dict = field(default_factory=dict)  # a unit's number -> its last Diagnostics
    meta_cycle: int = 0
    cycles: int = 0
    lost: int = 0                      # cycles that never came, even when asked again
    again: int = 0                     # cycles that came again
    empty: int = 0                     # places that should have held a frame of data
    out_of_step: int = 0               # a frame whose number is not its cycle's
    steps: int = 0                     # IMU steps put together

    def __post_init__(self) -> None:
        self.sizes = [u.place for u in self.table]
        self.ecg_units = [i for i, u in enumerate(self.table) if getattr(u, "trunk", False)]
        self.ecg = [[] for _ in self.ecg_units]
        self.ecg_first = 0
        self.assemblers = {}
        for u in self.table:
            per = stp.END_IMU if u.kind == stp.KIND_END else stp.MODULE_IMU
            self.assemblers[u.number] = stp.StepAssembler(u.imus, per)

    # --- in --------------------------------------------------------------------------------------

    def take(self, datagram: bytes) -> None:
        """A datagram: a cycle's places by the table, its frames' numbers checked against the
        header's, the seven places' frames by their kind; a jump in the cycles asked for again."""
        kind, cycle, payload = stp.parse_datagram(datagram)
        if kind == stp.D_FRAMES:
            for f in stp.parse_frames(payload):
                self.frame(f)
            return
        data, extra = stp.parse_cycle(payload, self.sizes)
        numbers = {stp.widen(cycle, f[2] | f[3] << 8) for f in data if f is not None}
        self.out_of_step += len(numbers - {cycle})
        if kind == stp.D_AGAIN:
            self.again += 1
        if cycle >= self.next and cycle not in self.waiting:
            self.waiting[cycle] = data
            for f in extra:
                self.frame(f)
        if kind == stp.D_CYCLE and cycle > self.newest + 1:
            first = self.newest + 1
            while first < cycle:
                n = min(cycle - first, stp.AGAIN_MAX)
                self.asks.append((first, n))
                first += n
        self.newest = max(self.newest, cycle)
        self.release()

    def requests(self) -> bytes | None:
        """*Send cycles again* for every jump seen, in one datagram down, or None."""
        if not self.asks:
            return None
        frames = [stp.send_again(first & 0xFFFF, n) for first, n in self.asks]
        self.asks = []
        return stp.frames_datagram(frames)

    def frame(self, frame: bytes) -> None:
        """A frame of the seven places: diagnostics, Mamka's events."""
        f = stp.Frame.unpack(frame)
        if f.kind == stp.K_DIAGNOSTICS:
            u = self.unit(f.unit)
            d = stp.Diagnostics.unpack(frame, len(stp.which_imus(f.number, u.imus)) if u else 6)
            self.diagnostics[f.unit] = d
        elif f.kind == stp.K_READ | stp.ANSWER:
            r = stp.Registers.unpack(frame)
            if r.unit == stp.MAMKA and r.chip == stp.CHIP_UNIT and r.reg == stp.REG_EVENTS:
                self.events += 1
                self.pending.append(btp.event(self.events, r.values[0], r.values[1]))

    def unit(self, number: int):
        return next((u for u in self.table if u.number == number), None)

    def release(self) -> None:
        """In order: the next cycle goes on once it is in; one missing longer than HOLD cycles is
        lost."""
        while True:
            if self.next in self.waiting:
                self.cycle(self.next, self.waiting.pop(self.next))
            elif self.newest - self.next >= HOLD:
                self.lost += 1
            else:
                return
            self.next += 1

    # --- a whole cycle ---------------------------------------------------------------------------

    def cycle(self, c: int, data: list) -> None:
        """One cycle's frames: the IMU steps from the frames, the ECG of the trunk's modules, a
        snapshot every step."""
        self.cycles += 1
        for u, f in zip(self.table, data):
            if f is None:
                self.empty += 1
                continue
            a = self.assemblers[u.number]
            before = len(a.steps)
            body = stp.Frame.unpack(f).body
            a.feed(c, body[-a.per:])                     # the steps' bytes last, 6 B or 30 B
            self.steps += len(a.steps) - before
        if c % ECG_DECIMATION == 0:
            for k, i in enumerate(self.ecg_units):
                f = data[i]
                s = int.from_bytes(f[4:7], 'big', signed=True) if f is not None else 0
                self.ecg[k].append(round(s * 8e6 / 12 / 2 ** 24))  # channel 1 in µV, gain 12
            if self.ecg and len(self.ecg[0]) == 1:
                self.ecg_first = c
        if c % stp.STEP == 0:
            self.snapshot(c)

    # --- out -------------------------------------------------------------------------------------

    def snapshot(self, cycle: int) -> None:
        every = {btp.RATE_256: 1, btp.RATE_128: 1, btp.RATE_64: 2, btp.RATE_32: 4}[self.rate]
        step = cycle // stp.STEP
        if step % every:
            return
        joints = bytes(int(128 + 100 * math.sin(cycle / stp.ADS_SPS * math.pi + i / 10)) & 0xFF
                       for i in range(127))
        contacts = 0b11 << 28 | 0b11 << 30   # the heels and the balls of the feet: standing
        pk, ecg = [btp.snapshot(step % 256, joints, contacts)], []
        if self.ecg and self.ecg[0]:
            ecg = [btp.ecg(self.ecg_first, [list(e) for e in self.ecg], ECG_DECIMATION)]
            for e in self.ecg:
                e.clear()
        if self.rate != btp.RATE_256:
            pk += ecg
        pk += self.pending
        self.pending = []
        self.frames_out.append(btp.Frame(cycle, pk, self.cls).pack())
        if self.rate == btp.RATE_256 and ecg:       # there the bulk has frames of its own
            self.frames_out.append(btp.Frame(cycle, ecg, self.cls).pack())
        # beyond the snapshots, a meta packet after every fifteenth: eight a second at 128 frames
        self.meta_cycle += 1
        if self.meta_cycle % 15 == 0:
            which = (self.meta_cycle // 15 - 1) % 8 + 1
            self.frames_out.append(btp.Frame(cycle, [self.meta_packet(which)], self.cls).pack())

    def map_units(self) -> list[btp.MapUnit]:
        """The units with their places on the body: a line's places in its slots' order."""
        return [btp.MapUnit(u.number, u.kind, btp.PLACE_LINES[u.line - 1][u.slot - 1], u.imus,
                            0x0100) for u in self.table]

    def meta_packet(self, which: int) -> btp.Packet:
        units = self.table
        if which == 1:
            return btp.meta_suit(b"SIM-0001", 1, 0, 0x0001, 0x0100, self.rate, 127, 32,
                                 len(self.ecg_units), self.map_units(), (1 << len(units)) - 1)
        if which == 2:
            return btp.meta_bones(1800, 800,
                                  [120, 500, 420, 300] + [320, 260, 190, 450, 420, 260] * 2)
        if which == 3:
            return btp.meta_joints(3, [(i // 3, i % 3 + 1, -60, 60) for i in range(64)])
        if which == 4:
            entries = [((64 + i) // 3, (64 + i) % 3 + 1, -60, 60) for i in range(63)]
            return btp.meta_joints(4, entries, list(range(32)))
        if which == 5:
            channels = bytearray()
            for u in units:
                if u.kind in (stp.KIND_EMG, stp.KIND_END):
                    d = self.diagnostics.get(u.number)
                    p, n = (d.p_on, d.n_on) if d else (0xFFFF, 0xFFFF)
                    channels += bytes(0x04 | (~p >> i & 1) | (~n >> i & 1) << 1
                                      for i in range(8 * u.ads))
            driving = next((i for i, u in enumerate(units) if u.number in self.diagnostics
                            and self.diagnostics[u.number].drives_bias), 0)
            return btp.meta_electrodes(bytes(channels), driving, 0xFFFF, 0)
        if which == 6:
            temps = [10 * d.temp_c if d else 0x7FFF
                     for d in (self.diagnostics.get(u.number) for u in units)]
            imus = sum(u.imus for u in units)
            battery = stp.Battery((3300,) * 4, 13200, -1500, (250, 260, 270), 0, 55, 6600).pack()
            return btp.meta_temperatures((temps + [0x7FFF] * btp.UNITS)[:btp.UNITS],
                                         [26] * min(imus, btp.IMUS), (300, 450), battery, 0x3FF,
                                         2100)
        if which == 7:
            return btp.meta_fatigue(bytes(btp.CHANNELS), bytes(64))
        return btp.meta_time(0, 0, 0, 0, 0, 0, 0)

    def close(self) -> None:
        for c in sorted(self.waiting):
            self.cycle(c, self.waiting.pop(c))
        if self.pending:
            self.frames_out.append(btp.Frame(self.next, self.pending, self.cls).pack())
            self.pending = []


def run_cycle(suit, bata: Bata) -> None:
    """One cycle on the wire: Mamka's datagram to Baťa, unless lost, and his asking again, answered
    from her ring."""
    d = suit.cycle()
    if d is not None:
        bata.take(d)
    ask = bata.requests()
    if ask is not None:
        for again in suit.down(ask):
            bata.take(again)
