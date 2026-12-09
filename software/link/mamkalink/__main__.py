"""python3 -m mamkalink [--socket PATH] [--address A] [--mamka A] [--port N]

The Mamka link, run by systemd; every option the fixed one by default (mamka/SOFTWARE.md, *The
Ethernet to Baťa*)."""
import argparse
import sys

from ci import stp

from mamkalink import Daemon


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="the one owner of the UDP socket to Mamka")
    ap.add_argument("--socket", default=stp.LINK_SOCKET, help="the clients' local socket")
    ap.add_argument("--address", default=stp.BATA_ADDRESS, help="Baťa's on his port to her")
    ap.add_argument("--mamka", default=stp.MAMKA_ADDRESS, help="Mamka's address")
    ap.add_argument("--port", type=int, default=stp.UDP_PORT, help="the UDP port, both ends")
    a = ap.parse_args(argv)
    d = Daemon(a.socket, a.address, a.port, a.mamka, a.port)
    try:
        d.serve()
    except KeyboardInterrupt:
        d.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
