"""Mamka's reader on Baťa (bata/SOFTWARE.md, *Storož*, Mamka's reader): the measurement started, her
cycles taken in order, a lost one asked for again.

The codecs are the protocol's (`software/protocol/ci`), the link's client the link's
(`software/link`), the map and its exchanges the map's (`software/map`), all found beside this
folder.
"""
import os
import sys

_SOFTWARE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _part in ("protocol", "link", "map"):
    if os.path.join(_SOFTWARE, _part) not in sys.path:
        sys.path.insert(0, os.path.join(_SOFTWARE, _part))

from .cycles import HOLD, Cycles      # noqa: E402,F401
from .service import Reader           # noqa: E402,F401
