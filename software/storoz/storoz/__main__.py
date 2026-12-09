"""python3 -m storoz [run | halt [REASON] | resume | status | mark]

run     the daemon, by systemd
halt    halt the suit, by hand (9) or for a service that found its fatal (8, 11)
resume  the suit's target again and the power's command 5 to Mamka, the cause cleared
status  running, or halted and why
mark    the clean shutdown's mark, from a unit's ExecStop as the system goes down
"""
import argparse
import os
import sys

from storoz import REASONS, Storoz, describe
from storoz.buttons import Hold
from storoz.core import MARK
from storoz.subscribers import from_systemd


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Storož, Baťa's halt")
    ap.add_argument("what", nargs="?", default="run",
                    choices=("run", "halt", "resume", "status", "mark"))
    ap.add_argument("reason", nargs="?", type=int, default=9)
    a = ap.parse_args(argv)
    if a.what == "status":
        print(describe())
    elif a.what == "mark":
        os.makedirs(os.path.dirname(MARK), exist_ok=True)
        open(MARK, "w").close()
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
