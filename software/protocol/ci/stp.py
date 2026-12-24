"""CI-STP: the suit's four frames, their kinds and layouts, the units' registers, Mamka's
datagrams to Baťa and the firmware's blocks (porjadok/SOFTWARE.md).

Byte orders, as the pages give them:
- every field of 16 and 32 bits is little-endian, the frame's number and the CRC too;
- an ADS129x channel is its 3 B as the chip sends them, most significant first (two's complement);
- an IMU's temperature is its OUT_TEMP, 2 B as the chip gives them, OUT_TEMP_L first.

Where the pages leave a detail to the code, the choice is said in the docstring.
"""
from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field

from .crc import crc16, crc32

# --- the four frames and their kinds -------------------------------------------------------------

FRAME_LEN, SHORT_LEN, FIRMWARE_LEN = 34, 8, 519
DATA2_LEN = 60         # a frame of data of 60 B: a module's 0x24, the glove's and the sock's 0x25
BODY_LEN = 28          # bytes 4-31 of a frame of 34 B
SHORT_BODY = 3         # bytes 3-5 of a frame of 8 B
VALUES = 25            # the values in a read's answer or a write of several registers
ANSWER = 0x80          # bit 7 of the kind: an answer

K_DISCOVER, K_ASSIGN, K_READ, K_WRITE, K_DIRECT, K_WRITE_MANY = 0x01, 0x02, 0x03, 0x04, 0x05, 0x06
K_GET_READY, K_START, K_STOP, K_AGAIN, K_HEARTBEAT, K_MAMKA, K_BUS_TEST = range(0x10, 0x17)
K_DIAGNOSTICS = 0x21                   # 0x20, 0x22 and 0x23 free
K_DATA2 = 0x24                         # a module's data: two ADS1298 and 6 B of steps, 60 B
K_END = 0x25                           # the glove's and the sock's: 8 channels, 30 B of steps, 60 B
K_FIRMWARE = 0x30

LENGTH = {
    K_DISCOVER: 8, K_DISCOVER | ANSWER: 34, K_ASSIGN: 34, K_ASSIGN | ANSWER: 8,
    K_READ: 8, K_READ | ANSWER: 34, K_WRITE: 8, K_WRITE_MANY: 34,
    K_WRITE | ANSWER: 8, K_WRITE_MANY | ANSWER: 8, K_DIRECT: 34,
    K_GET_READY: 8, K_GET_READY | ANSWER: 8, K_START: 8, K_STOP: 8, K_AGAIN: 8,
    K_HEARTBEAT: 8, K_MAMKA: 8, K_BUS_TEST: 34,
    K_DATA2: 60, K_END: 60, K_DIAGNOSTICS: 34,
    K_FIRMWARE: 519,
}

# --- the units' numbers, the chips, the results ---------------------------------------------------

EVERY = 0x00                           # every unit; also a unit's own number before *assign*
T_MAMKA, T_TWO, T_GLOVE = 2, 3, 7   # the number's type, 7-5; 1, 4, 5 and 6 free


def address(kind_of_unit: int, n: int) -> int:
    """A unit's number: its type in bits 7-5, its number of that type, 1-31, in 4-0; 0 is every
    unit of the type."""
    return kind_of_unit << 5 | n


MAMKA = address(T_MAMKA, 1)                               # Mamka, fixed, 0x41
SENSING = frozenset(address(t, n) for t in (T_TWO, T_GLOVE) for n in range(1, 32))  # by *assign*

CHIP_UNIT, CHIP_ADS, CHIP_BMS, CHIP_ADS2 = 0x00, 0x01, 0x04, 0x06   # 0x02, 0x03 free
CHIP_BOOT = 0x05                       # Mamka's boot log, her chip 0x00's 0xC0-0xFF her events
CHIP_EVERY_IMU, CHIP_IMU = 0x0F, 0x10  # 0x10... the IMUs in the order of the unit's table

DONE, NO_ANSWER, NO_CHIP, NO_REGISTER, REFUSED = range(5)              # a write's result
READY, READY_NO_ADS, READY_IMU_MISSING, READY_NO_SETTINGS = range(4)   # *get ready*'s


def seal(body: bytes) -> bytes:
    """A frame's bytes and their CRC-16/CCITT-FALSE, little-endian."""
    return bytes(body) + struct.pack("<H", crc16(body))


def check(frame: bytes) -> bytes:
    """The frame if its length is its kind's and its CRC holds; ValueError otherwise. The length
    is checked before anything else in it is read."""
    if len(frame) < 2 or frame[1] not in LENGTH or len(frame) != LENGTH[frame[1]]:
        raise ValueError("not a frame of its kind's length")
    if struct.unpack_from("<H", frame, len(frame) - 2)[0] != crc16(frame[:-2]):
        raise ValueError("bad CRC")
    return bytes(frame)


@dataclass
class Frame:
    """A frame of 34 B, 60 B or 8 B: the unit's number, the kind, the number, the body.
    The number is the frame's, a cycle's, in data and in what goes unasked; the command's in the
    commands and their answers; the test's running number in the bus test. It takes 2 B, but 1 B
    in a frame of 8 B."""
    unit: int
    kind: int
    number: int = 0
    body: bytes = b""

    def pack(self) -> bytes:
        n = LENGTH[self.kind]
        if n == SHORT_LEN:
            head, room = bytes([self.unit & 0xFF, self.kind, self.number & 0xFF]), SHORT_BODY
        elif n in (FRAME_LEN, DATA2_LEN):
            head = struct.pack("<BBH", self.unit & 0xFF, self.kind, self.number & 0xFFFF)
            room = n - 6
        else:
            raise ValueError("a firmware block is a FirmwareFrame")
        if len(self.body) > room:
            raise ValueError(f"{room} B at most in a frame of {n} B")
        return seal(head + self.body.ljust(room, b"\0"))

    @classmethod
    def unpack(cls, frame: bytes) -> "Frame":
        b = check(frame)
        if len(b) == SHORT_LEN:
            return cls(b[0], b[1], b[2], b[3:6])
        if len(b) == FIRMWARE_LEN:
            raise ValueError("a firmware block is a FirmwareFrame")
        return cls(b[0], b[1], struct.unpack_from("<H", b, 2)[0], b[4:-2])

    @property
    def is_answer(self) -> bool:
        return bool(self.kind & ANSWER)


def u16(v: int) -> bytes:
    return struct.pack("<H", v & 0xFFFF)


def widen(near: int, low: int) -> int:
    """The full cycle count nearest `near` whose low 16 bits are `low`: the frames' numbers
    wrap after 34 s, and Mamka and Baťa keep the whole count."""
    d = (low - near) & 0xFFFF
    return near + d - 0x10000 if d >= 0x8000 else near + d


# --- the commands and their answers ---------------------------------------------------------------

def discover(number: int = 0) -> bytes:
    """To every unit: whoever has no number answers, in the second round again."""
    return Frame(EVERY, K_DISCOVER, number).pack()


UID_LEN = 12
WAIT_STEP_US = 10      # a unit waits CRC-16 of its UID × 10 µs before it answers *discover*


def wait_us(uid: bytes, attempt: int = 0) -> int:
    """The wait before *discover*'s answer: the CRC-16 over the 96-bit UID; after the n-th
    collision the UID's n-th half-word, little-endian, the six in turn. A CRC over the UID and
    anything after it is the same for two UIDs whose CRCs are, the CRC being linear, so it would
    not part them; two UIDs differ in some half-word, so the sixth attempt parts them at the
    latest."""
    if len(uid) != UID_LEN:
        raise ValueError("the UID is 96 bits, 12 B")
    if attempt == 0:
        return WAIT_STEP_US * crc16(uid)
    return WAIT_STEP_US * struct.unpack_from("<H", uid, 2 * ((attempt - 1) % 6))[0]


