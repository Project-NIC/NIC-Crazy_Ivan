"""python3 -m suitmap --map map.json [--mamka | --sim 16] [--host 127.0.0.1] [--port 8080]

The map's page, up at once, and beside it the listener that finishes every bring-up Mamka
begins: `--mamka` through the Mamka link on Baťa, its local socket; `--sim` with a simulated suit,
the simulator's Mamka finding its units, their UIDs as the simulator makes them. The map raises no
line of its own accord: Storož asks for the suit, or a person on the page."""
import argparse
import os
import sys
import threading
import time

from suitmap import Map
from suitmap.link import UP, Hands, Link, Local, Simulated
from suitmap.web import serve
from mamkalink import notify

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "storoz"))
from storoz import describe                    # noqa: E402  Storož's state, from his file

HUNG_S = 10.0                   # s without a pass of the listener: hung, the watchdog not fed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="the suit's map")
    ap.add_argument("--map", required=True, help="the map's JSON file")
    ap.add_argument("--sim", type=int, default=0, help="a simulated suit of n modules")
    ap.add_argument("--mamka", action="store_true", help="the suit, through the Mamka link")
    ap.add_argument("--up", default=UP, help="with --mamka: the file of the units that are up")
    ap.add_argument("--host", default="127.0.0.1", help="Baťa's address on the local network")
    ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args(argv)
    m = Map(a.map)
    way = None
    if a.sim:
        from suitsim import Mamka, Suit
        way = Simulated(Mamka(Suit.standard(a.sim).units)).way
    elif a.mamka:
        def way():
            return Local().way()
    link = Link(m, *way(), up=a.up if a.mamka else None, say=print) if way else None
    server = serve(m, a.host, a.port, storoz=describe, hands=Hands(m, way) if way else None)
    print(f"the map on http://{a.host}:{a.port}/")
    if link:
        threading.Thread(target=link.serve, daemon=True).start()

    def alive():                               # at every pass of serve_forever
        if link is None or time.monotonic() - link.passed < HUNG_S:
            notify(b"WATCHDOG=1")
    server.service_actions = alive
    notify(b"READY=1")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
