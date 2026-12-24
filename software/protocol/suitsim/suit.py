"""The suit side: the limbs on lines 1-4, the head and the trunk on lines 5-7, all on Mamka's one
processor, line 8 a reserve; Mamka passing the frames to Baťa as they came, one datagram a cycle."""
from __future__ import annotations

import math
import random
import struct
from dataclasses import dataclass, field

from ci import stp

ADS_SPS = stp.ADS_SPS
LSB_PER_UV = 1 / 0.03974        # the ADS1298 at gain 12, ±333 mV over 24 bits: 39.74 nV a step
RING = 725                      # cycles in Mamka's ring, 1 MB, ~0.38 s

# where each module sits, by line and slot, with its IMUs (Bogatyr) and its two ADS1298, in the
# order a smaller suit takes them; an arm's line is its shoulder, upper arm, forearm and glove, a
# leg's its hip, thigh, calf and sock, or without the sock the foot's IMUs on the calf's extension
PLACES = [(1, 2, "upper arm L", 4, 2), (1, 3, "forearm L", 2, 2), (2, 2, "upper arm R", 4, 2),
          (2, 3, "forearm R", 2, 2), (3, 2, "thigh L", 4, 2), (3, 3, "calf L", 2, 2),
          (4, 2, "thigh R", 4, 2), (4, 3, "calf R", 2, 2), (6, 1, "chest and abdomen", 1, 2),
          (7, 2, "lower back", 3, 2), (7, 1, "neck and upper back", 4, 2),
          (1, 1, "shoulder L", 3, 2), (2, 1, "shoulder R", 3, 2), (3, 1, "hip L", 1, 2),
          (4, 1, "hip R", 1, 2), (5, 1, "head", 4, 2)]
TRUNK = ("chest and abdomen", "lower back", "neck and upper back")   # where the ECG shows


SWING_HZ, SWING_RATE = 0.5, 60.0    # the made-up movement: a swing in two seconds, at most 60 °/s
RAW_RATE, RAW_G = 32768 / 2000, 2048            # the raw scales: ±2000 °/s and ±16 g over 16 bits


def imu_steps(phase: float, n: int) -> list[bytes]:
    """The IMUs' steps: a slow swing about one axis, x, `phase` its angle in the swing's circle, a
    limb's further IMU swinging less. The turn, divided by the step, is the tilt's own rate, and
    the force is gravity's in the tilted IMU, so a filter that joins the two finds them agreeing."""
    out = []
    for i in range(n):
        rate = SWING_RATE / (1 + 0.05 * i)                                # °/s, at the middle
        tilt = math.radians(rate) / (2 * math.pi * SWING_HZ) * math.sin(phase)
        out.append(stp.imu_step((round(rate * math.cos(phase) * RAW_RATE), 0, 0),
                                (0, round(RAW_G * math.sin(tilt)), round(RAW_G * math.cos(tilt)))))
    return out


