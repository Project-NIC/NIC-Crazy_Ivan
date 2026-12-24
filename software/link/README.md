# The Mamka link

**The one owner of the UDP socket to Mamka on Baťa:** Storož, the services and the map speak to
her through it, over a local socket, in her own datagrams, as gpsd owns a GPS for its clients
([Baťa](../../bata/SOFTWARE.md#storož)). Python 3, the standard library only; the codecs are the
protocol's ([protocol](../protocol/README.md)).

| file | what is in it |
|---|---|
| `mamkalink/router.py` | what goes where: every datagram of hers to every client, a cycle as it came; a client's commands numbered anew on the way down, each answer, by its unit, its number and its kind, back to the one who asked with its number, from frames of kind 3 or a cycle's seven places |
| `mamkalink/daemon.py` | the loop: the UDP socket at the fixed addresses, the clients' Unix socket of kind SOCK_SEQPACKET, a client that does not read losing datagrams and holding nobody; systemd's READY=1 and WATCHDOG=1 |
| `mamkalink/client.py` | a service's side: the link's socket, connected again at the next send once gone, its frames down in datagrams of kind 3, every datagram of hers read |
| `tests/` | two clients with the same command's number, events and unasked frames to all, an event with the number of a write that waits, an answer in a cycle, the bus test as it came; on this machine, the simulator's Mamka over UDP brought up by the map through the link while another client listens, a client that finds the link again, and one that does not read |

```
python3 -m mamkalink                          # on Baťa, at the fixed addresses and socket
python3 -m unittest discover -s tests -t .
```

- **The clients** connect to `/run/mamka-link/link.sock`: a connection is a subscription, its
  end the client gone. A client sends datagrams of kind 3 only, as Baťa would send them to Mamka,
  and gets every datagram she sends.
- **The addresses** are the fixed ones ([Mamka](../../mamka/SOFTWARE.md#the-ethernet-to-baťa)):
  bound to 172.31.255.1, port 61000, datagrams taken from 172.31.255.2 alone.
- **Its unit,** `mamka-link.service` in [units](../units/README.md): `Type=notify`,
  `WatchdogSec=5s`, `Restart=always` with no limit on how often, `IgnoreOnIsolate=yes`, outside
  `suit.target`,
  `RuntimeDirectory=mamka-link` for the socket, after `network-online.target`, since it binds
  Baťa's address; on cpu7.
- **Not yet:** the second way, the SPI on Baťa's header, which waits for the board; how long the
  hop through the link takes on the ROCK 5T, measured there.
