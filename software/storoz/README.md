# Storož

**Baťa's halt daemon:** when something fatal breaks he stops the household, leaves the gate open
and says why ([Baťa](../../bata/SOFTWARE.md#storož)). Python 3, the standard library only; he
reaches Mamka through the Mamka link ([link](../link/README.md)), the codecs the protocol's.

| file | what is in it |
|---|---|
| `storoz/core.py` | the reasons; the BMS's alarms and which are fatal; his state and the clean shutdown's mark in files; the watch over Mamka's datagrams: the BMS's alarms, the battery's charge, two modules driving the bias, her silence, her resets and her shutdown |
| `storoz/daemon.py` | the start, by suit.target, this boot's state or the clean shutdown's mark; Mamka asked for the suit, her power command 6; the loop once a second; a halt and a resume through `systemctl isolate`; the reason and the power's command 4 to Mamka, 5 at a resume; the battery low told, and at its end the power's command 1 to her; Baťa shut down in order when she says so; the headband's main button held resuming for the reasons 8–10 |
| `storoz/buttons.py` | the headband's main button: her input device found by its name, its events read, a press held 3 s |
| `storoz/__main__.py` | `run`, `halt`, `resume`, `status`, `mark` |
| `tests/` | the state's file and the mark, the alarms, those on before he watched too, the battery low and at its end, the wait before the suit goes off and what calls it off, two drivers of the bias and the bias moved, her silence, her resets and her shutdown; a clean start, an unclean one, started again; through the link to the simulator's Mamka, a short on discharge halting and Mamka told, a resume with the suit asked for again, the battery's end shutting the suit down, running and halted, two drivers switched off, the link gone and her silence; the subscribers told of a halt and of the resume; her main button held, a short press and a halt it may not clear, and held resuming |

```
python3 -m storoz              # the daemon, by systemd
python3 -m storoz halt         # by hand, reason 9; `halt 8` from a service
python3 -m storoz resume       # the cause cleared
python3 -m storoz status       # running, or halted and why
python3 -m unittest discover -s tests -t .
```

- **His state** is one line in `/run/storoz/state`, `running` or `halted` and the reason, which a
  boot empties; the map's page shows it. The clean shutdown's mark is `/var/lib/storoz/clean`,
  written by `storoz mark` from a unit's `ExecStop=` as the system goes down, unless the suit is
  halted: then the next start stays halted too, until a person has looked. A halt and a resume
  queue their isolate with `systemctl --no-block`, so his loop keeps pinging the watchdog and at
  boot he does not wait for the boot that waits for him.
- **The suit asked for:** at a clean start and at a resume he sends Mamka the power's command 6
  once the map's unit is active, so that the map hears the bring-up from its beginning, and again
  once a second until her event 5 says it was taken. Nobody else asks her by himself; a person
  may, on the map's page.
- **The BMS's alarms,** by their bit in 0x12A0 (JK BMS RS485 Modbus general protocol V1.1, the
  live block's 0x00A0): fatal are 1 the MOSFETs over temperature, 11 a cell under its voltage, 13
  over-current on discharge, 14 a short on discharge and 15 over temperature on discharge; the
  others go into the journal by name. 4, a cell over its voltage, ends every charge on purpose
  ([Babuška](../../babuska/SOFTWARE.md)), so it halts nothing. Mamka's event 4 tells an alarm
  newly raised; those that are on already he takes from the first reading of her chip 0x04 after his
  start, after a resume and whenever the link is back.
- **The battery low:** her chip 0x04 is read once a second, halted or not, and its state of charge
  held against two thresholds, 20 % and 0 %, three readings in a row, by the rule the output service
  shares, `ci/charge.py` of the protocol. At each a line in the journal, and the wearer told by
  CI-BTP's event 10, his own while the suit is halted, the output service's while it runs. At 0 %
  for 20 s he writes Mamka the power's command 1, once a second until her event 5 says it was taken;
  a reading over 0 % calls it off (see [Baťa](../../bata/SOFTWARE.md#storož)).
- **Two modules driving the bias:** every unit's diagnostics carry its driver as read back from
  its chip ([Porjadok](../../porjadok/SOFTWARE.md#the-diagnostics)); two that say "on" in three
  diagnostics each halt with the reason 11, and every unit's driver is written off, once a
  second.
- **Mamka silent:** no datagram of hers for 3 s, the suit's time for silence, her state register
  0x02 asked once a second so the service mode, which sends nothing unasked, answers too; counted
  only while the link is up. The link gone for 10 s, once it was up, is the reason 8. **A reset of
  hers,** event 8, halts nothing, since she brings the lines up again by herself, unless a second
  one comes within a minute: the reason 4.
- **Her datagrams silent:** no cycle for 1 s while measuring, she still answering; measuring runs
  from her first cycle to her event 5, a power command taken (1, 3 or 6), her event 7, *stop*, or
  her event 8, so the cycles stopped on purpose are not counted. With her silent altogether, it is
  the 3 s of Mamka silent.
- **Shut down by her:** her event 5 with the command 1, his own at the battery's end or another's,
  or her event 12, the pack low, and he switches Baťa off in order, `systemctl poweroff`, halted or
  not; Borovičok goes before him, by a unit of his own ([units](../units/README.md)).
- **Over temperature:** every thermal zone in sysfs, read once a second, at 90 °C: over the
  kernel's throttling of the RK3588 from 85 °C and under its shutdown at 115 °C (see
  [Baťa](../../bata/SOFTWARE.md#storož)).
- **His units** are in [units](../units/README.md): his own `Type=notify`, `WatchdogSec=5s`,
  `Restart=always` with no limit on how often, `IgnoreOnIsolate=yes`; the mark's;
  `storoz-halt@8.service`, every service of the suit's `OnFailure=` once its start limit is spent
  (`StartLimitBurst=2`, `StartLimitIntervalSec=60s`, `RestartMode=direct`).
- **The subscribers:** `ci-btp.socket` holds Baťa's port, UDP 61001, and hands it to him and to
  the output service; while halted he reads the *subscribe*, answers it and sends CI-BTP's event 8
  once a second, 10 with it when the battery is low, at the resume 9 once (see
  [Baťa](../../bata/SOFTWARE.md#storož)); the port's code is the protocol's, `ci/port.py`, the
  output service's too.
- **The headband's main button:** her buttons are Baťa's input device, a USB HID keyboard (see
  [Nataša](../../natasa/SOFTWARE.md#the-usb-to-baťa)); halted for the reasons 8–10 he opens the
  device whose name holds `Natasa`, and her `KEY_VOICECOMMAND` held 3 s resumes as `storoz resume`
  does; a press from before he opened it is not seen.
- **Not yet,** each open in [Baťa](../../bata/SOFTWARE.md#open-questions): the Umnicas' PGOOD and
  the Hailos gone; the Hailo-10H's temperature.
