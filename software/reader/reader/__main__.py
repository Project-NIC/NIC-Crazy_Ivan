"""python3 -m reader [--up units.json]: Mamka's reader, by systemd; it starts the measuring at the
end of every bring-up, the map's file of the units that are up its word for it."""
import argparse
import sys

from reader import Reader
from suitmap.link import UP


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mamka's reader")
    ap.add_argument("--up", default=UP, help="the map's file of the units that are up")
    a = ap.parse_args(argv)
    r = Reader(a.up)
    try:
        return 0 if r.serve() else 1
    except KeyboardInterrupt:
        r.stop_measuring()
    return 0


if __name__ == "__main__":
    sys.exit(main())
