"""A suit on paper: units on their lines, Mamka's datagrams, Baťa's output.

Everything is built from the codecs in `ci`, cycle by cycle, so the converters and readers can be
written and tried before a board exists. Nothing here measures anything: the signals are made up,
the timing is counted in cycles, not seconds.
"""
from .suit import Suit, Module, Glove                 # noqa: F401
from .bata import Bata, run_cycle                     # noqa: F401
from .mamka import Mamka                              # noqa: F401
from .files import read_frames, write_frames, write_table, summarize   # noqa: F401