@dataclass
class Unit:
    """A unit on a line: its place, its number, its UID."""
    line: int
    slot: int
    name: str = ""
    number: int = 0
    imus: int = 0
    rng: random.Random = field(default_factory=lambda: random.Random(1))
    uid: bytes = b""
    kind: int = 0
    ads: int = 0                # its ADS1298 chips: two, one or none
    regs: dict = field(default_factory=dict)        # (chip, register) -> the value last written
    test: list = field(default_factory=lambda: [-1, 0, 0])  # the bus test: its last frame's number,
                                                    # the frames received, the bytes in error
    slip: int = 0               # its own count of the cycles less the suit's, 0 in step
    counted: int = 0            # the last cycle by its own count
    active: bool = False        # the active mode, from the first *start* to the lines' power off
    mamka_clean: bool = True    # no error in Mamka's frames since the last diagnostics
    boot: list = field(default_factory=list)        # its boot log, the newest first

    def __post_init__(self) -> None:
        if not self.uid:
            self.uid = bytes(self.rng.getrandbits(8) for _ in range(stp.UID_LEN))
        if not self.boot and stp.bootlog:  # this start, and a run before it ended by the power
            rsr, steps = 0b11 << 26, [1, 133, 1, 1, 12, 12, 0]       # PINRSTF and BORRSTF
            self.boot = [stp.boot_start(2, rsr, 0x0100, steps),
                         stp.boot_end(stp.boot_start(1, rsr, 0x0100, steps))]

    def table(self) -> stp.UnitTable:
        raise NotImplementedError

    def restart(self) -> None:
        """As after a reset: no number, no settings, the counters cleared, the service mode."""
        self.number, self.slot, self.slip, self.test = 0, 0, 0, [-1, 0, 0]
        self.active = False
        self.regs.clear()

    def hear(self, frame: bytes) -> bytes | None:
        """The unit's answer to a frame on its line, as the pages give it; None for none. A frame
        with a bad CRC is dropped, but for the bus test's, which counts its bytes in error.
        *Discover*'s timing is the line's, Mamka's simulator's."""
        if self.number and frame[:2] == bytes([self.number, stp.K_BUS_TEST]):
            return self._bus_test(frame)
        try:
            f = stp.Frame.unpack(frame)
        except ValueError:
            self.mamka_clean = False
            return None
        if f.kind == stp.K_HEARTBEAT:
            if stp.short_value(frame) != self.counted & 0xFFFF:     # out of step: Mamka's holds
                self.slip, self.mamka_clean = 0, False
            return None
        if f.kind == stp.K_DISCOVER:
            return None if self.number else stp.discover_answer(self.uid, self.kind)
        if f.kind == stp.K_ASSIGN:
            uid, new, slot = stp.parse_assign(frame)
            if uid != self.uid or self.number not in (0, new) or not slot:
                return None
            self.number, self.slot = new, slot
            return stp.assign_answer(f)
        everyone = f.unit in (stp.EVERY, self.number & 0xE0)        # every unit, or its whole type
        if not self.number or not (everyone or f.unit == self.number):
            return None
        if everyone:                    # a write to more than one unit is carried out unanswered
            f.unit = self.number
            if f.kind in (stp.K_WRITE, stp.K_WRITE_MANY):
                self.hear(f.pack())
            return None
        if f.kind == stp.K_READ:
            chip, reg, count = f.body[:3]
            return stp.read_answer(f, self.read(chip, reg, count))
        if f.kind == stp.K_WRITE:
            chip, reg, value = f.body[:3]
            self.regs[(chip, reg)] = value
            return stp.result(f)
        if f.kind == stp.K_GET_READY:            # its ADS1298 set, START held low, waiting; in the
            return stp.result(f, stp.REFUSED if self.active else stp.READY)    # active mode refused
        if f.kind == stp.K_WRITE_MANY:
            r = stp.Registers.unpack(frame)
            for i, v in enumerate(r.values):
                self.regs[(r.chip, r.reg + i)] = v
            return stp.result(f)
        return None

    def _bus_test(self, frame: bytes) -> bytes:
        """The test's frame as it came: its bytes in error counted, the counters cleared by the
        test's frame 0; its answer the frame of that number made anew."""
        n, wrong = stp.bus_errors(frame, self.number, self.test[0])
        if n == 0:
            self.test = [0, 0, 0]
        self.test = [n, min(self.test[1] + 1, 0xFFFF), min(self.test[2] + wrong, 0xFFFF)]
        return stp.bus_test(self.number, n)

    @property
    def drives_bias(self) -> bool:
        return self.regs.get((stp.CHIP_UNIT, stp.REG_BIAS)) == 1

    def read(self, chip: int, reg: int, count: int) -> bytes:
        """Chip 0x00's table, boot log and bus test's counters, else what was last written, 0 if
        nothing."""
        if chip == stp.CHIP_UNIT and reg == stp.REG_BUS_TEST:
            return struct.pack("<HH", *self.test[1:])[:count].ljust(count, b"\0")
        if chip == stp.CHIP_UNIT and stp.REG_TABLE <= reg < stp.REG_TABLE + stp.TABLE_MAX:
            table = self.table().pack().ljust(stp.TABLE_MAX, b"\0")
            at = reg - stp.REG_TABLE
            return table[at:at + count].ljust(count, b"\0")
        if chip == stp.CHIP_UNIT and stp.REG_BOOT <= reg < stp.REG_BOOT + stp.BOOT_LEN:
            which = self.regs.get((stp.CHIP_UNIT, stp.REG_BOOT), 0)    # the last write to 0xC0
            if which >= len(self.boot):
                return b"\xff" * count                                 # a record not kept
            at = reg - stp.REG_BOOT
            return stp.bootlog.pack(self.boot[which])[at:at + count].ljust(count, b"\xff")
        return bytes(self.regs.get((chip, reg + i), 0) for i in range(count))

    @property
    def chips(self) -> int:
        return self.ads + self.imus

    @property
    def place(self) -> int:
        """Its place of data a cycle: 60 B for a module, the glove and the sock."""
        return stp.place_len(self.kind, self.ads)

    def diagnostics(self, cycle: int, temp_c: int = 32) -> bytes:
        temps = [int((26.0 - 25) * 256)] * len(stp.which_imus(cycle, self.imus))   # LSM6DSV16X
        alive = stp.chip_bits(self.chips, [True] * self.chips)
        flags = 0xFF
        if not self.mamka_clean:
            flags &= ~stp.F_FRAMES
        if self.drives_bias:
            flags &= ~stp.F_BIAS_OFF
        self.mamka_clean = True
        return stp.Diagnostics(self.number, cycle, alive, alive, flags=flags, temp_c=temp_c,
                               low_mv=3270, imu_temps=temps).pack()

    def frames(self, cycle: int, pose: float, steps: list[bytes]) -> list[bytes | None]:
        """The unit's frame of data this cycle, in its place; one a unit."""
        return []


