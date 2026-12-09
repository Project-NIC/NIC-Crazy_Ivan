"""python3 -m suitmap --map map.json [--sim 16] [--host 127.0.0.1] [--port 8080]

The map's page. `--sim` brings a simulated suit up through the Mamka link, the simulator's
Mamka finding its units, their UIDs as the simulator makes them; the LED's button blinks the
simulated unit's. The link over UDP waits for the addresses on Baťa's network."""
import argparse
import sys

from suitmap import Map
from suitmap.link import Link, loopback
from suitmap.web import serve


def simulated(m: Map, n: int) -> Link:
    from suitsim import Suit, Mamka
    link = Link(m, *loopback(Mamka(Suit.standard(n).units)))
    link.bring_up()
    for p in link.problems:
        print(p)
    return link


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="the suit's map")
    ap.add_argument("--map", required=True, help="the map's JSON file")
    ap.add_argument("--sim", type=int, default=0, help="bring up a simulated suit of n modules")
    ap.add_argument("--host", default="127.0.0.1", help="Baťa's address on the local network")
    ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args(argv)
    m = Map(a.map)
    link = simulated(m, a.sim) if a.sim else None
    server = serve(m, a.host, a.port, blink=link.blink) if link else serve(m, a.host, a.port)
    print(f"the map on http://{a.host}:{a.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
