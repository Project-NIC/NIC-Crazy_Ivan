# Storož

**Baťa's halt daemon:** when something fatal breaks he stops the household, leaves the gate open
and says why ([Baťa](../../bata/SOFTWARE.md#storož)). Python 3, the standard library only; he
reaches Mamka through the Mamka link ([link](../link/README.md)), the codecs the protocol's.

| file | what is in it |
|---|---|
| `storoz/core.py` | the reasons; the BMS's alarms that are fatal; his state in a file; the watch over Mamka's datagrams, a protective alarm among her events and her silence |
| `storoz/daemon.py` | the start, by suit.target, this boot's state or the clean shutdown's mark; the loop once a second; a halt and a resume through `systemctl isolate`; the reason and the power's command 4 to Mamka, 5 at a resume; the headband's main button held resuming for the reasons 8–10 |
| `storoz/buttons.py` | the headband's main button: her input device found by its name, its events read, a press held 3 s |
| `storoz/__main__.py` | `run`, `halt`, `resume`, `status`, `mark` |
| `tests/` | the state's file, the alarms, her silence; a clean start, an unclean one, started again; through the link to the simulator's Mamka, a short on discharge halting and Mamka told, a resume, and her silence; the subscribers told of a halt and of the resume; her main button held, a short press and a halt it may not clear, and held resuming |

```
python3 -m storoz              # the daemon, by systemd
python3 -m storoz halt         # by hand, reason 9; `halt 8` or `halt 11` from a service
python3 -m storoz resume       # the cause cleared
python3 -m storoz status       # running, or halted and why
python3 -m unittest discover -s tests -t .
```

- **His state** is one line in `/run/storoz/state`, `running` or `halted` and the reason, which a
  boot empties; the map's page shows it. The clean shutdown's mark is `/var/lib/storoz/clean`,
  written by `storoz mark` from a unit's `ExecStop=` as the system goes down. A halt and a resume
  queue their isolate with `systemctl --no-block`, so his loop keeps pinging the watchdog and at
  boot he does not wait for the boot that waits for him.
- **The BMS's fatal alarms,** by their bit in 0x12A0, which Mamka's event 4 carries (JK BMS RS485
  Modbus general protocol V1.1, the live block's 0x00A0): 1 the MOSFETs over temperature, 4 a cell
  over its voltage, 7 a short on charge, 8 over temperature on charge, 11 a cell under its
  voltage, 13 over-current on discharge, 14 a short on discharge, 15 over temperature on
  discharge; the others are shown and not fatal.
- **Mamka silent:** no datagram of hers for 3 s, the suit's time for silence, her state register
  0x02 asked once a second so the service mode, which sends nothing unasked, answers too; counted
  only while the link is up, which systemd restarts.
- **Her datagrams silent:** no cycle for 1 s while measuring, she still answering; measuring runs
  from her first cycle to her event 5, a power command taken (1, 3 or 6), or her event 7, *stop*, so
  the cycles stopped on purpose are not counted. With her silent altogether, it is the 3 s of Mamka
  silent.
- **Over temperature:** every thermal zone in sysfs, read once a second, at 90 °C: over the
  kernel's throttling of the RK3588 from 85 °C and under its shutdown at 115 °C (see
  [Baťa](../../bata/SOFTWARE.md#storož)).
- **His units** are in [units](../units/README.md): his own `Type=notify`, `WatchdogSec=5s`,
  `Restart=always`, `IgnoreOnIsolate=yes`; the mark's; `storoz-halt@8.service`, every service of
  the suit's `OnFailure=` once its start limit is spent (`StartLimitBurst=2`,
  `StartLimitIntervalSec=60s`, `RestartMode=direct`); the signals' check of the bias will run
  `storoz halt 11`.
- **The subscribers:** `ci-btp.socket` holds Baťa's port, UDP 61001, and hands it to him and to
  the output service; while halted he reads the *subscribe*, answers it and sends CI-BTP's event
  8 once a second, at the resume 9 once (see [Baťa](../../bata/SOFTWARE.md#storož)); the port's
  code is the protocol's, `ci/port.py`, the output service's too.
- **The headband's main button:** her buttons are Baťa's input device, a USB HID keyboard (see
  [Nataša](../../natasa/SOFTWARE.md#the-usb-to-baťa)); halted for the reasons 8–10 he opens the
  device whose name holds `Natasa`, and her `KEY_VOICECOMMAND` held 3 s resumes as `storoz resume`
  does; a press from before he opened it is not seen.
- **Not yet,** each open in [Baťa](../../bata/SOFTWARE.md#open-questions): the Umnicas' PGOOD and
  the Hailos gone; the Hailo-10H's temperature.