def discover_answer(uid: bytes, kind: int, number: int = 0) -> bytes:
    """0x81 from a unit with no number yet, so its byte 0 is 0: the whole UID, a zero where Mamka
    writes the line, the unit's kind as its table gives it, then zeros."""
    if len(uid) != UID_LEN or kind not in (KIND_EMG, KIND_END):
        raise ValueError("the UID is 12 B, the kind a module's or the glove's")
    return Frame(EVERY, K_DISCOVER | ANSWER, number, uid + bytes([0, kind])).pack()


def with_line(frame: bytes, line: int) -> bytes:
    """Mamka's touch on a *discover* answer: the line it came in on, written after the UID, and
    the CRC made again."""
    f = Frame.unpack(frame)
    if f.kind != K_DISCOVER | ANSWER or not 1 <= line <= 8:
        raise ValueError("a discover answer and a line 1-8")
    body = bytearray(f.body)
    body[UID_LEN] = line
    return Frame(f.unit, f.kind, f.number, bytes(body)).pack()


def parse_discover_answer(frame: bytes) -> tuple[bytes, int, int]:
    """The UID, the line (0 before Mamka wrote it), the unit's kind."""
    f = Frame.unpack(frame)
    if f.kind != K_DISCOVER | ANSWER:
        raise ValueError("not a discover answer")
    return f.body[:UID_LEN], f.body[UID_LEN], f.body[UID_LEN + 1]


def assign(uid: bytes, new: int, slot: int = 0, number: int = 0) -> bytes:
    """To every unit, the UID, the new number and the slot: the unit with that UID takes them.
    Baťa sends the slot 0 and Mamka writes the one she deals on the UID's line."""
    if len(uid) != UID_LEN or new not in SENSING or not 0 <= slot <= 4:
        raise ValueError("a UID of 12 B, a sensing unit's number and a slot 1-4, 0 to be dealt")
    return Frame(EVERY, K_ASSIGN, number, uid + bytes([new, slot])).pack()


def with_slot(frame: bytes, slot: int) -> bytes:
    """Mamka's touch on *assign*: the slot she deals on the line, and the CRC made again."""
    f = Frame.unpack(frame)
    if f.kind != K_ASSIGN or not 1 <= slot <= 4:
        raise ValueError("assign and a slot 1-4")
    body = bytearray(f.body)
    body[UID_LEN + 1] = slot
    return Frame(f.unit, f.kind, f.number, bytes(body)).pack()


def parse_assign(frame: bytes) -> tuple[bytes, int, int]:
    f = Frame.unpack(frame)
    if f.kind != K_ASSIGN:
        raise ValueError("not assign")
    return f.body[:UID_LEN], f.body[UID_LEN], f.body[UID_LEN + 1]


def assign_answer(to: Frame, code: int = DONE) -> bytes:
    """*Assign*'s answer from the new number: the result and the slot the unit took, so Baťa
    knows the order of the cycle's places."""
    new, slot = to.body[UID_LEN], to.body[UID_LEN + 1]
    return Frame(new, K_ASSIGN | ANSWER, to.number, bytes([code, slot])).pack()


def parse_assign_answer(frame: bytes) -> tuple[int, int, int]:
    """The new number, the result, the slot."""
    f = Frame.unpack(frame)
    if f.kind != K_ASSIGN | ANSWER:
        raise ValueError("not assign's answer")
    return f.unit, f.body[0], f.body[1]


def result(to: Frame, code: int = DONE, unit: int | None = None) -> bytes:
    """The short answer to a question: its kind with bit 7, its command's number, the result.
    *Assign*'s comes from the new number."""
    return Frame(to.unit if unit is None else unit, to.kind | ANSWER, to.number,
                 bytes([code])).pack()


def read(unit: int, chip: int, reg: int, count: int, number: int = 0) -> bytes:
    if not 1 <= count <= VALUES:
        raise ValueError("1-25 registers")
    return Frame(unit, K_READ, number, bytes([chip, reg, count])).pack()


@dataclass
class Registers:
    """A read's answer or a write of several registers: the chip, the first register, the count
    and up to 25 B of values, in bytes 4-31."""
    unit: int
    kind: int
    number: int
    chip: int
    reg: int
    values: bytes

    def pack(self) -> bytes:
        if not 1 <= len(self.values) <= VALUES:
            raise ValueError("1-25 values")
        return Frame(self.unit, self.kind, self.number,
                     bytes([self.chip, self.reg, len(self.values)]) + self.values).pack()

    @classmethod
    def unpack(cls, frame: bytes) -> "Registers":
        f = Frame.unpack(frame)
        if f.kind not in (K_READ | ANSWER, K_WRITE_MANY):
            raise ValueError("not registers")
        chip, reg, count = f.body[:3]
        return cls(f.unit, f.kind, f.number, chip, reg, f.body[3:3 + count])


def read_answer(to: Frame, values: bytes) -> bytes:
    """The values a read asked for, with its command's number back."""
    chip, reg, _ = to.body
    return Registers(to.unit, K_READ | ANSWER, to.number, chip, reg, bytes(values)).pack()


def unasked(unit: int, chip: int, reg: int, values: bytes, cycle: int) -> bytes:
    """What a unit sends by itself: a read's answer nobody asked, the cycle's number in it."""
    return Registers(unit, K_READ | ANSWER, cycle, chip, reg, bytes(values)).pack()


def write(unit: int, chip: int, reg: int, value: int, number: int = 0) -> bytes:
    """One register in 8 B."""
    return Frame(unit, K_WRITE, number, bytes([chip, reg, value & 0xFF])).pack()


def write_many(unit: int, chip: int, reg: int, values: bytes, number: int = 0) -> bytes:
    """Up to 25 registers from `reg` in 34 B, carried out by the unit as a whole."""
    return Registers(unit, K_WRITE_MANY, number, chip, reg, bytes(values)).pack()


def direct(unit: int, chip: int, raw: bytes, number: int = 0) -> bytes:
    """Up to 26 B the unit passes to the chip as they are, for debugging; no answer."""
    if not 1 <= len(raw) <= 26:
        raise ValueError("1-26 bytes")
    return Frame(unit, K_DIRECT, number, bytes([chip, len(raw)]) + raw).pack()


def get_ready(unit: int, number: int = 0) -> bytes:
    return Frame(unit, K_GET_READY, number).pack()


def start(first_cycle: int, number: int = 0) -> bytes:
    """To every unit: the first cycle's number, which every unit counts its cycles from."""
    return Frame(EVERY, K_START, number, u16(first_cycle)).pack()


def stop(cycle: int, number: int = 0) -> bytes:
    """The cycle from which the data no longer count; START stays high."""
    return Frame(EVERY, K_STOP, number, u16(cycle)).pack()


def heartbeat(cycle: int) -> bytes:
    """Mamka's every second, sent as she closes a cycle, with that cycle's number: before the next
    one's first frame comes in, she and every unit count the same."""
    return Frame(EVERY, K_HEARTBEAT, 0, u16(cycle)).pack()


def mamka(unit: int) -> bytes:
    """*Mamka?*, after 3 s without a heartbeat."""
    return Frame(unit, K_MAMKA).pack()


AGAIN_MAX = 255        # cycles one *send cycles again* asks for