@dataclass
class Module(Unit):
    """A sensing module: two ADS1298 and its IMUs, up to 8 with the extension."""
    trunk: bool = False         # the ECG shows strongly on the trunk's modules
    kind: int = stp.KIND_EMG
    ads: int = 2

    def table(self) -> stp.UnitTable:
        return stp.module_table(self.uid, self.imus, ads=(stp.PART_ADS1298,) * self.ads)

    def channels(self, cycle: int, pose: float) -> list[int]:
        """Eight EMG-like channels: noise, a little muscle tone that follows the pose, the ECG."""
        t = cycle / ADS_SPS
        out = []
        for _ in range(8):
            v = self.rng.gauss(0, 1.0) * LSB_PER_UV                                  # ~1 µVrms
            v += 60 * LSB_PER_UV * abs(math.sin(pose)) * self.rng.gauss(0, 1)        # EMG, effort
            if self.trunk and (t * 1.2) % 1.0 < 0.03:                                # 72 a minute
                v += 1000 * LSB_PER_UV * math.sin((t * 1.2) % 1.0 / 0.03 * math.pi)  # R, ~1 mV
            out.append(int(max(-8388608, min(8388607, v))))
        return out

    def frames(self, cycle: int, pose: float, steps: list[bytes]) -> list[bytes | None]:
        imu = stp.imu_bytes(cycle, steps[:self.imus], stp.MODULE_IMU)
        channels = self.channels(cycle, pose)
        if self.ads == 2:
            channels += self.channels(cycle, pose)              # the second chip's eight
        return [stp.module_data(self.number, cycle, channels, imu)]


@dataclass
class Glove(Module):
    """The glove, Vešč, a unit of its own in its arm's fourth slot: one ADS1298 on the hand's 16
    electrodes and 24 IMUs, all read by its Staršaja; the sock, Kurja nožka, the same board in a
    leg's fourth slot, with four IMUs to start."""
    imus: int = stp.HAND_IMUS
    kind: int = stp.KIND_END
    ads: int = 1

    def table(self) -> stp.UnitTable:
        return stp.end_table(self.uid, self.imus)

    def frames(self, cycle: int, pose: float, steps: list[bytes]) -> list[bytes | None]:
        imu = stp.imu_bytes(cycle, steps[:self.imus], stp.END_IMU)
        return [stp.end_data(self.number, cycle, self.channels(cycle, pose), imu)]


