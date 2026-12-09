"""Baťa's output service (bata/SOFTWARE.md, *Baťa's port*): CI-BTP out of the suit while it runs.

The codecs and the port are the protocol's (`software/protocol/ci`), the link's client the
link's (`software/link`), both found beside this folder.
"""
import os
import sys

_SOFTWARE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _part in ("protocol", "link"):
    if os.path.join(_SOFTWARE, _part) not in sys.path:
        sys.path.insert(0, os.path.join(_SOFTWARE, _part))

from .service import FROM_MAMKA, Output   # noqa: E402,F401
