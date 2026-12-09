"""python3 -m reader --map map.json: Mamka's reader, by systemd, after the map's bring-up."""
import argparse
import sys

from reader import Reader


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mamka's reader")
    ap.add_argument("--map", required=True, help="the map's JSON file")
    a = ap.parse_args(argv)
    r = Reader(a.map)
    try:
        return 0 if r.serve() else 1
    except KeyboardInterrupt:
        r.stop_measuring()
    return 0


if __name__ == "__main__":
    sys.exit(main())
