# The output service

**Baťa's CI-BTP out of the suit while it runs,** its first part: Baťa's port, UDP 61001, the
*subscribe* answered as Baťa answers it, Mamka's events sent on, the battery low told, and once a
second an alive frame to each subscriber that got nothing else
([Baťa](../../bata/SOFTWARE.md#storož), [Porjadok](../../porjadok/SOFTWARE.md#ci-btp)). Python 3,
the standard library only; the codecs and the port are the protocol's
([protocol](../protocol/README.md)), Mamka reached through the link ([link](../link/README.md)).

| file | what is in it |
|---|---|
| `output/service.py` | the loop: the port and the link read, the BMS's block asked for once a second, her events sent on, the battery low told, the alive frames |
| `output/__main__.py` | `run`, on the port systemd hands over, or UDP 61001 bound by itself |
| `tests/` | the answer and its class, her button, her BMS alarm with the pack's voltage and current and her stop with its cycle, a cycle sent again and her other events not sent, the battery low told, again with its count, to a subscriber that came later too, the alive frames, a subscriber lapsing, the packets' frames; through the link to the simulator's Mamka, the BMS read and her alarm sent on |

```
python3 -m output              # by systemd, Sockets=ci-btp.socket; by hand, UDP 61001
python3 -m unittest discover -s tests -t .
```

- **Her events:** 1 and 2, a button of a simple headband on line 8, as CI-BTP's 1 and 2, the
  button in `which`; 4, a BMS alarm, as CI-BTP's 3, the alarm's bit in `which`, and the pack's
  voltage (u16, 10 mV) and current (i16, 10 mA) from her chip 0x04 as last read; 6 and 7,
  measuring started and stopped, as CI-BTP's 5 and 6 with the cycle (u32). The frame's
  sample is the event's cycle. Her other events have no CI-BTP event; a cycle sent again, which
  another client of the link asked for, is not read.
- **The battery low** is CI-BTP's 10, the BMS's state of charge in `which` and the pack's voltage
  and current as in 3: at 20 % and anew at 0 %, by the rule Storož shares, `ci/charge.py` of the
  protocol, and from then on once a second, the same event with the same count, so a subscriber that
  comes later hears it too (see [Baťa](../../bata/SOFTWARE.md#storož)). At 0 % Storož shuts the suit
  down.
- **Its unit,** `suit-output.service` in [units](../units/README.md), in `suit.target`,
  `Sockets=ci-btp.socket`, so it shares Baťa's port with Storož, who reads it only while the suit
  is halted (see [Storož](../storoz/README.md)); WATCHDOG=1 at every pass; on cpu6.
- **Not yet:** the snapshots, the meta packets, the ECG and the vitals, from the model and the
  signals; CI-BTP's events 4 and 7, from the services that know them.
