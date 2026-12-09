"""python3 -m output: Baťa's output service, by systemd, on the port ci-btp.socket hands it over;
run by hand without it, it binds UDP 61001 itself."""
import socket
import sys

from output import Output
from ci import btp
from ci.port import from_systemd


def main() -> int:
    port = from_systemd()
    if port is None:
        port = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        port.bind(("", btp.PORT))
    try:
        Output(port).serve()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
