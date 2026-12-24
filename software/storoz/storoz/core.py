"""What Storož decides and where he keeps it: the reasons, the BMS's alarms and which of them are
fatal, his state and a clean shutdown's mark in files, and the watch over Mamka's datagrams, the
battery's charge among them, the time given, so it is tried without a clock.
"""
from __future__ import annotations

import glob
import os

from ci import stp
from ci.charge import EMPTY, Charge

REASONS = {1: "an Umnica gone", 2: "an Umnica's converter (PGOOD low)",
           3: "Mamka's datagrams silent", 4: "Mamka silent, or reset twice in a minute",
           5: "over temperature",
           6: "a protective BMS alarm", 8: "a service that keeps dying", 9: "by hand",
           10: "an unclean start", 11: "two modules driving the bias"}     # 7 free

# the alarms of 0x12A0 by their bit: JK BMS RS485 Modbus general protocol V1.1, the live block's
# 0x00A0; fatal are those of a pack that cannot go on feeding the suit, the rest are written into
# the journal, the cell over its voltage among them, which ends every charge on purpose
BMS_ALARMS = {
    0: "a balancing wire's resistance", 1: "the MOSFETs over temperature",
    2: "the count of cells wrong", 3: "the current's sensor", 4: "a cell over its voltage",
    5: "the pack over its voltage", 6: "over-current on charge", 7: "a short on charge",
    8: "over temperature on charge", 9: "low temperature on charge",
    10: "its inner communication", 11: "a cell under its voltage",
    12: "the pack under its voltage", 13: "over-current on discharge",
    14: "a short on discharge", 15: "over temperature on discharge",
    16: "the charge's MOSFET at fault",
    17: "the discharge's MOSFET at fault: it may not cut the pack off", 18: "its GPS gone",
    19: "its password to be changed", 20: "the discharge does not switch on",
    21: "the battery over temperature"}
BMS_FATAL = (1, 11, 13, 14, 15)

STATE = "/run/storoz/state"       # this boot's: "running", or "halted" and the reason
MARK = "/var/lib/storoz/clean"    # left by a clean shutdown, taken at the next start
SILENT_S = 3.0                    # s without a datagram of hers: Mamka silent, the suit's time
CYCLES_S = 1.0                    # s without a cycle while measuring: her datagrams silent
RESET_S = 60.0                    # s in which her second reset is no longer an accident
OFF_S = 20.0                      # s from the battery's 0 %, which the wearer is told, to the suit
                                  # shut down: UPower's wait before its own critical action
DRIVES = 3                        # diagnostics, one in 32 cycles, that say a module drives the
                                  # bias before it counts: the bias moved is not two of them
FLAGS = 16                        # their byte with the bias driver's bit
RUNNING = 0
THERMAL = "/sys/class/thermal"
LIMIT_MC = 90000                  # m°C, any thermal zone: over the kernel's throttling, 85 °C,
                                  # and under its shutdown, 115 °C, on the RK3588


class State:
    """His state in one line of a file under /run, which a boot empties: "running", or "halted"
    and the reason; written whole, a new file renamed over the old."""

    def __init__(self, path: str = STATE) -> None:
        self.path = path

    def read(self) -> int | None:
        """RUNNING, a reason, or None when this boot has none yet."""
        try:
            with open(self.path) as f:
                words = f.read().split()
        except FileNotFoundError:
            return None
        if words[:1] == ["halted"] and len(words) > 1 and words[1].isdigit():
            return int(words[1])
        return RUNNING

    def write(self, reason: int) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w") as f:
            f.write("running\n" if reason == RUNNING else f"halted {reason}\n")
        os.replace(tmp, self.path)


def describe(path: str = STATE) -> str:
    """His state in words, for the map's page."""
    r = State(path).read()
    if r is None:
        return "unknown"
    return "running" if r == RUNNING else f"halted: {REASONS.get(r, f'reason {r}')}"


def mark(state: str = STATE, path: str = MARK) -> bool:
    """The mark of a clean shutdown, left only by a suit that ran: after a halt the next start
    stays halted too, until a person has looked."""
    if State(state).read() != RUNNING:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").close()
    return True


def _text(path: str) -> str:
    with open(path) as f:
        return f.read().strip()


def limits(root: str = THERMAL, limit: int = LIMIT_MC) -> dict[str, tuple[str, int]]:
    """Every thermal zone, by its type: its temperature's file and his limit in m°C; read once,
    at his start."""
    out = {}
    for zone in sorted(glob.glob(os.path.join(root, "thermal_zone*"))):
        try:
            out[_text(os.path.join(zone, "type"))] = (os.path.join(zone, "temp"), limit)
        except OSError:
            continue
    return out


def too_hot(zones: dict[str, tuple[str, int]]) -> str | None:
    """The first zone at or over his limit, or None; a zone that cannot be read is passed over."""
    for name, (path, limit) in zones.items():
        try:
            if int(_text(path)) >= limit:
                return name
        except (OSError, ValueError):
            continue
    return None


