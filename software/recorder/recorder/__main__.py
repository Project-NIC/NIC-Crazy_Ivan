"""python3 -m recorder --table sim/table.json --ethernet sim/ethernet.bin --out r.bdf

Mamka's datagrams from a file, as the simulator writes them, into a BDF+ recording. The live
source, Baťa's reader of her datagrams, comes with the first Mamka."""
import argparse
import sys

from recorder import Recorder, load_table, read_datagrams


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="record Mamka's datagrams into BDF+")
    ap.add_argument("--table", required=True, help="the units, table.json")
    ap.add_argument("--ethernet", required=True, help="Mamka's datagrams, ethernet.bin")
    ap.add_argument("--out", required=True, help="the BDF+ file")
    ap.add_argument("--units", default="", help="the units' numbers, e.g. 0x61,0x62; all if none")
    ap.add_argument("--no-imu", action="store_true", help="the EMG alone")
    a = ap.parse_args(argv)
    table = load_table(a.table)
    units = [int(x, 0) for x in a.units.split(",") if x]
    rec = Recorder(table, a.out, units=units, imus=not a.no_imu)
    for datagram in read_datagrams(a.ethernet):
        rec.feed(datagram)
    print(rec.close())
    return 0


if __name__ == "__main__":
    sys.exit(main())
