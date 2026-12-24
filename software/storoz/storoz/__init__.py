"""Storož (bata/SOFTWARE.md, *Storož*): when something fatal breaks he stops the household,
leaves the gate open and says why.

The codecs are the protocol's (`software/protocol/ci`), the link's beside it
(`software/link`), both found beside this folder.
"""
import os
import sys

_SOFTWARE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _part in ("protocol", "link"):
    if os.path.join(_SOFTWARE, _part) not in sys.path:
        sys.path.insert(0, os.path.join(_SOFTWARE, _part))

from .core import BMS_ALARMS, BMS_FATAL, REASONS, State, Watch, describe, mark  # noqa: E402,F401
from .daemon import Storoz, Systemd                             # noqa: E402,F401
