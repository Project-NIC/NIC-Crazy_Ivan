"""python3 -m storoz [run | halt [REASON] | resume | status | mark]

run     the daemon, by systemd
halt    halt the suit, by hand (9) or for a service that found its fatal (8, 11)
resume  the suit let run again, the cause cleared: its target, and Mamka asked for the suit
status  running, or halted and why
mark    the clean shutdown's mark, from a unit's ExecStop as the system goes down; none after a halt
"""
import argparse
import sys

from storoz import REASONS, Storoz, describe
from storoz.buttons import Hold
from storoz.core import mark
from ci.port import from_systemd


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Storož, Baťa's halt")
    ap.add_argument("what", nargs="?", default="run",
                    choices=("run", "halt", "resume", "status", "mark"))
    ap.add_argument("reason", nargs="?", type=int, default=9)
    a = ap.parse_args(argv)
    if a.what == "status":
        print(describe())
    elif a.what == "mark":
        if not mark():
            print("no mark: the suit did not run")
    elif a.what == "halt":
        if a.reason not in REASONS:
            ap.error(f"a reason of {sorted(REASONS)}")
        Storoz().halt(a.reason)
    elif a.what == "resume":
        Storoz().resume()
    else:
        try:
            Storoz(port=from_systemd(), buttons=Hold()).serve()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