@dataclass
class Suit:
    """Up to 16 modules, the gloves and the socks on lines 1-7 by the body's pieces, Mamka between
    them and Baťa: one datagram a cycle over the Ethernet, the frames in places of 60 B, her
    heartbeat once a second; a cycle lost on the way sent again from her ring when Baťa asks."""
    units: list[Unit]                  # the map: by line and on each line by slot
    bad_frame_rate: float = 0.0        # how often a frame reaches Mamka with a bad CRC
    lost_rate: float = 0.0             # how often a datagram does not reach Baťa
    rng: random.Random = field(default_factory=lambda: random.Random(3))
    cycle_no: int = 0
    phase: float = 0.0
    steps: list[bytes] = field(default_factory=lambda: imu_steps(0.0, 24))
    queue: list[bytes] = field(default_factory=list)       # frames for the seven places
    datagrams: list[bytes] = field(default_factory=list)   # every cycle's, as she sent it
    ring: dict = field(default_factory=dict)               # a cycle's full number -> its datagram
    stats: dict = field(default_factory=lambda: {"frames": 0, "bad": 0, "queued": 0, "lost": 0,
                                                 "again": 0})

    @classmethod
    def standard(cls, n_modules: int = 16, gloves: bool = True, socks: bool = True,
                 feet: bool = True, bare_hands: bool = False, **kw) -> "Suit":
        """The suit by PLACES; without the socks `feet` puts each foot's four IMUs on its calf's
        module, `bare_hands` each hand's four on its forearm's when there is no glove."""
        units: list[Unit] = []
        for i, (line, slot, name, imus, ads) in enumerate(PLACES[:n_modules]):
            if (feet and not socks and name.startswith("calf")) or (bare_hands and not gloves
                                                      and name.startswith("forearm")):
                imus += stp.LIMB_END_IMUS
            units.append(Module(line, slot, name, imus=imus, rng=random.Random(100 + i),
                                trunk=name in TRUNK, ads=ads))
        if gloves:
            for m in [u for u in units if u.name.startswith("forearm")]:
                units.append(Glove(m.line, 4, "glove " + m.name[-1], rng=random.Random(m.line)))
        if socks:
            for m in [u for u in units if u.name.startswith("calf")]:
                units.append(Glove(m.line, 4, "sock " + m.name[-1], imus=stp.SOCK_IMUS,
                                   rng=random.Random(10 + m.line)))
        units.sort(key=lambda u: (u.line, u.slot))
        counts = {stp.T_TWO: 0, stp.T_GLOVE: 0}
        for u in units:                    # *assign*'s, the map's, by its order here
            t = stp.T_GLOVE if u.kind == stp.KIND_END else stp.T_TWO
            counts[t] += 1
            u.number = stp.address(t, counts[t])
        return cls(units, **kw)

    def unit(self, name: str) -> Unit:
        return next(u for u in self.units if u.name == name)

    def arrive(self, frame: bytes | None) -> bytes | None:
        """A frame as it reaches Mamka: perhaps damaged, then dropped by its CRC."""
        if frame is None:
            return None
        self.stats["frames"] += 1
        if self.rng.random() < self.bad_frame_rate:
            self.stats["bad"] += 1
            bad = bytearray(frame)
            bad[self.rng.randrange(len(frame))] ^= 1 << self.rng.randrange(8)
            frame = bytes(bad)
        try:
            return stp.check(frame)
        except ValueError:
            return None

    def cycle(self) -> bytes | None:
        """One cycle: every unit's frames in its slot, the diagnostics in cycle 31 of 32, the
        datagram into the ring and onto the wire; None if it is lost on the way. Once a second,
        the cycle closed, the heartbeat with its number to every unit."""
        s = self.cycle_no
        if s % stp.STEP == 0:
            self.phase = 2 * math.pi * SWING_HZ * s / ADS_SPS
            self.steps = imu_steps(self.phase, 24)
        data = []
        for u in self.units:
            u.counted = s + u.slip
            data += [self.arrive(f) for f in u.frames(u.counted, self.phase, self.steps)]
        if s % stp.PERIOD == stp.DIAGNOSTICS_CYCLE:
            for u in self.units:
                self.put(self.arrive(u.diagnostics(u.counted)))
        extra, self.queue = self.queue[:stp.EXTRA], self.queue[stp.EXTRA:]
        d = stp.cycle_datagram(s, data, [u.place for u in self.units], extra)
        self.datagrams.append(d)
        self.ring[s] = d
        self.ring.pop(s - RING, None)
        self.cycle_no += 1
        if self.cycle_no % ADS_SPS == 0:
            for u in self.units:
                u.hear(stp.heartbeat(s))
        if self.rng.random() < self.lost_rate:
            self.stats["lost"] += 1
            return None
        return d

    def down(self, datagram: bytes) -> list[bytes]:
        """Baťa's datagram down: *send cycles again* answered from the ring, each cycle as a
        datagram of kind 2; a cycle gone from the ring is not sent."""
        _, _, payload = stp.parse_datagram(datagram)
        out = []
        for f in stp.parse_frames(payload):
            if f[0] != stp.MAMKA or f[1] != stp.K_AGAIN:
                continue                   # frames for the lines: not simulated here
            first, count = stp.parse_send_again(f)
            start = stp.widen(self.cycle_no - 1, first)
            for c in range(start, start + count):
                if c in self.ring:
                    out.append(bytes([stp.D_AGAIN]) + self.ring[c][1:])
                    self.stats["again"] += 1
        return out

    def put(self, frame: bytes | None) -> None:
        if frame is not None:
            self.queue.append(frame)
            self.stats["queued"] += 1
