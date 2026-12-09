# Mamka's reader

**The measurement started and Mamka's cycles taken in order on Baťa**
([Baťa](../../bata/SOFTWARE.md#storož), [Porjadok](../../porjadok/SOFTWARE.md#into-baťa)). Python 3,
the standard library only; the codecs are the protocol's ([protocol](../protocol/README.md)), Mamka
reached through the link ([link](../link/README.md)), the units and the exchanges the map's
([map](../map/README.md)).

| file | what is in it |
|---|---|
| `reader/service.py` | the start: the tables, *get ready* to each, once more to one that has not answered, the first *start*; the loop through the link; *stop* at the end, her event 5 ending it too; the counts to the journal once a minute |
| `reader/cycles.py` | her cycles in order by their full numbers, a jump asked for again, a cycle lost after 16 cycles; each place's unit from its frame; the IMU steps put together |
| `reader/__main__.py` | `run`, by systemd after the map's bring-up |
| `tests/` | the simulator's suit in order, a jump asked for again, one sent again and one lost; through the link to the simulator's Mamka, the units' tables, *get ready*, *start*, the cycles at a cycle every 2 ms with two lost on the way and sent again from her ring, *stop*; her power command ending the measuring and not the reader; no unit ready, no *start* and a failure |

```
python3 -m reader --map /var/lib/suit/map.json    # by systemd, after the map's unit is ready
python3 -m unittest discover -s tests -t .
```

- **Its unit,** `suit-reader.service` in [units](../units/README.md), in `suit.target`, `After=`
  the map's and `Requires=` it, the map's unit `Type=notify` and ready once its bring-up is done;
  `KillSignal=SIGINT`, so a stop ends it as Ctrl-C does, with *stop* to Mamka; WATCHDOG=1 at
  every pass; on cpu7, with the link's thread (see
  [Baťa](../../bata/SOFTWARE.md#cores-on-the-rock-5t)).
- **The places** of a cycle are found by each frame's own unit, so it needs no table of their
  order; a frame whose 16-bit number is not its cycle's is counted, not used.
- **Not yet:** the envelopes and the quaternions, the windows for the model, which come with the
  model; Python's time for a cycle on the ROCK 5T, measured on the board.