def send_again(first_cycle: int, count: int, number: int = 0) -> bytes:
    """Baťa to Mamka: *send cycles again*, the first cycle's number (16 bits, the frames') and how
    many, from her ring."""
    if not 1 <= count <= AGAIN_MAX:
        raise ValueError("1 to 255 cycles")
    return Frame(MAMKA, K_AGAIN, number, u16(first_cycle) + bytes([count])).pack()


def parse_send_again(frame: bytes) -> tuple[int, int]:
    """The first cycle's 16 bits and how many."""
    f = Frame.unpack(frame)
    if f.kind != K_AGAIN:
        raise ValueError("not *send cycles again*")
    return struct.unpack_from("<H", f.body)[0], f.body[2]


def short_value(frame: bytes) -> int:
    """The 2 B in bytes 3-4 of *start*, *stop*, *heartbeat* and *send cycles again*."""
    return struct.unpack_from("<H", check(frame), 3)[0]


# --- the bus test --------------------------------------------------------------------------------

def prbs9(n: int, state: int = 0x1FF) -> bytes:
    """PRBS-9, x^9 + x^5 + 1, as Osmocom's libosmocore implements ITU-T O.150's 2^9 - 1, bit by
    bit, most significant first in each byte."""
    out = bytearray()
    for _ in range(n):
        byte = 0
        for _ in range(8):
            bit = ((state >> 8) ^ (state >> 4)) & 1
            state = ((state << 1) | bit) & 0x1FF
            byte = byte << 1 | bit
        out.append(byte)
    return bytes(out)


PRBS9_PERIOD = 511     # bytes: 511 bits, and 8 shares no factor with 511
_PRBS9 = prbs9(PRBS9_PERIOD)


def pattern(n: int) -> bytes:
    """Frame n's 28 B: the sequence's bytes 28n to 28n + 27, running on and repeating every 511."""
    return bytes(_PRBS9[(BODY_LEN * n + k) % PRBS9_PERIOD] for k in range(BODY_LEN))


def bus_test(unit: int, n: int) -> bytes:
    """The test's running number in bytes 2-3, the pattern in 4-31; the same kind both ways."""
    return Frame(unit, K_BUS_TEST, n, pattern(n)).pack()


def bus_errors(came: bytes, unit: int, last: int = -1) -> tuple[int, int]:
    """A test's frame as it came: its running number and its bytes in error against the frame that
    number asks for, a byte missing or too many one more. The CRC is not asked, a frame damaged on
    the way being what the test counts; the number may be what was damaged, so it is the frame's
    own or the one after `last`, whichever leaves fewer bytes in error."""
    best = None
    for n in {struct.unpack_from("<H", came, 2)[0] if len(came) >= 4 else 0, (last + 1) & 0xFFFF}:
        wrong = sum(a != b for a, b in zip(came, bus_test(unit, n))) + abs(len(came) - FRAME_LEN)
        if best is None or wrong < best[1]:
            best = n, wrong
    return best


# --- a unit's data --------------------------------------------------------------------------------

ADS_SPS = 1920         # the EMG's rate; 3 840 the setting to try, with a step of 32
STEP = 16              # cycles a step: 16 ADS samples at 1 920 SPS, 1/120 s
PERIOD = 32            # cycles between a unit's diagnostics
IMU_HZ, IMU_SAMPLES = 960, 8   # every IMU: the 800 Hz setting under REF; eight samples a step
IMU_STEP_LEN = 12      # an IMU's step: the turn and the mean force, three i16 each
MODULE_IMU, END_IMU = 6, 30   # IMU bytes a frame: a module's, up to 8 IMUs; the glove's, the sock's


def s24(b: bytes) -> int:
    v = int.from_bytes(b, "big")
    return v - (1 << 24) if v & 0x800000 else v


def b24(v: int) -> bytes:
    return (v & 0xFFFFFF).to_bytes(3, "big")


def imu_step(turn: tuple[int, int, int], force: tuple[int, int, int]) -> bytes:
    """An IMU's 12 B: the step's turn divided by the step, then its mean force, three i16 each in
    the raw scales of ±2000 °/s and ±16 g. The turn first is the code's choice."""
    return struct.pack("<3h3h", *turn, *force)


def imu_bytes(cycle: int, steps: list[bytes], per_frame: int) -> bytes:
    """A unit's IMU bytes in this cycle's frame of data: its steps one after another in its
    table's order, the frame whose number mod STEP is k carrying bytes per_frame × k on, zeros
    past the last."""
    stream = b"".join(steps)
    if len(stream) > STEP * per_frame:
        raise ValueError(f"more steps than {STEP} frames hold")
    k = cycle % STEP
    return stream[per_frame * k:per_frame * (k + 1)].ljust(per_frame, b"\0")


