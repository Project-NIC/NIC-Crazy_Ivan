# Mamka's reader

**The measurement started and Mamka's cycles taken in order on Baťa**
([Baťa](../../bata/SOFTWARE.md#storož), [Porjadok](../../porjadok/SOFTWARE.md#into-baťa)). Python 3,
the standard library only; the codecs are the protocol's ([protocol](../protocol/README.md)), Mamka
reached through the link ([link](../link/README.md)), the units and the exchanges the map's
([map](../map/README.md)).

| file | what is in it |
|---|---|
| `reader/service.py` | the start at the end of every bring-up: the tables, *get ready* to each, to all once more when one has not answered, the first *start*, sent again until her event 6 or a cycle says it was taken; the loop through the link; *stop* at the end, her event 5 or 8 ending the measuring too; the counts to the journal once a minute |
| `reader/cycles.py` | her cycles in order by their full numbers from the first, a jump asked for again, a cycle lost after 16 cycles; each place's unit from its frame; the IMU steps put together |
| `reader/__main__.py` | `run`, by systemd |
| `tests/` | the simulator's suit in order, a jump asked for again, the first cycles too, one sent again and one lost; through the link to the simulator's Mamka, the units' tables, *get ready*, *start*, the cycles at a cycle every 2 ms with four lost on the way and sent again from her ring, *stop*; a *start* lost; a unit that does not answer and one with an IMU missing; a new bring-up starting it anew; a reader that died reading on; a stopped suit brought up anew; no unit ready or no bring-up, no *start* and a failure |

```
python3 -m reader              # by systemd, on Baťa
python3 -m unittest discover -s tests -t .
```

- **When it begins:** the map writes the units that are up into `/run/suit/units.json` at the end
  of every bring-up ([map](../map/README.md)); a new file is a new start. With none for 20 s it
  ends with an error, and the second time within a minute Storož halts the suit.
- **Its unit,** `suit-reader.service` in [units](../units/README.md), in `suit.target`, `After=`
  the map's; `KillSignal=SIGINT`, so a stop ends it as Ctrl-C does, with *stop* to Mamka;
  WATCHDOG=1 at every pass; on cpu7, with the link's thread (see
  [Baťa](../../bata/SOFTWARE.md#cores-on-the-rock-5t)). Started again after a crash of its own, it
  reads on from the cycle that comes, the measuring untouched.
- **The places** of a cycle are found by each frame's own unit, so it needs no table of their
  order; a frame whose 16-bit number is not its cycle's is counted, not used.
- **Not yet:** the envelopes and the quaternions, the windows for the model, which come with the
  model; Python's time for a cycle on the ROCK 5T, measured on the board.
