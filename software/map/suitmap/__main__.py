"""python3 -m suitmap --map map.json [--sim 16] [--host 127.0.0.1] [--port 8080]

The map's page. `--mamka` brings the suit up through the Mamka link on Baťa, its local socket;
`--sim` brings a simulated suit up, the simulator's Mamka finding its units, their UIDs as the
simulator makes them. The LED's button blinks the unit's."""
import argparse
import os
import sys

from suitmap import Map
from suitmap.link import Link, Local, loopback
from suitmap.web import serve
from mamkalink import notify

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "storoz"))
from storoz import describe                    # noqa: E402  Storož's state, from his file


def told(link: Link) -> None:
    """What the bring-up found wrong, and Mamka's own two newest starts."""
    for p in link.problems:
        print(p)
    for which in ("start", "the run before"):
        if which in link.mamka:
            print(f"Mamka, {which}: {link.mamka[which]}")


def simulated(m: Map, n: int) -> Link:
    from suitsim import Suit, Mamka
    link = Link(m, *loopback(Mamka(Suit.standard(n).units)))
    link.bring_up()
    told(link)
    return link


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="the suit's map")
    ap.add_argument("--map", required=True, help="the map's JSON file")
    ap.add_argument("--sim", type=int, default=0, help="bring up a simulated suit of n modules")
    ap.add_argument("--mamka", action="store_true", help="bring the suit up through the Mamka link")
    ap.add_argument("--host", default="127.0.0.1", help="Baťa's address on the local network")
    ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args(argv)
    m = Map(a.map)
    link = simulated(m, a.sim) if a.sim else None
    if a.mamka:
        local = Local()
        link = Link(m, local.send, local.receive)
        link.bring_up(again=True)
        told(link)
    server = serve(m, a.host, a.port, storoz=describe,
                   **({"blink": link.blink} if link else {}))
    print(f"the map on http://{a.host}:{a.port}/")
    notify(b"READY=1")                         # the bring-up done: the reader may start
    server.service_actions = lambda: notify(b"WATCHDOG=1")   # at every pass of serve_forever
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
