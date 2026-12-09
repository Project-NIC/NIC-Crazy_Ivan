"""The Mamka link (bata/SOFTWARE.md, *Storož*): the one owner of the UDP socket to Mamka, Baťa's
services and Storož its clients over a local socket, in Mamka's own datagrams.

The codecs are the protocol's (`software/protocol/ci`), found beside this folder.
"""
import os
import sys

_SOFTWARE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if os.path.join(_SOFTWARE, "protocol") not in sys.path:
    sys.path.insert(0, os.path.join(_SOFTWARE, "protocol"))

from .router import Router                 # noqa: E402,F401
from .daemon import Daemon, notify         # noqa: E402,F401
from .client import Client                 # noqa: E402,F401
