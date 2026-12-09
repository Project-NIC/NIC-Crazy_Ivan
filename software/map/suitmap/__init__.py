"""Baťa's map (bata/SOFTWARE.md, *The map*): the suit's table of what is fitted and every unit's
settings, keyed by the UID, kept in one JSON file and shown and set through plain HTML forms.

The codecs are the protocol's (`software/protocol/ci`), systemd's readiness the link's
(`software/link`), both found beside this folder.
"""
import os
import sys

_SOFTWARE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _part in ("protocol", "link"):
    if os.path.join(_SOFTWARE, _part) not in sys.path:
        sys.path.insert(0, os.path.join(_SOFTWARE, _part))

from .lists import PLACES, PIECES, JOINTS, IMU_PLACES   # noqa: E402,F401
from .core import Map, Seen                               # noqa: E402,F401
