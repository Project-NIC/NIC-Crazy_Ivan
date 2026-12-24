# The map

**Baťa's map:** the suit's table of what is fitted and every unit's settings, keyed by the UID,
in one JSON file, shown and set through a page of plain HTML forms, and Baťa's side of every
bring-up
([Baťa](../../bata/SOFTWARE.md#the-map)). Python 3, the standard library only; the protocol's
codecs and simulator beside it.

| file | what is in it |
|---|---|
| `suitmap/core.py` | a bring-up put against the map: the piece each line carries, set by hand, the places known without asking, a replaced module's place to confirm, the questions and the answers, the numbers by type, the missing kept until forgotten, the numbers given at the bring-up, one module driving the bias, the settings and the writes they make at a start; what is up now, the suit's mode, the units' last diagnostics |
| `suitmap/link.py` | Baťa's side of a bring-up, over her datagrams. The listener, for as long as the map runs: *discover*'s answers until event 3, the numbers by *assign*, the tables in one or two reads, the boot log's two newest records, this start and the run before it as NIC-SDK's lines, Mamka's own two printed with what failed, the map, the settings written; what failed, unit by unit; the order of the cycle's places from the slots taken; the units that are up written into a file for her reader, and taken away at her event 5 or 8. What a person asks for on the page: the LED's blink, the bring-up again, the bus test. The transport through the link's local socket, or to the simulator's Mamka; the exchanges and the tables' reads Mamka's reader's too |
| `suitmap/web.py` | the page: the lines' pieces, what the last bring-up found wrong, the questions, the table by line, the settings as buttons, the bring-up again; reloading every 2 s, no JavaScript; a line's piece, a unit's place with the LED to blink and the bus test each on a page of its own |
| `suitmap/lists.py` | the place list and the pieces of the suit; the IMUs' places on the bones and the joint list, a first draft |
| `tests/` | a bring-up through the simulator's Mamka, one that another client asked for, one without its event 3, the lines down in the middle of one, the map started again while the suit runs, the numbers kept over the lines' restart, the LED; the known places, the lines' pieces by hand, a headband on line 8, the answers and the numbers, a replacement, forgetting, one bias, moved and never copied, the modes, the suit's settings and a start's writes; the page over HTTP with its choices, buttons and problems, the bus test with a cable that damages frames; the lists against the simulator |

```
python3 -m suitmap --map /tmp/map.json --sim 16 --port 8080      # a simulated suit, brought up
                                                                  # by the simulated Mamka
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
- **The settings:** one module drives the bias, a second one chosen takes it over, a replacement
  takes it with the place, and a unit placed again gives it up; with no module that is up driving
  it, the page asks which one is to. Each strip's
  ground layer driven, the default, or on ground; for the whole suit the IMU mode and the
  ADS1298's 25 registers a chip, first and second; only while nothing is measured, and
  `start_writes` gives what Mamka sends a unit at its next start. The file's fields are tabled in
  [Baťa](../../bata/SOFTWARE.md#the-map).
- **Listening** on 127.0.0.1 unless given an address; on Baťa on every address, his firewall
  letting the page in from him and Borovičok's port alone ([install](../install/README.md)).
- **The Mamka link** runs over two callables, a datagram sent and the datagrams come since:
  `--mamka` gives it the local socket of the link on Baťa ([link](../link/README.md)), the one
  owner of the UDP socket to her; `--sim` and the tests give it the simulator's Mamka. The map
  raises no line by itself: [Storož](../storoz/README.md) asks Mamka for the suit, or a person on
  the page, and at every event 3 of hers the listener does Baťa's part.
- **The units that are up** are written into `/run/suit/units.json`, their numbers, their lines
  and their slots, as each bring-up ends: a new file is the word for Mamka's reader to begin
  ([reader](../reader/README.md)). It goes as the lines go down; the map started again finds the
  units by it and changes nothing on them.
- **On the page,** for the suit itself: the bring-up again, the lines off and on, at any time;
  *discover* alone, for a unit that lost its number, with nothing powered off, and the bus test,
  for a time chosen, both in the service mode. The test shows for each unit the frames sent, the
  frames it received, its bytes in error and the frames that came back: what it received and did
  not come back was lost on the way up.
- **Its unit,** `suit-map.service` in [units](../units/README.md), is wanted by
  `multi-user.target`, so its page is up from Baťa's start and stays up in a halt; READY=1 once
  the page listens, then WATCHDOG=1 at every pass of its server's loop while the listener passes
  too. Storož's state comes from his file ([storoz](../storoz/README.md)), "unknown" where he has
  not run.
- **The joint list, a first draft,** also as a table in [Baťa](../../bata/SOFTWARE.md#the-map):
  96 values of the 127, from the IMUs' places in Bogatyr's
  CONSTRUCTION: the spine in four joints, each side's scapula, clavicle, shoulder (swing and
  twist), elbow, forearm, wrist, the thumb's three and each finger's three, hip (swing and twist),
  knee, ankle, midfoot and big toe; the ranges first guesses with room to spare. The glove's zones
  are in the order of its branches, the thumb first, then index, middle, ring, little and carpus
  ([Rubaška](../../rubaska/HARDWARE.md#the-glove)); the sock's four places are a guess until its
  table is fixed.
