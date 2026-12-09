# Units

**Baťa's systemd units:** the suit's target and Storož's, Baťa's port, the Mamka link, the map,
Mamka's reader and the output service, as [Baťa](../../bata/SOFTWARE.md#storož) gives them;
checked with `systemd-analyze verify` (systemd 255), not yet run on the board.

| unit | what it is | wanted by |
|---|---|---|
| `suit.target` | the suit running: `Requires=` and `After=` `multi-user.target`, `AllowIsolate=yes` | Storož isolates it |
| `storoz.target` | Baťa halted: the same, `Conflicts=suit.target`; the default target | the boot; Storož isolates it |
| `storoz.service` | Storož, `Type=notify`, `Restart=always`, `IgnoreOnIsolate=yes`, `Sockets=ci-btp.socket` | `multi-user.target` |
| `storoz-mark.service` | the clean shutdown's mark: `storoz mark` from its `ExecStop=` | `multi-user.target` |
| `storoz-halt@.service` | `storoz halt %i`, the `OnFailure=` of a service that keeps dying, `@8` | `OnFailure=` |
| `ci-btp.socket` | Baťa's port, `ListenDatagram=61001`, `Service=storoz.service` | `sockets.target` |
| `mamka-link.service` | the Mamka link, `Type=notify`, `RuntimeDirectory=mamka-link`, `Restart=always`, `IgnoreOnIsolate=yes`, after `network-online.target`; cpu7, FIFO 41 | `multi-user.target` |
| `suit-map.service` | the map: the bring-up, ready once it is done (`Type=notify`, `TimeoutStartSec=10min`), then the status page; `StateDirectory=suit` | `multi-user.target` |
| `suit-reader.service` | Mamka's reader, `Requires=` and `After=` the map, `KillSignal=SIGINT`; cpu7, FIFO 40 | `suit.target` |
| `suit-output.service` | the output service, `Sockets=ci-btp.socket`; cpu6, FIFO 40 | `suit.target` |

```
cp -r software /opt/crazy-ivan/                    # the code, each package run from its folder
cp software/units/* /etc/systemd/system/
systemctl daemon-reload
systemctl enable storoz.service storoz-mark.service ci-btp.socket mamka-link.service \
    suit-map.service suit-reader.service suit-output.service
systemctl set-default storoz.target
```

- **Both targets require `multi-user.target`,** as `graphical.target` does
  (systemd.special(7)): the network, sshd, Storož, the link and the map are wanted by it,
  so they start at boot whichever target is the default and stay through an isolate either way;
  a halt stops only what `suit.target` wants. Storož and the link carry `IgnoreOnIsolate=yes`
  besides.
- **The boot:** `storoz.target` is the default; Storož, in `multi-user.target`, finds the mark
  and isolates `suit.target`, or stays halted with the reason 10. He queues the isolate with
  `--no-block`: started by the boot, he would otherwise wait for the boot that waits for him.
- **A service that keeps dying:** each of the suit's, the map's too, `Restart=on-failure`,
  `StartLimitBurst=2`, `StartLimitIntervalSec=60s` and `OnFailure=storoz-halt@8.service`, with
  `RestartMode=direct`: without it every failure passes through the failed state and runs
  `OnFailure=` at once, a restart following; with it `OnFailure=` runs only once the start limit is
  spent (systemd.service(5), `RestartMode=`, systemd 254 and later; Debian 13 has 257). The
  second failure within 60 s halts: the first start and one restart are the two starts allowed.
- **The watchdog:** `WatchdogSec=5s` for Storož, the link, the map, the reader and the output,
  each pinging WATCHDOG=1 at least once a second from its main loop, the map at every pass of
  its HTTP server's loop, every 0.5 s; it counts from READY=1, so a bring-up is not cut short
  by it (systemd.service(5), `WatchdogSec=`).
- **The cores:** cpu7 for the link and the reader, cpu6 for the output, `SCHED_FIFO` under the
  kernel's own threads, which take 50 (`MAX_RT_PRIO / 2`, `sched_set_fifo()`,
  `kernel/sched/syscalls.c`); the link a step above the reader, which it feeds. `isolcpus=6,7`,
  the interrupts on the small cores and `ethtool -C` go with the image, not with the units.
- **The paths:** the code under `/opt/crazy-ivan/software` (FHS 3.0, `/opt`), the map's file
  `/var/lib/suit/map.json`, Storož's mark `/var/lib/storoz/clean` and state `/run/storoz/state`,
  the link's socket `/run/mamka-link/link.sock`. Python's output unbuffered, so the journal has
  each line as it is written.
- **Open:** the network service that gives Mamka's port its address, for which the link waits
  through `network-online.target`; the address the map's page listens on, `127.0.0.1` until it
  is set; the model, the recorder and the assistants, whose units come with them.