class Watch:
    """Mamka's datagrams as they come through the link, her events in frames of kind 3 or in a
    cycle's seven places:

    - a BMS alarm of BMS_FATAL, in an event or in a watch's first block of her chip 0x04, since
      an event tells only an alarm newly raised, is fatal;
    - the battery's charge in every such block, one a second, is held against Baťa's two
      thresholds (`ci/charge.py`): at each, once, `low`, the charge and the block;
    - two modules whose diagnostics say they drive the bias are fatal;
    - none of her datagrams for SILENT_S says she is silent, any of them that she is there, and
      a second reset within RESET_S that she does not hold;
    - measuring runs from her first cycle to her event 5, a power command taken, 7, *stop*, or 8, a
      reset, after which she brings the lines up again by herself: no cycle for CYCLES_S meanwhile,
      she still answering, says her datagrams are silent;
    - her event 5 with the command 1, and 12, the pack low, mean that Baťa shuts down: `off`."""

    def __init__(self, now: float, silent_s: float = SILENT_S, cycles_s: float = CYCLES_S,
                 charge: Charge | None = None) -> None:
        self.heard = now
        self.cycle: float | None = None       # the last cycle's time while measuring
        self.silent_s, self.cycles_s = silent_s, cycles_s
        self.battery = False                  # the BMS's block has come
        self.charge = charge or Charge()      # the battery's, which outlasts a watch
        self.low: tuple[int, stp.Battery] | None = None
        self.drives: dict[int, int] = {}      # a unit that drives the bias -> its diagnostics
        self.reset: float | None = None       # her last reset's time
        self.on = False                       # the power's command 6 taken
        self.off = False                      # she is about to switch Baťa off
        self.said: list[str] = []             # lines for the journal

    def datagram(self, d: bytes, now: float) -> int | None:
        """The reason it gives, or None."""
        self.heard = now
        try:
            kind, _, payload = stp.parse_datagram(d)
            frames = stp.parse_frames(payload) if kind == stp.D_FRAMES else stp.cycle_extra(
                payload)
        except ValueError:
            return None
        if kind == stp.D_CYCLE:
            self.cycle = now
        reason = None
        for f in frames:
            if f[1] == stp.K_DIAGNOSTICS:
                r = self._bias(f)
            elif f[0] == stp.MAMKA:
                r = self._hers(f, now)
            else:
                continue
            reason = reason or r
        return reason

    def _bias(self, f: bytes) -> int | None:
        if f[FLAGS] & stp.F_BIAS_OFF:
            self.drives.pop(f[0], None)
            return None
        self.drives[f[0]] = self.drives.get(f[0], 0) + 1
        both = [f"{u:#04x}" for u, n in self.drives.items() if n >= DRIVES]
        if len(both) < 2:
            return None
        self.said.append("driving the bias: " + ", ".join(both))
        return 11

    def _hers(self, f: bytes, now: float) -> int | None:
        ev = stp.parse_event(f)
        if ev is None:
            return self._block(f)
        what, which, _ = ev
        if what == stp.EV_BMS_ALARM:
            return self._alarm(which)
        if what in (stp.EV_POWER, stp.EV_STOPPED, stp.EV_RESET):
            self.cycle = None                 # the cycles stop on purpose, until the next one
            self.drives.clear()
        if what == stp.EV_POWER and which == stp.POWER_ON:
            self.on = True
        elif what == stp.EV_POWER and which == stp.POWER_OFF or what == stp.EV_LOW_PACK:
            self.off = True
            self.said.append("Mamka shuts the suit down" + (
                ", the pack low" if what == stp.EV_LOW_PACK else ""))
        elif what == stp.EV_BRANCH:
            self.said.append(f"line {which}: its branch tripped")
        elif what == stp.EV_RESET:
            self.said.append(f"Mamka reset, cause {which}")
            again = self.reset is not None and now - self.reset < RESET_S
            self.reset = now
            return 4 if again else None
        return None

    def _block(self, f: bytes) -> int | None:
        """Her chip 0x04 as she last read the BMS: the battery's charge and, in the first one, the
        alarms that were on before he watched. All zeros until her first reading."""
        try:
            r = stp.Registers.unpack(f)
        except ValueError:
            return None
        if r.chip != stp.CHIP_BMS or r.reg or len(r.values) != stp.BMS_LEN:
            return None
        b = stp.Battery.unpack(r.values)
        soc = self.charge.reading(b)
        if soc is not None:
            self.low = (soc, b)
            self.said.append(f"the battery at {soc} %" + (
                f", the suit shut down in {OFF_S:.0f} s" if soc == EMPTY else ""))
        if self.battery or not b.pack_mv:
            return None
        self.battery = True
        reasons = [self._alarm(bit) for bit in range(32) if b.alarms >> bit & 1]
        return next((x for x in reasons if x), None)

    def _alarm(self, bit: int) -> int | None:
        self.said.append(f"the BMS's alarm {bit}, {BMS_ALARMS.get(bit, 'unknown')}")
        return 6 if bit in BMS_FATAL else None

    def tick(self, now: float) -> int | None:
        if now - self.heard > self.silent_s:
            return 4
        if self.cycle is not None and now - self.cycle > self.cycles_s and self.heard > self.cycle:
            return 3                          # she answers, and no cycle: her datagrams silent
        return None
