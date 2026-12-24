"""The battery's charge against Baťa's two thresholds (bata/SOFTWARE.md, *Storož*), one rule for
the two services that hold his port in turn: the output service tells the wearer while the suit
runs, Storož while it is halted; and Storož shuts the suit down at the second.

The charge is the BMS's, its 0-100 % the pack's 20-80 % (babuska/SOFTWARE.md), as Mamka last read
it into her chip 0x04; all zeros there are no reading yet. Each threshold is told once: the pack is
charged with the suit off, so while the suit runs its charge only falls.
"""
from __future__ import annotations

from collections import deque

from . import stp

LOW = 20                      # %, the wearer warned: UPower's PercentageLow, Linux on a battery
EMPTY = 0                     # %, the wearer told again, and the suit shut down in order
READINGS = 3                  # in a row at a threshold or under it: one wrong one is nothing


class Charge:
    def __init__(self) -> None:
        self.last: deque[int] = deque(maxlen=READINGS)
        self.reached: int | None = None       # the lowest threshold told

    @property
    def now(self) -> int | None:
        """%, the highest of the last READINGS, or None while there are fewer."""
        return max(self.last) if len(self.last) == READINGS else None

    def reading(self, b: stp.Battery) -> int | None:
        """The charge when it has just come down to a threshold, else None."""
        if not b.pack_mv:
            return None
        self.last.append(b.soc)
        if self.now is None or self.now > LOW:
            return None
        at = EMPTY if self.now == EMPTY else LOW
        if self.reached is not None and self.reached <= at:
            return None
        self.reached = at
        return self.now
