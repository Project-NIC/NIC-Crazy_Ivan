"""The map's logic (bata/SOFTWARE.md, *The map*): what a bring-up found, set against the map kept
by UID; what is known without asking, what is asked, the numbers given, the settings.

- **A line is a port;** the piece of the suit it carries is the map's: by default the piece of
  its own number, line 8 none, and by hand any other, at any time.
- **Known without asking:** the kind tells the glove and the sock, the last place of an arm's or
  a leg's piece, so a line that carries one carries a limb; a piece of one place, the head or the
  chest, takes its one module.
- **A module replaced,** a new UID on a line where exactly one unit of the map of that kind is
  missing, takes the missing one's place, waiting for the person's confirmation.
- **Asked:** the order on a line, the module's LED blinking while the question stands; the
  answer gives the unit its place and its number, its type's next free one.
- **Missing** units stay in the map until the person forgets them.
- **The settings,** which module drives the bias (one) and each strip's ground layer, the glove's
  and the sock's too; the IMU mode and the ADS1298's registers, one for the suit; all set only
  while nothing is measured and sent to every unit at its next start (`start_writes`).
- **The bias moves, it is never copied:** a replacement takes it from the unit it replaces, a unit
  placed again gives it up, and with none of the present modules driving it the page asks which.
- **A unit moved** to another line is placed again, and so is a unit asked to be, by hand.
- **Up:** `present` holds the units of the last bring-up until their lines go down; `mode` is
  "service" from there to the first *start*, then "measuring" while her cycles come and "stopped"
  while they do not, the active mode's two states.

The map is one, the link's listener and the page's requests two and more threads: each takes
`lock` around what it does with it.
"""
from __future__ import annotations

import json
import os
import threading
import time
from dataclasses import asdict, dataclass, field, fields

from ci import stp

from .lists import DEFAULT_PIECE, LIMBS, PIECES, PLACES

KIND_NAMES = {stp.KIND_EMG: "module", stp.KIND_END: "glove or sock"}
SENSING_KINDS = (stp.KIND_EMG, stp.KIND_END)        # the units that take a number by *assign*
STILL_S = 1.0                       # s without a cycle of hers: she is not measuring

# The ADS1298's registers 0x01-0x19, as Rubaška SOFTWARE's table gives them, in the order of their
# frame of 34 B: CONFIG1 0xC4 (1 920 SPS), CONFIG2, CONFIG3 0xE8, LOFF 0x01, CH1SET-CH8SET 0x60
# (gain 12), RLD_SENSP and RLD_SENSN, LOFF_SENSP and LOFF_SENSN, LOFF_FLIP, LOFF_STATP and
# LOFF_STATN (read only, skipped by the unit), GPIO 0x0F, PACE, RESP 0x20, CONFIG4 0x02, WCT1, WCT2.
# The first chip sums its inputs on RLDINV (RLD_SENSP = RLD_SENSN = 0xFF), a module's second not;
# PD_RLD and the lead-off check's bits are the unit's own, set over these.
ADS_FIRST = bytes([0xC4, 0x00, 0xE8, 0x01] + [0x60] * 8 +
                  [0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0F, 0x00, 0x20, 0x02, 0x00, 0x00])
ADS_SECOND = ADS_FIRST[:12] + bytes([0x00, 0x00]) + ADS_FIRST[14:]
assert len(ADS_FIRST) == len(ADS_SECOND) == stp.VALUES


