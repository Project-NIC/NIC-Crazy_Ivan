"""python3 -m suitsim --seconds 1 --modules 16 --out /tmp/sim: a suit for a second, into files."""
import argparse
import os
import sys

from suitsim import Suit, Bata, run_cycle, write_frames, write_table, read_frames, summarize
from ci import btp, stp


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="simulate the suit and write what Baťa would")
    ap.add_argument("--seconds", type=float, default=1.0)
    ap.add_argument("--modules", type=int, default=16)
    ap.add_argument("--no-gloves", action="store_true")
    ap.add_argument("--no-socks", action="store_true")
    ap.add_argument("--no-feet", action="store_true")
    ap.add_argument("--rate", type=int, choices=(256, 128, 64, 32), default=128)
    ap.add_argument("--bad", type=float, default=0.0,
                    help="share of frames that arrive bad, e.g. 0.001")
    ap.add_argument("--lost", type=float, default=0.0,
                    help="share of datagrams lost on the way to Baťa, e.g. 0.001")
    ap.add_argument("--out", default="sim")
    ap.add_argument("--summarize", help="only read a .cibtp file and print what it holds")
    a = ap.parse_args(argv)
    if a.summarize:
        print(summarize(read_frames(a.summarize)))
        return 0
    suit = Suit.standard(a.modules, not a.no_gloves, not a.no_socks, not a.no_feet, bad_frame_rate=a.bad,
                         lost_rate=a.lost)
    rate = {256: btp.RATE_256, 128: btp.RATE_128, 64: btp.RATE_64, 32: btp.RATE_32}[a.rate]
    bata = Bata(suit.units, rate=rate)
    cycles = int(a.seconds * stp.ADS_SPS)
    for _ in range(cycles):
        run_cycle(suit, bata)
    bata.close()
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "ethernet.bin"), "wb") as f:
        for d in suit.datagrams:
            f.write(d)
    write_frames(os.path.join(a.out, "output.cibtp"), bata.frames_out)
    write_table(os.path.join(a.out, "table.json"), suit.units)
    size = sum(len(d) for d in suit.datagrams)
    print(f"cycles {cycles}, datagrams {len(suit.datagrams)} ({size / 1e6:.2f} MB), "
          f"suit {suit.stats}, Baťa: cycles {bata.cycles}, empty places {bata.empty}, "
          f"again {bata.again}, lost {bata.lost}, out of step {bata.out_of_step}, "
          f"IMU steps {bata.steps}")
    print("output.cibtp:", summarize(read_frames(os.path.join(a.out, 'output.cibtp'))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
