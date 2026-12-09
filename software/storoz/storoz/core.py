"""What Storož decides and where he keeps it: the reasons, the BMS's protective alarms, his state
in a file, and the watch over Mamka's datagrams, the time given, so it is tried without a clock.
"""
from __future__ import annotations

import glob
import os

from ci import stp

REASONS = {1: "an Umnica gone", 2: "an Umnica's converter (PGOOD low)",
           3: "Mamka's datagrams silent", 4: "Mamka silent", 5: "over temperature",
           6: "a protective BMS alarm", 8: "a service that keeps dying", 9: "by hand",
           10: "an unclean start", 11: "two modules driving the bias"}     # 7 free

# the alarms of 0x12A0 that are fatal, by their bit: JK BMS RS485 Modbus general protocol V1.1,
# the live block's 0x00A0; the others, the charge's over-current and low temperature, the pack's
# own voltages, the wires' and the sensors' faults among them, are shown and not fatal
BMS_FATAL = {1: "the MOSFETs over temperature", 4: "a cell over its voltage",
             7: "a short on charge", 8: "over temperature on charge",
             11: "a cell under its voltage", 13: "over-current on discharge",
             14: "a short on discharge", 15: "over temperature on discharge"}

STATE = "/run/storoz/state"       # this boot's: "running", or "halted" and the reason
MARK = "/var/lib/storoz/clean"    # left by a clean shutdown, taken at the next start
SILENT_S = 3.0                    # s without a datagram of hers: Mamka silent, the suit's time
CYCLES_S = 1.0                    # s without a cycle while measuring: her datagrams silent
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
    """Mamka's datagrams as they come through the link: a protective BMS alarm among her events,
    in frames of kind 3 or in a cycle's seven places, is fatal; any datagram of hers says she is
    there, none for SILENT_S says she is silent. Measuring runs from her first cycle to her event
    5, a power command taken: no cycle for CYCLES_S meanwhile, she still answering, says her
    datagrams are silent."""

    def __init__(self, now: float, silent_s: float = SILENT_S, cycles_s: float = CYCLES_S) -> None:
        self.heard = now
        self.cycle: float | None = None       # the last cycle's time while measuring
        self.silent_s, self.cycles_s = silent_s, cycles_s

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
        for f in frames:
            ev = stp.parse_event(f)
            if ev and ev[0] == stp.EV_BMS_ALARM and ev[1] in BMS_FATAL:
                return 6
            if ev and ev[0] in (stp.EV_POWER, stp.EV_STOPPED):
                self.cycle = None             # the cycles stop on purpose, until the next one
        return None

    def tick(self, now: float) -> int | None:
        if now - self.heard > self.silent_s:
            return 4
        if self.cycle is not None and now - self.cycle > self.cycles_s and self.heard > self.cycle:
            return 3                          # she answers, and no cycle: her datagrams silent
        return None