def write_whole(path: str, what: dict) -> None:
    """A JSON file written whole: a new one, on the disk before it is renamed over the old, so
    the power lost at any moment leaves the one or the other."""
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(what, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


@dataclass
class Seen:
    """A unit as a bring-up found it: Mamka's report of a line."""
    uid: str                      # hex
    line: int
    kind: int
    ads: int = 0
    firmware: int = 0
    diagnostics: dict = field(default_factory=dict)   # the boot log's two newest runs, as lines
    number: int = 0               # the number *assign* gave it at this bring-up, 0 none
    health: stp.Diagnostics | None = None      # its last diagnostics, while measuring
    lowest_mv: int = 0            # its lowest 3.3 V since the bring-up, 0 none yet


@dataclass
class Entry:
    """A unit in the map."""
    uid: str
    line: int
    kind: int
    ads: int = 0
    place: int = 0                # 0 not yet known
    number: int = 0               # 0 not yet given
    confirmed: bool = False
    bias: bool = False            # this module drives the bias
    shield: int = 1               # the strip's ground layer: 1 driven, the default, 0 on ground
    replaces: str = ""            # the missing unit's UID whose place it takes, to be confirmed


class Map:
    """The map in one JSON file keyed by the UID, which can be edited over SSH too."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.units: dict[str, Entry] = {}
        self.lines: dict[int, int] = dict(DEFAULT_PIECE)    # line → the piece it carries, 0 none
        self.imu_mode = 0                         # 0 eight samples at 960 Hz summed, 1 the 120 Hz
        self.ads1298 = {"first": ADS_FIRST, "second": ADS_SECOND}
        self.present: dict[str, Seen] = {}
        self.cycle_at = -STILL_S                  # when her last cycle came, or event 6
        self.active = False                       # the active mode, until the lines go down
        self.blinking: str | None = None          # the UID whose LED blinks, asked about
        self.problems: list[str] = []             # what went wrong in the last bring-up
        self.lock = threading.RLock()
        if os.path.exists(path):
            with open(path) as f:
                kept = json.load(f)
            known = {f.name for f in fields(Entry)}
            self.units = {u: Entry(**{k: v for k, v in e.items() if k in known})
                          for u, e in kept["units"].items()}
            self.lines.update({int(k): v for k, v in kept.get("lines", {}).items()})
            self.imu_mode = int(kept.get("imu_mode", 0))
            for chip, regs in kept.get("ads1298", {}).items():
                if chip in self.ads1298 and len(regs) == stp.VALUES:
                    self.ads1298[chip] = bytes(regs)

    def save(self) -> None:
        write_whole(self.path, {"lines": {str(k): v for k, v in sorted(self.lines.items())},
                                "imu_mode": self.imu_mode,
                                "ads1298": {c: list(r) for c, r in self.ads1298.items()},
                                "units": {u: asdict(e) for u, e in sorted(self.units.items())}})

    # --- the modes -------------------------------------------------------------------------------

    @property
    def measuring(self) -> bool:
        return time.monotonic() - self.cycle_at < STILL_S

    @property
    def mode(self) -> str:
        return "measuring" if self.measuring else "stopped" if self.active else "service"

    @property
    def service(self) -> bool:
        return self.mode == "service"

    def cycled(self) -> None:
        """A cycle of hers came, or her event 6, *start* on its way down."""
        self.cycle_at, self.active = time.monotonic(), True

    def still(self) -> None:
        """Her event 7, *stop*: the cycles end."""
        self.cycle_at = -STILL_S

    # --- a bring-up --------------------------------------------------------------------------

    def down(self) -> None:
        """The lines off, or Mamka reset: no unit is up until the next bring-up's end."""
        self.present, self.blinking, self.problems = {}, None, []
        self.still()
        self.active = False

    def bring_up(self, seen: list[Seen]) -> None:
        """What is up now, as Mamka found it, put against the map."""
        self.present = {s.uid: s for s in seen}
        for s in seen:
            e = self.units.get(s.uid)
            if e is None:
                e = self.units[s.uid] = Entry(s.uid, s.line, s.kind, s.ads)
            if e.line != s.line:                       # moved to another line: placed again
                self._unplace(e)
            e.line, e.kind, e.ads = s.line, s.kind, s.ads
            if s.number:
                e.number = s.number
            elif not e.number and e.kind in SENSING_KINDS:
                e.number = self._next_number(e.kind)
            if not e.place:
                self._known(e)
        for line in sorted({e.line for e in self.units.values()}):
            self._replacements(line)
        self._one_bias()
        self.save()

    def _known(self, e: Entry) -> None:
        """The places no one needs to be asked about."""
        piece = self.lines.get(e.line, 0)
        places = PIECES.get(piece, [])
        place = 0
        if e.kind == stp.KIND_END and piece in LIMBS:
            place = places[-1]
        elif e.kind == stp.KIND_EMG and len(places) == 1:
            place = places[0]
        if place and not self._taken(place, e.uid):
            self._give(e, place, confirmed=True)

    def _replacements(self, line: int) -> None:
        """A new UID where exactly one unit of the map of its kind is missing takes its place,
        to be confirmed."""
        new = [e for e in self.units.values() if e.line == line and not e.place
               and e.uid in self.present]
        for e in new:
            gone = [m for m in self.units.values() if m.line == line and m.place
                    and m.uid not in self.present and m.kind == e.kind and m.ads == e.ads]
            if len(gone) == 1 and len(new) == 1:
                old = gone[0]
                e.place, e.confirmed = old.place, False
                e.bias, old.bias = e.bias or old.bias, False       # moved, never copied
                e.shield = old.shield
                e.replaces = old.uid

    def _one_bias(self) -> None:
        """One module at most drives the bias in the whole map, whatever its file held: a present
        one before a missing one, else the first by line and place."""
        drivers = sorted((e for e in self.units.values() if e.bias),
                         key=lambda e: (e.uid not in self.present, e.kind != stp.KIND_EMG, e.line,
                                        e.place, e.uid))
        for i, e in enumerate(drivers):
            e.bias = i == 0 and e.kind == stp.KIND_EMG

    def no_bias(self) -> bool:
        """Modules are up and none of them drives the bias: the page asks which should."""
        up = [e for e in self.units.values() if e.uid in self.present and e.kind == stp.KIND_EMG]
        return bool(up) and not any(e.bias for e in up)

    def _taken(self, place: int, but: str = "") -> bool:
        return any(e.place == place and e.uid != but and e.confirmed for e in self.units.values())

    def _give(self, e: Entry, place: int, confirmed: bool) -> None:
        e.place, e.confirmed = place, confirmed

    def numbers(self, found: list[tuple[str, int]]) -> dict[str, int]:
        """The numbers for a bring-up's units, given as (UID, kind) from *discover*'s answers:
        a unit of the map keeps its own, a new one gets its type's next free one."""
        out: dict[str, int] = {}
        for uid, kind in found:
            e = self.units.get(uid)
            out[uid] = e.number if e and e.number else self._next_number(kind, set(out.values()))
        return out

    def _next_number(self, kind: int, taken: set[int] = frozenset()) -> int:
        """The type's next free number: 0x61... a module's, 0xE1... the glove's and the sock's."""
        t = stp.T_GLOVE if kind == stp.KIND_END else stp.T_TWO
        used = {u.number for u in self.units.values()} | set(taken)
        for n in range(1, 32):
            if stp.address(t, n) not in used:
                return stp.address(t, n)
        raise ValueError("no number left of this type")

    # --- the person's answers ----------------------------------------------------------------

    def questions(self) -> list[Entry]:
        """The present units whose place is not known, line by line."""
        return sorted((e for e in self.units.values() if e.uid in self.present and not e.place),
                      key=lambda e: e.line)

    def free_places(self, line: int) -> list[int]:
        """The free places of the piece the line carries; of every piece when it carries none."""
        piece = self.lines.get(line, 0)
        return [p for p in (PIECES[piece] if piece in PIECES else sorted(PLACES))
                if not self._taken(p)]

    def set_piece(self, line: int, piece: int) -> None:
        """By hand: the piece a line carries (0 none). The units of the line whose place is not
        in the new piece are placed again."""
        if piece and piece not in PIECES:
            raise ValueError(f"no piece {piece}")
        self.lines[line] = piece
        for e in self.units.values():
            if e.line == line and e.place and piece and e.place not in PIECES[piece]:
                self._unplace(e)
        for e in self.units.values():                  # a place just freed may be another's
            if not e.place and e.uid in self.present:
                self._known(e)
        self.save()

    def unplace(self, uid: str) -> None:
        """By hand: a unit's place is asked again."""
        self._unplace(self.units[uid])
        self.save()

    @staticmethod
    def _unplace(e: Entry) -> None:
        e.place, e.confirmed, e.replaces, e.bias = 0, False, "", False

    def ask(self, uid: str | None) -> None:
        """The LED of the unit asked about blinks (chip 0x00 register 0x02), the others not."""
        self.blinking = uid

    def answer(self, uid: str, place: int) -> None:
        e = self.units[uid]
        if place not in self.free_places(e.line):
            raise ValueError(f"place {place} is not free on line {e.line}")
        self._give(e, place, confirmed=True)
        self.blinking = None
        self.save()

    def confirm(self, uid: str) -> None:
        """A replacement confirmed: the missing one leaves the map, its place the new one's; the new
        one keeps the number it was given at the bring-up."""
        e = self.units[uid]
        if e.replaces in self.units:
            del self.units[e.replaces]
        e.confirmed, e.replaces = True, ""
        self.save()

    def forget(self, uid: str) -> None:
        if not self.present:
            raise ValueError("no unit is up: who is missing is not known")
        if uid in self.present:
            raise ValueError("only a missing unit is forgotten")
        del self.units[uid]
        self.save()

    # --- the settings -------------------------------------------------------------------------

    def set(self, uid: str, bias: bool | None = None, shield: int | None = None) -> None:
        if self.measuring:
            raise PermissionError("no settings while measuring")
        e = self.units[uid]
        if bias and e.kind != stp.KIND_EMG:
            raise ValueError("only a module drives the bias")
        if bias:
            for other in self.units.values():          # one module drives the body, never two
                other.bias = False
        if bias is not None:
            e.bias = bias
        if shield is not None:
            e.shield = int(shield)
        self.save()

    def set_suit(self, imu_mode: int | None = None, chip: str | None = None,
                 regs: bytes | None = None) -> None:
        """The suit's settings: the IMU mode, and an ADS1298 table, "first" or "second"."""
        if self.measuring:
            raise PermissionError("no settings while measuring")
        if imu_mode is not None:
            if imu_mode not in (0, 1):
                raise ValueError("the IMU mode is 0 or 1")
            self.imu_mode = imu_mode
        if chip is not None:
            if chip not in self.ads1298 or regs is None or len(regs) != stp.VALUES:
                raise ValueError("an ADS1298 table is 25 registers, first or second")
            self.ads1298[chip] = bytes(regs)
        self.save()

    def start_writes(self, uid: str) -> list[bytes]:
        """What Mamka sends a unit at every start, to its number: chip 0x00's bias, IMU mode and
        strip's ground layer, then the ADS1298's registers 0x01-0x19 a chip; the LED and the
        lead-off check are not kept and not sent."""
        e = self.units[uid]
        if not e.number:
            raise ValueError("the unit has no number yet")
        n = e.number
        out = [stp.write(n, stp.CHIP_UNIT, stp.REG_BIAS, int(e.bias)),
               stp.write(n, stp.CHIP_UNIT, stp.REG_IMU_MODE, self.imu_mode),
               stp.write(n, stp.CHIP_UNIT, stp.REG_SHIELD, e.shield),
               stp.write_many(n, stp.CHIP_ADS, 0x01, self.ads1298["first"])]
        if e.kind == stp.KIND_EMG:
            out.append(stp.write_many(n, stp.CHIP_ADS2, 0x01, self.ads1298["second"]))
        return out

    # --- the diagnostics --------------------------------------------------------------------------

    def diagnosed(self, frame: bytes) -> None:
        """A unit's diagnostics from her datagrams, kept for the page; its lowest 3.3 V kept over
        them all."""
        s = next((s for s in self.present.values() if s.number == frame[0]), None)
        if s is None:
            return
        s.health = stp.Diagnostics.unpack(frame)
        s.lowest_mv = min(s.lowest_mv or 0xFFFF, s.health.low_mv)

    @staticmethod
    def _shown(s: Seen) -> dict:
        """What the page's diagnostics say of a unit: from its last frame of them and its boot
        log."""
        out: dict = {}
        if s.health is not None:
            pairs = s.health.p_on & s.health.n_on
            off = [k + 1 for k in range(16) if not pairs >> k & 1]
            out["electrodes off"] = " ".join(map(str, off)) or "none"
            out["temperature"] = f"{s.health.temp_c} °C"
            out["lowest 3.3 V"] = f"{s.lowest_mv / 1000:.2f} V"
        return {**out, **s.diagnostics}

    # --- what is shown -------------------------------------------------------------------------

    def table(self) -> list[dict]:
        """One row a unit, by line and place: the place, the UID's last four hex digits, the
        kind, the firmware, present or missing, the settings, the diagnostics."""
        rows = []
        for e in sorted(self.units.values(), key=lambda e: (e.line, e.place or 99, e.uid)):
            s = self.present.get(e.uid)
            rows.append({
                "uid": e.uid, "line": e.line, "place": e.place,
                "place_name": PLACES.get(e.place, "unknown"), "uid4": e.uid[-4:].upper(),
                "kind": KIND_NAMES.get(e.kind, str(e.kind)), "number": e.number,
                "firmware": s.firmware if s else None, "present": s is not None,
                "confirmed": e.confirmed, "bias": e.bias, "shield": e.shield,
                "diagnostics": self._shown(s) if s else {},
                "blinking": e.uid == self.blinking, "replaces": e.replaces[-4:].upper(),
                "sensing": e.kind in (stp.KIND_EMG, stp.KIND_END)})
        return rows
