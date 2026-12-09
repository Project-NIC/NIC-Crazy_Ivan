# The map

**Baťa's map:** the suit's table of what is fitted and every unit's settings, keyed by the UID,
in one JSON file, shown and set through a page of plain HTML forms
([Baťa](../../bata/SOFTWARE.md#the-map)). Python 3, the standard library only; the protocol's
codecs and simulator beside it.

| file | what is in it |
|---|---|
| `suitmap/core.py` | a bring-up put against the map: the piece each line carries, set by hand, the places known without asking, a replaced module's place to confirm, the questions and the answers, the numbers by type, the missing kept until forgotten, the numbers given at the bring-up, the settings in the service mode and the writes they make at a start |
| `suitmap/link.py` | the Mamka link, Baťa's side of a bring-up: *discover*'s answers until event 3, the numbers by *assign*, the tables in one or two reads, the boot log's two newest records, this start and the run before it as NIC-SDK's lines, Mamka's own two printed with what failed, the map, the settings written; the LED's blink; what failed, unit by unit; the order of the cycle's places from the slots taken; its transport through the link's local socket, or to the simulator's Mamka; its exchanges and the tables' reads Mamka's reader's too |
| `suitmap/web.py` | the page: the lines' pieces, the questions with the free places and the LED to blink, the table by line, the settings as buttons; reloading every 2 s, no JavaScript |
| `suitmap/lists.py` | the place list and the pieces of the suit; the IMUs' places on the bones and the joint list, a first draft |
| `tests/` | a bring-up through the simulator's Mamka, the numbers kept over the lines' restart, the LED; the known places, the lines' pieces by hand, a headband on line 8, the answers and the numbers, a replacement, forgetting, one bias, the service mode, the suit's settings and a start's writes, the page over HTTP, the lists against the simulator |

```
python3 -m suitmap --map /tmp/map.json --sim 16 --port 8080      # a simulated suit, brought up
                                                                  # through the simulated Mamka
python3 -m suitmap --map map.json --mamka --host <Baťa's address>  # the suit, through the link
python3 -m unittest discover -s tests -t .
```

The units' boot logs are read with NIC-SDK's `tools/bootlog.py`
(see [the protocol's page](../protocol/README.md)); without it the map says so among its problems.

- **A line is a port:** by default it carries the piece of its own number (1 the left arm, 2 the
  right arm, 3 the left leg, 4 the right leg, 5 the head, 6 the chest, 7 the back and neck), line 8
  none, a reserve; the page sets any other piece by hand, at any time.
- **Known without asking:** the glove and the sock by their kind in the last place of an arm's or
  a leg's piece, so a line that carries one carries a limb; a piece of one place, the head or the
  chest, takes its one module. A new UID where exactly one unit of its kind is missing takes its
  place, and the person confirms it; a unit moved to another line is asked about again, and a
  unit can be asked about again by hand.
- **Asked:** the three modules of each limb and line 7's two, at the first fitting, and whatever
  a line carries that is not the default: the page asks which of the free places of the piece
  (of every piece, for a line that carries none), the unit's LED blinking at a button. The number
  every unit has from the bring-up: its own from the map, or a new one's, the type's next free one
  (0x61… modules, 0xE1… gloves and socks); a replacement keeps its own.
- **The settings:** one module drives the bias, a second one chosen takes it over; each strip's
  ground layer driven, the default, or on ground; for the whole suit the IMU mode and the
  ADS1298's 25 registers a chip, first and second; only in the service mode, and `start_writes`
  gives what Mamka sends a unit at its next start. The file's fields are tabled in
  [Baťa](../../bata/SOFTWARE.md#the-map).
- **Listening** on 127.0.0.1 unless given an address; on Baťa on every address, his firewall
  letting the page in from him and Borovičok's port alone ([install](../install/README.md)).
- **The Mamka link** runs over two callables, a datagram sent and the datagrams come since:
  `--mamka` gives it the local socket of the link on Baťa ([link](../link/README.md)), the one
  owner of the UDP socket to her, the lines restarted first (power command 3); `--sim` and the
  tests give it the simulator's Mamka. Once the bring-up is done it tells systemd READY=1, so
  Mamka's reader, ordered after it, starts the measurement ([reader](../reader/README.md)), and
  then WATCHDOG=1 at every pass of its server's loop. Its unit, `suit-map.service` in
  [units](../units/README.md), is wanted by `multi-user.target`, so its page stays up in a halt.
  Storož's state comes from his file
  ([storoz](../storoz/README.md)), "unknown" where he has not run.
- **The joint list, a first draft,** also as a table in [Baťa](../../bata/SOFTWARE.md#the-map):
  96 values of the 127, from the IMUs' places in Bogatyr's
  CONSTRUCTION: the spine in four joints, each side's scapula, clavicle, shoulder (swing and
  twist), elbow, forearm, wrist, the thumb's three and each finger's three, hip (swing and twist),
  knee, ankle, midfoot and big toe; the ranges first guesses with room to spare. The glove's zones
  taken in the order index, middle, ring, little, thumb, carpus and the sock's four places
  are guesses until their tables are fixed.