def frames_for(imus: int, per_frame: int) -> int:
    """How many frames of the STEP a unit's steps take: a module's four 8, six 12, eight all 16; the
    glove's 24 ten."""
    return -(-imus * IMU_STEP_LEN // per_frame)


class StepAssembler:
    """One unit's IMU steps put together from its frames of data: an IMU's step is whole when
    every frame holding its bytes came in the same step; a frame lost loses only the steps in it."""

    def __init__(self, imus: int, per_frame: int) -> None:
        self.imus, self.per = imus, per_frame
        self.period: int | None = None
        self.stream = bytearray(STEP * per_frame)
        self.got: set[int] = set()
        self.steps: list[tuple[int, int, bytes]] = []    # (cycle // STEP, the IMU, 12 B)

    def feed(self, cycle: int, imu: bytes) -> None:
        period, k = divmod(cycle, STEP)
        if period != self.period:
            self.period, self.got = period, set()
        self.stream[self.per * k:self.per * (k + 1)] = imu
        self.got.add(k)
        for i in range(self.imus):
            first, last = IMU_STEP_LEN * i // self.per, (IMU_STEP_LEN * (i + 1) - 1) // self.per
            if last == k and all(j in self.got for j in range(first, last + 1)):
                self.steps.append((period, i, bytes(self.stream[12 * i:12 * i + 12])))


def module_data(unit: int, cycle: int, channels: list[int], imu: bytes) -> bytes:
    """A module's frame of data: 0x24, 60 B, both chips' sixteen channels as the chips send them
    and 6 B of IMU steps after them."""
    if len(channels) != 16 or len(imu) != MODULE_IMU:
        raise ValueError("16 channels and 6 IMU bytes")
    return Frame(unit, K_DATA2, cycle, b"".join(b24(c) for c in channels) + imu).pack()


def end_data(unit: int, cycle: int, channels: list[int], imu: bytes) -> bytes:
    """The glove's and the sock's frame of data: 0x25, 60 B, its ADS1298's eight channels as the
    chip sends them in bytes 4-27, as a module's first chip's, and 30 B of its IMUs' steps in bytes
    28-57."""
    if len(channels) != 8 or len(imu) != END_IMU:
        raise ValueError("8 channels and 30 IMU bytes")
    return Frame(unit, K_END, cycle, b"".join(b24(c) for c in channels) + imu).pack()


def parse_data(frame: bytes) -> tuple[int, int, list[int], bytes]:
    """The unit, the cycle's 16 bits, the 16 or 8 channels and the IMU bytes of 0x24 or 0x25:
    6 B after a module's sixteen channels, 30 B after the glove's and the sock's eight."""
    f = Frame.unpack(frame)
    if f.kind not in (K_DATA2, K_END):
        raise ValueError("not data")
    n = 16 if f.kind == K_DATA2 else 8
    words = bytearray(4 * n)                 # each 24-bit sample at the top of a 32-bit word,
    words[0::4], words[1::4], words[2::4] = (f.body[0:3 * n:3], f.body[1:3 * n:3],
                                             f.body[2:3 * n:3])
    channels = [v >> 8 for v in struct.unpack(f">{n}i", words)]   # shifted down with its sign
    return f.unit, f.number, channels, f.body[3 * n:]


# --- the glove's and the sock's IMUs, read by Staršaja herself (rubaska/HARDWARE.md, the glove) ---

END_BUSES, END_BRANCHES, BRANCH_IMUS = 2, 6, 2  # her two I3Cs, six branches each, two IMUs a branch
END_IMUS = END_BUSES * END_BRANCHES * BRANCH_IMUS  # 24 places on the board


def end_steps(steps: list[bytes | None]) -> list[bytes]:
    """Staršaja's IMU steps for her frames of data, in her table's order, the order of her
    branches, I3C1's first: an IMU that did not answer in the step gives zeros."""
    if len(steps) > END_IMUS:
        raise ValueError("24 places at most")
    if any(s is not None and len(s) != IMU_STEP_LEN for s in steps):
        raise ValueError("12 B an IMU")
    return [s or bytes(IMU_STEP_LEN) for s in steps]


# --- the diagnostics ------------------------------------------------------------------------------

F_BIAS_SKIN, F_FRAMES, F_BIAS_SET, F_BIAS_OFF = 1, 2, 4, 8     # byte 16's bits, the rest 1

DIAGNOSTICS_CYCLE = 31     # every unit's in the cycle whose number mod PERIOD is 31
IMU_TEMPS = 6              # IMU temperatures a diagnostics frame
TEMPS_AT = 15              # byte 19 of the frame: the IMUs' temperatures, six at most
RESET_AT = 27              # byte 31 of the frame: the last reset's cause (porjadok, Watchdogs)
(RESET_SUPPLY, RESET_IWDG, RESET_FAULT, RESET_ECC, RESET_CLOCK, RESET_ASKED,
 RESET_PIN) = range(7)


def mv_byte(mv: int) -> int:
    """The lowest 3.3 V in 10 mV above 2.00 V; 4.55 V and more read 255."""
    return max(0, min(255, (mv - 2000) // 10))


def byte_mv(b: int) -> int:
    return 2000 + 10 * b


def temp_c(out_temp: int) -> float:
    """An IMU's OUT_TEMP in °C: the LSM6DSV16X's 256 LSB/°C, 0 at 25 °C (DS13510 Rev 4, table 6
    and its note 3)."""
    return out_temp / 256 + 25


def which_imus(cycle: int, imus: int) -> range:
    """The six IMUs whose temperatures this diagnostics carries, by turns by the frame's number:
    the glove's 24 in four diagnostics, from 6 × ((cycle // 32) mod ⌈n / 6⌉) on (Porjadok,
    SOFTWARE)."""
    turns = max(1, -(-imus // IMU_TEMPS))
    first = IMU_TEMPS * ((cycle // PERIOD) % turns)
    return range(first, min(first + IMU_TEMPS, imus))


def tone(samples: list[int], first: int = 0) -> float:
    """The AC lead-off's tone at fDR / 4 in one channel's samples (32 in a diagnostics period):
    their sum against exp(-j pi n / 2), four samples a period, n counted from the cycle's number
    `first`; the amplitude in the samples' own units."""
    re = im = 0
    for n, x in enumerate(samples, first):
        k = n % 4
        if k == 0:
            re += x
        elif k == 1:
            im -= x
        elif k == 2:
            re -= x
        else:
            im += x
    return 2 * math.hypot(re, im) / len(samples)


def on_skin(tones: list[float], threshold: float) -> int:
    """One chip's eight pairs from their channels' tones in a check's period, every P and N
    input excited together: 1 on the skin where the tone stays under the threshold, found by
    testing. A channel at a rail, which marks its pair off too, is left to the firmware."""
    bits = 0
    for i, a in enumerate(tones[:8]):
        if a < threshold:
            bits |= 1 << i
    return bits


def skin_word(first: int, second: int = 0xFF) -> int:
    """The 16 electrodes' word of a module: the first chip's eight in the low byte, the second's
    in the high one, ones for a chip not fitted."""
    return first & 0xFF | (second & 0xFF) << 8


@dataclass
class Diagnostics:
    """Every unit's frame 0x21, once every 32 cycles: its bits are 1 while all is well."""
    unit: int
    cycle: int
    alive: int = 0xFFFFFFFF        # a bit a chip in the order of the unit's table, unused 1
    clean: int = 0xFFFFFFFF        # without an error over the 32 samples, the same bits
    p_on: int = 0xFFFF             # P1-P16 on the skin, the second chip's eight in the high byte
    n_on: int = 0xFFFF             # N1-N16
    flags: int = 0xFF              # bit 0 the bias electrode on the skin, 1 Mamka's frames clean,
                                   # 2 PD_RLD as set, 3 PD_RLD as read back: 1 the driver off
    temp_c: int = 0                # the processor's, signed
    low_mv: int = 3300             # the lowest 3.3 V since the last
    imu_temps: list[int] = field(default_factory=list)   # OUT_TEMP, six at most
    reset: int = RESET_SUPPLY      # the last reset's cause, 0-6

    def pack(self) -> bytes:
        if len(self.imu_temps) > IMU_TEMPS:
            raise ValueError("six IMU temperatures at most")
        body = struct.pack("<IIHHBbB", self.alive, self.clean, self.p_on, self.n_on, self.flags,
                           self.temp_c, mv_byte(self.low_mv))
        body += b"".join(struct.pack("<h", t) for t in self.imu_temps)
        body = body.ljust(RESET_AT, b"\0") + bytes([self.reset])
        return Frame(self.unit, K_DIAGNOSTICS, self.cycle, body).pack()

    @classmethod
    def unpack(cls, frame: bytes, imus: int = IMU_TEMPS) -> "Diagnostics":
        """`imus`: how many temperatures this one carries, which the unit's table tells."""
        f = Frame.unpack(frame)
        if f.kind != K_DIAGNOSTICS:
            raise ValueError("not diagnostics")
        alive, clean, p, n, flags, t, mv = struct.unpack_from("<IIHHBbB", f.body)
        temps = [struct.unpack_from("<h", f.body, TEMPS_AT + 2 * i)[0] for i in range(min(imus, 6))]
        return cls(f.unit, f.number, alive, clean, p, n, flags, t, byte_mv(mv), temps,
                   f.body[RESET_AT])

    @property
    def drives_bias(self) -> bool:
        """The unit's bias driver on, as read back from its chip: true in one unit of the suit."""
        return not self.flags & F_BIAS_OFF

    @property
    def all_well(self) -> bool:
        """The scan for all ones: a zero is looked into only when found. The bias driver's bit is
        left out, 0 in the one unit that drives it."""
        return ((self.alive & self.clean) == 0xFFFFFFFF and (self.p_on & self.n_on) == 0xFFFF
                and self.flags | F_BIAS_OFF == 0xFF)


def chip_bits(chips: int, ok: list[bool]) -> int:
    """The alive or clean word: a bit a chip, 1 for well, the unused bits 1."""
    word = 0xFFFFFFFF
    for i in range(chips):
        if not ok[i]:
            word &= ~(1 << i)
    return word


# --- the registers of chip 0x00 ------------------------------------------------------------------

REG_BIAS, REG_IMU_MODE = 0x00, 0x01            # the settings, 0x00-0x3F
REG_LED = 0x02                                 # a module's status LED, 1 blinking; not kept
REG_SHIELD = 0x03                              # the strip's ground layer: 0 on ground, 1 driven
REG_CHECK = 0x04                               # the lead-off check: 1 one in the next period
REG_BUS_TEST, BUS_TEST_LEN = 0x30, 4           # the test's counters, read only: the frames
                                               # received, the bytes in error, u16 each
REG_TABLE = 0x40                               # the unit's table, read only, 0x40-0x7F
TABLE_MAX = 0x40                               # its 64 B at most
REG_FIRMWARE = 0x80                            # the firmware's update, 0x80-0xBF
REG_EVENTS = 0xC0                              # Mamka's, 0xC0-0xFF
REG_BOOT = 0xC0                                # the boot log, 0xC0-0xFF, below: a sensing unit's
                                               # on its chip 0x00, Mamka's on her chip 0x05

KIND_EMG, KIND_END = 1, 2       # a module, the glove and the sock; 3 and 4 free


def blink(unit: int, on: bool, number: int = 0) -> bytes:
    """The map's application finding a module: its status LED blinking, or back to the
    firmware's own."""
    return write(unit, CHIP_UNIT, REG_LED, int(on), number)


def lead_off_check(unit: int = 0, number: int = 0) -> bytes:
    """Baťa asking for the lead-off check, never while recording: one in the next diagnostics
    period of 32 cycles, its bits in that period's diagnostics; unit 0 every unit."""
    return write(unit, CHIP_UNIT, REG_CHECK, 1, number)

FW_MODULE, FW_GLOVE, FW_MAMKA = 1, 2, 6     # 3-5 free
PART_ADS1298, PART_LSM6DSV16X = 1, 2           # 3-5 free


@dataclass
class UnitTable:
    """From register 0x40 of chip 0x00, read only, within 0x40-0x7F: the length, the unit's kind,
    the firmware's kind and version, the UID; the chips other than the IMUs, 2 B each, their number
    and their part; then how many IMUs and 1 B each, its part, the IMUs numbered from 0x10 on.
    `chips` holds them all as (number, part)."""
    kind: int
    firmware: int
    version: int
    uid: bytes
    chips: list[tuple[int, int]] = field(default_factory=list)

    def pack(self) -> bytes:
        if len(self.uid) != UID_LEN:
            raise ValueError("the UID is 12 B")
        others = [(n, p) for n, p in self.chips if n < CHIP_IMU]
        imus = [p for n, p in self.chips if n >= CHIP_IMU]
        numbers = [n for n, _ in self.chips if n >= CHIP_IMU]
        if numbers != list(range(CHIP_IMU, CHIP_IMU + len(imus))):
            raise ValueError("the IMUs numbered from 0x10 on, in order")
        body = struct.pack("<BBH", self.kind, self.firmware, self.version) + self.uid
        body += bytes([len(others)]) + b"".join(bytes([n, p]) for n, p in others)
        body += bytes([len(imus)]) + bytes(imus)
        if 1 + len(body) > TABLE_MAX:
            raise ValueError("the table fills 0x40-0x7F at most")
        return bytes([1 + len(body)]) + body

    @classmethod
    def unpack(cls, b: bytes) -> "UnitTable":
        if len(b) < 18 or len(b) < b[0]:
            raise ValueError("a table too short")
        kind, fw, ver = struct.unpack_from("<BBH", b, 1)
        chips = [(b[18 + 2 * i], b[19 + 2 * i]) for i in range(b[17])]
        at = 18 + 2 * b[17]
        chips += [(CHIP_IMU + i, b[at + 1 + i]) for i in range(b[at])]
        return cls(kind, fw, ver, bytes(b[5:17]), chips)

    def reads(self) -> list[tuple[int, int]]:
        """The reads that take it, (the first register, the count), 25 B at a time."""
        n = len(self.pack())
        return [(REG_TABLE + i, min(VALUES, n - i)) for i in range(0, n, VALUES)]


MODULE_IMUS, LIMB_END_IMUS = 8, 4   # a module's places: 4 on its two buses, 8 with the extension;
                                    # the foot's on the calf, a bare hand's on the forearm


def module_table(uid: bytes, imus: int = 4, version: int = 0x0100, imu: int = PART_LSM6DSV16X,
                 ads: tuple[int, ...] = (PART_ADS1298, PART_ADS1298)) -> UnitTable:
    """A sensing module's: its first ADS1298 at 0x01, the second at 0x06, its IMUs from 0x10, up to
    8 with the extension's switch."""
    if not 0 <= imus <= MODULE_IMUS:
        raise ValueError("0 to 8 IMUs")
    chips = [(CHIP_ADS, ads[0])] + ([(CHIP_ADS2, ads[1])] if len(ads) > 1 else [])
    chips += [(CHIP_IMU + i, imu) for i in range(imus)]
    return UnitTable(KIND_EMG, FW_MODULE, version, uid, chips)


HAND_IMUS, SOCK_IMUS = 24, 4       # the glove's all 24 places; the sock's four to start, up to 8


def end_table(uid: bytes, imus: int = HAND_IMUS, version: int = 0x0100,
              imu: int = PART_LSM6DSV16X) -> UnitTable:
    """The glove's, and the sock's, the same board: its ADS1298 at 0x01, its IMUs from 0x10 in the
    frame's order, the order of Staršaja's branches; 0x10-0x27 for the glove's 24."""
    if not 1 <= imus <= END_IMUS:
        raise ValueError("1 to 24 IMUs")
    chips = [(CHIP_ADS, PART_ADS1298)]
    chips += [(CHIP_IMU + i, imu) for i in range(imus)]
    return UnitTable(KIND_END, FW_GLOVE, version, uid, chips)


# --- into Baťa: Mamka's datagrams ----------------------------------------------------------------

PLACE = FRAME_LEN      # a place of 34 B: the seven places more
EXTRA = 7              # places a cycle for the diagnostics, the answers and Mamka's own: twenty
                       # units of 60 B and eight would be 1 480 B, past one frame's 1 472
HEADER_LEN = 8         # the datagram's: its kind, 0, the cycle's number (u32), the length (u16)
DATAGRAM_MAX = 1472    # a UDP datagram in one Ethernet frame
BATA_ADDRESS, MAMKA_ADDRESS = "172.31.255.1", "172.31.255.2"   # a /30 of their own, RFC 1918
UDP_PORT = 61000       # on both ends: above Linux's ephemeral ports, never assigned (RFC 6335, 6)
LINK_SOCKET = "/run/mamka-link/link.sock"   # on Baťa: the Mamka link's, the services' way to her
D_CYCLE, D_AGAIN, D_FRAMES = 1, 2, 3     # a cycle, a cycle sent again, frames one after another


def place_len(kind: int, ads: int = 0) -> int:
    """A unit's place of data a cycle, by its kind: 60 B for a module, its frame 0x24, and for the
    glove and the sock, 0x25; 34 B for every other."""
    return DATA2_LEN if ads == 2 or kind == KIND_END else PLACE


def places(frames: list[bytes | None], sizes: list[int]) -> bytes:
    """Frames as they came, each from its place's start, zeros after a short one; None an empty
    place. `sizes` gives every place's length."""
    if len(frames) != len(sizes):
        raise ValueError("a size for every place")
    out = bytearray()
    for f, n in zip(frames, sizes):
        f = f or b""
        if len(f) > n:
            raise ValueError("a frame longer than its place")
        out += f + bytes(n - len(f))
    return bytes(out)


def parse_places(stream: bytes, sizes: list[int]) -> list[bytes | None]:
    """The places by `sizes`: a frame by its kind's length, None for an empty one (kind 0)."""
    if len(stream) != sum(sizes):
        raise ValueError("the places do not fill the cycle")
    out, pos = [], 0
    for n in sizes:
        kind = stream[pos + 1]
        if kind == 0:
            out.append(None)
        else:
            if kind not in LENGTH:
                raise ValueError(f"no kind 0x{kind:02X}")
            if LENGTH[kind] > n:
                raise ValueError("a frame longer than its place")
            out.append(bytes(stream[pos:pos + LENGTH[kind]]))
        pos += n
    return out


def datagram(kind: int, cycle: int, payload: bytes) -> bytes:
    """A header of 8 B and what follows: the kind, a byte reserved, the cycle's full number, the
    payload's length."""
    if kind not in (D_CYCLE, D_AGAIN, D_FRAMES):
        raise ValueError("a datagram is a cycle, a cycle again or frames")
    if HEADER_LEN + len(payload) > DATAGRAM_MAX:
        raise ValueError("1 472 B at most")
    return struct.pack("<BBIH", kind, 0, cycle & 0xFFFFFFFF, len(payload)) + payload


def parse_datagram(d: bytes) -> tuple[int, int, bytes]:
    """The kind, the cycle's full number and the payload; ValueError if the length is not its."""
    if len(d) < HEADER_LEN:
        raise ValueError("shorter than its header")
    kind, _, cycle, n = struct.unpack_from("<BBIH", d)
    if len(d) != HEADER_LEN + n:
        raise ValueError("the length is not the header's")
    return kind, cycle, bytes(d[HEADER_LEN:])


def cycle_datagram(cycle: int, data: list[bytes | None], sizes: list[int],
                   extra: list[bytes] = (), again: bool = False) -> bytes:
    """Mamka's cycle while measuring: the frames of data in the table's order, by line and on each
    line by slot, each in a place of its unit's size, then the seven places of 34 B more."""
    if len(data) != len(sizes):
        raise ValueError("a size for every place of data")
    if len(extra) > EXTRA:
        raise ValueError("seven places more")
    frames = list(data) + list(extra) + [None] * (EXTRA - len(extra))
    payload = places(frames, list(sizes) + [PLACE] * EXTRA)
    return datagram(D_AGAIN if again else D_CYCLE, cycle, payload)


def parse_cycle(payload: bytes, sizes: list[int]) -> tuple[list[bytes | None], list[bytes]]:
    """A cycle's data places, their sizes from the table, and the frames of the seven."""
    p = parse_places(payload, list(sizes) + [PLACE] * EXTRA)
    return p[:len(sizes)], [f for f in p[len(sizes):] if f is not None]


_NO_EXTRA = bytes(EXTRA * PLACE)       # the seven places empty, as in most cycles


def cycle_extra(payload: bytes) -> list[bytes]:
    """A cycle's seven places, its last 238 B, whatever its places of data: the diagnostics, the
    answers and Mamka's own frames, each whose CRC holds."""
    tail = payload[-EXTRA * PLACE:]
    if len(tail) != EXTRA * PLACE or tail == _NO_EXTRA:
        return []
    try:
        found = parse_places(tail, [PLACE] * EXTRA)
    except ValueError:
        return []
    out = []
    for f in found:
        try:
            if f is not None:
                out.append(check(f))
        except ValueError:
            pass
    return out


def frames_datagram(frames: list[bytes], cycle: int = 0) -> bytes:
    """Frames one after another, each of its kind's length: Mamka's answers in the service mode,
    and all that Baťa sends down."""
    return datagram(D_FRAMES, cycle, b"".join(check(f) for f in frames))


def frames_datagrams(frames: list[bytes], cycle: int = 0) -> list[bytes]:
    """As many frames a datagram as fit, in their order."""
    out, part, size = [], [], HEADER_LEN
    for f in frames:
        if part and size + len(f) > DATAGRAM_MAX:
            out.append(frames_datagram(part, cycle))
            part, size = [], HEADER_LEN
        part.append(f)
        size += len(f)
    if part:
        out.append(frames_datagram(part, cycle))
    return out


def parse_frames(payload: bytes) -> list[bytes]:
    """A kind 3's frames, each by its kind's length."""
    out, pos = [], 0
    while pos < len(payload):
        if pos + 2 > len(payload) or payload[pos + 1] not in LENGTH:
            raise ValueError("no frame here")
        n = LENGTH[payload[pos + 1]]
        out.append(check(payload[pos:pos + n]))
        pos += n
    return out


# --- the firmware ---------------------------------------------------------------------------------

FW_BLOCK = 512
FW_MAP_REG, FW_MAP_LEN = 0x90, 32      # a bit a block, 256 blocks a window: 128 KB
FW_MAP_WINDOW = 0x89                   # which 256 blocks the map shows
FW_MAX_BLOCKS = 4096                   # the largest bank, Mamka's 2 MB, in sixteen windows
FW_BEGIN, FW_CHECK, FW_CONFIRM, FW_ABORT = 1, 2, 3, 4
FW_IDLE, FW_ERASING, FW_RECEIVING, FW_CRC_WRONG, FW_ON_TRIAL, FW_FAILED = range(6)


@dataclass
class FirmwareFrame:
    """519 B: the unit's number (0 every unit), 0x30, the firmware's kind it is for, the block's
    number, 512 B of the image, CRC-16."""
    unit: int
    firmware: int
    block: int
    data: bytes

    def pack(self) -> bytes:
        if len(self.data) > FW_BLOCK:
            raise ValueError("512 B a block")
        head = struct.pack("<BBBH", self.unit & 0xFF, K_FIRMWARE, self.firmware, self.block)
        return seal(head + self.data.ljust(FW_BLOCK, b"\0"))

    @classmethod
    def unpack(cls, frame: bytes) -> "FirmwareFrame":
        b = check(frame)
        if b[1] != K_FIRMWARE:
            raise ValueError("not a firmware block")
        unit, _, kind, block = struct.unpack_from("<BBBH", b)
        return cls(unit, kind, block, b[5:5 + FW_BLOCK])


def image_with_crc(image: bytes) -> bytes:
    """The image as it goes out: its CRC-32 at its end, little-endian."""
    return image + struct.pack("<I", crc32(image))


def fw_frames(firmware: int, image: bytes) -> list[bytes]:
    """The image in blocks of 512 B to every unit; the last padded with 0xFF to a multiple of
    16 B for the flash, zeros after it filling the frame (0xFF is the code's choice)."""
    blocks = []
    for n, off in enumerate(range(0, len(image), FW_BLOCK)):
        chunk = image[off:off + FW_BLOCK]
        chunk += b"\xFF" * (-len(chunk) % 16)
        blocks.append(FirmwareFrame(EVERY, firmware, n, chunk).pack())
    if len(blocks) > FW_MAX_BLOCKS:
        raise ValueError("an image is at most a bank, 2 MB on Mamka's")
    return blocks


def fw_windows(blocks: int) -> int:
    """How many windows of the map an image of `blocks` takes, 256 blocks each."""
    return -(-blocks // (8 * FW_MAP_LEN))


def fw_window(unit: int, window: int, number: int = 0) -> bytes:
    """Which 256 blocks the unit's map at 0x90 shows next: one byte written at 0x89."""
    return write(unit, CHIP_UNIT, FW_MAP_WINDOW, window, number)


def fw_begin(firmware: int, image: bytes, version: int, number: int = 0) -> bytes:
    """*Begin* to every unit, chip 0x00 from 0x80: the command, the kind, the length, the
    version."""
    values = struct.pack("<BBIH", FW_BEGIN, firmware, len(image), version)
    return write_many(EVERY, CHIP_UNIT, REG_FIRMWARE, values, number)


def fw_command(unit: int, what: int, number: int = 0) -> bytes:
    return write(unit, CHIP_UNIT, REG_FIRMWARE, what, number)


def missing(block_map: bytes, blocks: int, window: int = 0) -> list[int]:
    """The blocks a unit lacks in one window, from its map of 32 B, a bit a block."""
    first = window * 8 * FW_MAP_LEN
    return [n for n in range(first, min(blocks, first + 8 * FW_MAP_LEN))
            if not block_map[(n - first) // 8] >> ((n - first) % 8) & 1]


# --- Mamka's own registers ------------------------------------------------------------------------

EV_PRESSED, EV_RELEASED, EV_FOUND, EV_BMS_ALARM, EV_POWER = 1, 2, 3, 4, 5
EV_STARTED, EV_STOPPED = 6, 7          # measuring from its first cycle, and to the stop's cycle
EV_RESET, EV_LINK_LOST, EV_LINK_BACK, EV_BRANCH, EV_LOW_PACK = 8, 9, 10, 11, 12
REG_STATE = 0x02                                       # Mamka's state, read
REG_POWER, REG_REASON, REG_FAN = 0x10, 0x11, 0x12      # Mamka's writes
REG_GPS, REG_UTC = 0xD0, 0xE0
# the power's command, register 0x10: 1 off in order, 2 *discover* alone with nothing powered off,
# 3 the lines off and on, 4 Baťa halted, 5 running again, 6 the suit on
(POWER_OFF, POWER_DISCOVER, POWER_AGAIN, POWER_HALTED, POWER_RUNNING, POWER_ON) = range(1, 7)
LINES_UP = (POWER_AGAIN, POWER_ON)     # the two that bring the lines up anew, *discover* after them

# her chip 0x04 from register 0x00, the BMS's live block as she last read it, 25 B, one read: the
# cells, the pack, the current, three temperatures, the alarms' 32 bits, the charge, the capacity
BMS_LAYOUT = "<4HHh3hIBH"
BMS_LEN = struct.calcsize(BMS_LAYOUT)


def bms_block(cells_mv: list[int], pack_mv: int, current_ma: int, temps_dc: list[int],
              alarms: int, soc: int, remaining_mah: int) -> bytes:
    """Her chip 0x04: the cells (4 × u16, mV), the pack (u16, mV), the current (i16, mA), three
    temperatures (3 × i16, 0.1 °C), the alarms (u32, as the BMS gives them), the state of charge
    (u8, %), the remaining capacity (u16, mAh); 25 B."""
    return struct.pack(BMS_LAYOUT, *cells_mv, pack_mv, current_ma, *temps_dc, alarms, soc,
                       remaining_mah)


def parse_bms(values: bytes) -> tuple[int, int]:
    """The pack's voltage (mV) and its current (mA) from her chip 0x04's block."""
    if len(values) != BMS_LEN:
        raise ValueError("the BMS's block is 25 B")
    return struct.unpack_from("<Hh", values, 8)


def event(what: int, which: int, cycle: int, unit: int = MAMKA) -> bytes:
    """An event, unasked from 0xC0: what, which, the cycle's number (u32). EV_FOUND, *discover*'s
    second round closed on every line, carries how many units answered."""
    values = struct.pack("<BBI", what, which, cycle & 0xFFFFFFFF)
    return unasked(unit, CHIP_UNIT, REG_EVENTS, values, cycle)


def parse_event(frame: bytes) -> tuple[int, int, int] | None:
    """What, which and the cycle of an event from Mamka; None for any other frame."""
    try:
        r = Registers.unpack(frame)
    except ValueError:
        return None
    if r.unit != MAMKA or r.chip != CHIP_UNIT or r.reg != REG_EVENTS or len(r.values) != 6:
        return None
    return struct.unpack("<BBI", r.values)


def gps(lat: int, lon: int, height_m: int, fix: int, sats: int, cycle: int) -> bytes:
    """At a fix, unasked from 0xD0: the latitude and longitude (10⁻⁷ °), the height, the fix, the
    satellites."""
    return unasked(MAMKA, CHIP_UNIT, REG_GPS, struct.pack("<iihBB", lat, lon, height_m, fix, sats),
                   cycle)


def utc(cycle: int, second: int) -> bytes:
    """At every PPS, unasked from 0xE0: the suit's cycle at which a UTC second began, and that
    second."""
    return unasked(MAMKA, CHIP_UNIT, REG_UTC, struct.pack("<II", cycle & 0xFFFFFFFF, second), cycle)


def power(command: int, number: int = 0) -> bytes:
    """Mamka's power command, register 0x10: 1 off in order, the BMS shut down; 2 *discover* alone,
    nothing powered off, in the service mode; 3 the lines off and on; 4 Baťa halted; 5 running
    again; 6 the suit on, with the suit on already as 3."""
    return write(MAMKA, CHIP_UNIT, REG_POWER, command, number)


@dataclass
class Battery:
    """Chip 0x04 of Mamka from 0x00: the BMS's live block as she last read it, 25 B."""
    cells: tuple[int, int, int, int]
    pack_mv: int
    current_ma: int
    temps: tuple[int, int, int]
    alarms: int = 0
    soc: int = 0
    remaining_mah: int = 0

    def pack(self) -> bytes:
        return struct.pack(BMS_LAYOUT, *self.cells, self.pack_mv, self.current_ma, *self.temps,
                           self.alarms, self.soc, self.remaining_mah)

    @classmethod
    def unpack(cls, b: bytes) -> "Battery":
        v = struct.unpack_from(BMS_LAYOUT, b)
        return cls(tuple(v[0:4]), v[4], v[5], tuple(v[6:9]), v[9], v[10], v[11])


# --- a sensing unit's boot log (porjadok/SOFTWARE.md, *The boot log*) -----------------------------
# The record of 64 B and its line of text are NIC-SDK's, tools/bootlog.py, the same in every
# unit; here are a sensing unit's names, what its start and its end put into a record, and its
# read-out on the line.


def _sdk_bootlog():
    """NIC-SDK's tools/bootlog.py: NIC-SDK checked out beside NIC-Crazy_Ivan, or where NIC_SDK
    says; None when it is not there, and then everything but the boot log works."""
    import importlib.util
    import os
    root = os.path.abspath(__file__)
    for _ in range(4):                          # ci, protocol, software, the repository
        root = os.path.dirname(root)
    path = os.path.join(os.environ.get("NIC_SDK", os.path.join(os.path.dirname(root), "NIC-SDK")),
                        "tools", "bootlog.py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location("nic_sdk_bootlog", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bootlog = _sdk_bootlog()

BOOT_LEN, BOOT_KEPT = 64, 64                   # NIC-SDK's record; the last 64 starts kept
BOOT_STEPS = 7                                 # a sensing unit's, of the record's twelve
BOOT_READS = ((0, 25), (25, 25), (50, 14))     # a record in three reads of 0xC0-0xFF
# the reset's flags: RCC_RSR bits 26-31 (ST's stm32h523xx.h) as the record's bits 0-5
CAUSE_PIN, CAUSE_BOR, CAUSE_SOFTWARE, CAUSE_IWDG, CAUSE_WWDG, CAUSE_LOW_POWER = (1 << i for i in
                                                                                range(6))
# the last reset, as the diagnostics' byte 31 codes it (porjadok/SOFTWARE.md, *Watchdogs*)
LAST_SUPPLY, LAST_IWDG, LAST_FAULT, LAST_ECC, LAST_CLOCK, LAST_ASKED, LAST_PIN = range(7)
# a fault's kind, the record's fatal reason: the core's four, then the two NMIs
FATAL_HARD, FATAL_MEMMANAGE, FATAL_BUS, FATAL_USAGE, FATAL_ECC, FATAL_CLOCK = range(6)

_RESET = ["pin", "bor", "soft", "iwdg", "wwdg", "low_power"] + [""] * 10
_FATAL = ["hard", "memmanage", "bus", "usage", "ecc", "clock"]
STEPS_MODULE = ["clock", "ads_reset", "chip01_id", "chip06_id", "i3c1_imus", "i3c2_imus",
                "extension"] + [""] * 5
STEPS_END = ["clock", "ads_reset", "chip01_id", "imus_a", "imus_b", "imus_c"] + [""] * 6
# the unit's own two bytes: the IMUs found, and the watchdog's tasks due and not done
BOOT_NAMES_MODULE = dict(reset=_RESET, pmic=[], step=STEPS_MODULE, fatal=_FATAL,
                         own=["imus", "tasks"], own_word=[[], []])
BOOT_NAMES_END = dict(BOOT_NAMES_MODULE, step=STEPS_END)
# Mamka's: her start's four steps; her own two bytes the units that answered the bring-up and the
# watchdog's tasks (mamka/SOFTWARE.md, *The boot log*)
STEPS_MAMKA = ["clock", "lines", "phy", "bms"] + [""] * 8
BOOT_NAMES_MAMKA = dict(BOOT_NAMES_MODULE, step=STEPS_MAMKA, own=["units", "tasks"])


def boot_names(kind: int) -> dict:
    """A module's names, or the glove's and the sock's."""
    return BOOT_NAMES_MODULE if kind == KIND_EMG else BOOT_NAMES_END


def causes(rsr: int) -> int:
    """RCC_RSR as read at the start into the record's reset flags: PINRSTF (26) to LPWRRSTF (31)."""
    return (rsr >> 26) & 0x3F


def boot_start(number: int, rsr: int, version: int, steps_ms, failed: int = 0, imus: int = 0xFF,
               trial: bool = False) -> dict:
    """A record as a sensing unit's start ends: its number, RCC_RSR's flags, the firmware's
    version as the unit's table has it, each step's time in ms — bit n of `failed` step n failed —
    the IMUs found, and whether the image is on trial. No end yet: the next start writes it."""
    if len(steps_ms) != BOOT_STEPS:
        raise ValueError("seven steps")
    b = bootlog.new(number, causes(rsr))
    b["fw"] = (version >> 8 & 0xFF, version & 0xFF, 0)
    b["confirmed"], b["first_run"] = not trial, trial      # on trial: the new version's first run
    b["step"] = [bootlog.step(bootlog.ERROR if failed >> i & 1 else bootlog.GOOD, ms)
                 for i, ms in enumerate(steps_ms)] + b["step"][BOOT_STEPS:]
    b["took_10ms"] = max(1, min(0xFFFF, (sum(steps_ms) + 5) // 10))
    b["own"] = (imus, 0xFF)
    return b


def boot_end(b: dict, last: int = LAST_SUPPLY, seconds: int = 0xFFFFFFFF, tasks: int = 0xFF,
             pc: int = 0, fatal: int = FATAL_HARD) -> dict:
    """The run's end written into its record by the next start, from the last reset as the
    diagnostics code it and the note the backup registers kept: the supply leaves no note, so the
    end is not known and neither is the run's length; the IWDG, with the tasks due and not done; a
    fault, its kind and its address; a reset asked or the pin alone, a restart."""
    end = {LAST_SUPPLY: "unknown", LAST_IWDG: "watchdog", LAST_FAULT: "fault", LAST_ECC: "fault",
           LAST_CLOCK: "fault", LAST_ASKED: "restart", LAST_PIN: "restart"}[last]
    b["end"] = bootlog.END.index(end)
    b["ran_s"] = seconds
    b["own"] = (b["own"][0], tasks)
    if end == "fault":
        b["fatal"] = {LAST_ECC: FATAL_ECC, LAST_CLOCK: FATAL_CLOCK}.get(last, fatal)
        b["pc"] = pc
    return b


def boot_stopped(b: dict, step: int, last: int = LAST_IWDG) -> dict:
    """A start that did not end, as the unit gives its record: the steps from `step` on never
    written, the whole time 0, the start not whole, nothing found; and `step`, the one it stopped
    in, `timeout` — left not reached where the power went, which leaves no end to tell."""
    b["step"] = b["step"][:step] + [bootlog.step(bootlog.NOT_REACHED, 0)] * (bootlog.STEPS - step)
    if last != LAST_SUPPLY:
        b["step"][step] = bootlog.step(bootlog.TIMEOUT, 0)
    b["took_10ms"], b["own"] = 0, (0xFF, b["own"][1])
    return b


def mamka_start(number: int, rsr: int, version: int, steps_ms, pack_mv: int = 0, failed: int = 0,
                trial: bool = False) -> dict:
    """A record as Mamka's start ends: her four steps' times in ms, None a step not taken — the
    lines, raised again only where the suit had been running — bit n of `failed` step n failed,
    and the pack's voltage from the BMS's first block, 0 where it did not answer."""
    if len(steps_ms) != 4:
        raise ValueError("four steps")
    b = bootlog.new(number, causes(rsr))
    b["fw"] = (version >> 8 & 0xFF, version & 0xFF, 0)
    b["confirmed"], b["first_run"] = not trial, trial
    b["step"] = [bootlog.step(bootlog.NOT_REACHED, 0) if ms is None else
                 bootlog.step(bootlog.ERROR if failed >> i & 1 else bootlog.GOOD, ms)
                 for i, ms in enumerate(steps_ms)] + b["step"][4:]
    b["took_10ms"] = max(1, min(0xFFFF, (sum(ms or 0 for ms in steps_ms) + 5) // 10))
    b["cell_mv"] = pack_mv
    return b


def mamka_end(b: dict, end: str = "unknown", seconds: int = 0xFFFFFFFF, units: int = 0xFF,
              tasks: int = 0xFF, utc: int = 0, pc: int = 0, fatal: int = FATAL_HARD) -> dict:
    """The run's part of Mamka's record, written before the BMS's *Shutdown* at a stop in order —
    `command`, or `cell` at the pack's threshold — else by the next start from her note: the units
    that answered the bring-up, the watchdog's tasks, the UTC second the GPS first gave, the run's
    length. The pack switched off under her leaves no note: `unknown`."""
    b["end"] = bootlog.END.index(end)
    b["ran_s"], b["utc"], b["own"] = seconds, utc, (units, tasks)
    if end == "fault":
        b["fatal"], b["pc"] = fatal, pc
    return b


def boot_chip(unit: int) -> int:
    """Where a unit's boot log is read: a sensing unit's chip 0x00, Mamka's chip 0x05."""
    return CHIP_BOOT if unit == MAMKA else CHIP_UNIT


def boot_ask(unit: int, record: int, number: int = 0) -> bytes:
    """Which record 0xC0-0xFF shows from now on: 0 the newest, as after a start."""
    if not 0 <= record < BOOT_KEPT:
        raise ValueError("records 0-63")
    return write(unit, boot_chip(unit), REG_BOOT, record, number)


def boot_reads(unit: int, number: int = 0) -> list[bytes]:
    """The record asked, 64 B in three reads."""
    return [read(unit, boot_chip(unit), REG_BOOT + at, count, number) for at, count in BOOT_READS]
