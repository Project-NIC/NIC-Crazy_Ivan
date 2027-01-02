<div align="center">

# Baťa: software

**What runs on the computer: the system, the latency, the output modes and the learning.**

↑ [Baťa](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## The system

The modules are written in C with no operating system, but Baťa won't be programmed that way.
He runs **Debian 13 (trixie), arm64, in Armbian's Minimal / IOT build** for the ROCK 5T: no
desktop, an image of ~300 MB as Armbian's trixie minimal images go, and on it only the suit's
services, Storož, the assistants' programs and the Hailo's driver. Armbian brings the board's
boot loader and support, and its build takes patches of one's own, so the kernel is ours (see
[the kernel](#the-kernel)); systemd, which Storož works through, is Debian's.

- **The ground it stands on:** the eMMC, 8 GB of RAM at least (no ROCK 5T of 2 GB), a fallback
  kernel in the boot menu, the journal on the eMMC and capped, Armbian's logs in RAM off so an
  unclean stop keeps what led to it, the map's JSON written atomically, a new file renamed over the
  old. Baťa's install sets the system up, in the image or on Baťa: `software/install`
  ([software](../software/install/README.md)). Nothing comes in but what the suit uses,
  nftables closing the rest: from Mamka her datagrams to the link, from the headband CI-BTP, from
  Borovičok's port SSH, the map's page and CI-BTP; Baťa's own access point to be added; SSH by keys
  only once a key is there to log in with; Mamka's
  port, J6, carries her two fixed addresses ([Mamka](../mamka/SOFTWARE.md#the-ethernet-to-baťa))
  and nothing else, set whether she is on or not, and the headband's USB link Baťa's end of hers;
  Borovičok's port, J8, Baťa's end of their cable, 172.31.253.1, with DHCP beside it for a router;
  systemd-networkd sets all three ([install](../software/install/README.md)).
- **Nothing runs by itself.** No updates in the background: APT's two timers, `apt-daily.timer`
  and `apt-daily-upgrade.timer`, are masked and unattended-upgrades is not installed (Debian
  ships it switched off anyway). Nothing else the suit does not use is installed. Baťa does the
  suit's work and nothing more, and through Storož watches that no service does what it should
  not.
- **Updates by hand,** from Borovičok or another computer over SSH, or with one script run from
  there that stops the suit, updates Baťa, starts the suit again and checks it; never while the
  suit is worn.
- **Borovičok** runs the same Debian with a desktop (see
  [hardware](HARDWARE.md#borovičok)), and the same kernel; his end of the cable, 172.31.253.2, is
  NetworkManager's, as Armbian's desktop images have it ([install](../software/install/README.md)).
- **The microphones only while someone listens:** one unit, `microphones.service`, with
  `StopWhenUnneeded=yes`, turns the headband's microphones on over its USB when it starts and off
  when it stops, and `headphones.service` does the same with its speakers, bound by every service
  that plays, so the stream is said to start and stop and never guessed from silence.
  Every service that listens binds to it, `BindsTo=` and `After=`: Taťána's dictation and
  Pomoščnik, the big family; Soňa, Nikita and Taťána's reading are the headband's own (see
  [Nataša](../natasa/README.md#her-cubs-and-the-two-families)). systemd starts it with the first of
  them and stops it after the last, so the microphones stream to Baťa only while one listens.

**Baťa does little to the data.** He checks each frame's CRC, computes the envelopes and the
IMUs' quaternions of the step (see [signals](SIGNALS.md)), ~10 MFLOP/s, and hands the model its
window; the Hailo does the rest, and the CPU keeps watch on the input and delivers the results
on the output.

- The Hailo reads its input from Baťa's RAM with its own DMA: HailoRT maps a buffer for it with
  `dma_map()` or `dma_map_dmabuf()`. There is no way round the RAM: in the kernel's device trees the
  RK3588's PCIe controllers are not marked `dma-coherent` (`rk3588-base.dtsi`, `rk3588-extra.dtsi`,
  where PCIe goes through the SMMU), so devices on PCIe never see the CPU caches and read and write
  RAM directly.
- The RAM costs nothing here: Mamka's datagram, 1 446 B a cycle, ~2.8 MB/s, ~23 cache lines.
- Two copies: the network card's DMA fills the kernel's socket buffer, `recv` copies it to the
  Mamka link, and the link's send copies it once more to the reader over a local socket (see
  [Storož](#storož)); the Hailo gets only the windows of values the CPU builds from it (see
  [signals](SIGNALS.md)). Without a driver of our own there is no way round the first, the second
  is the price of one owner of the socket, and 1 446 B a cycle cost next to nothing either way;
  the hop's time is measured on the board.

## The kernel

On the ROCK 5T Baťa runs a mainline kernel with two things of his own, an overlay and one patched
driver. Both are small and both are kept in `software/`.

- **The overlay:** SPI1_M1 with chip select 1 at ~10 MHz, the second way to Mamka on the flat
  cable; I2S2_M1 as the slave with a dummy codec; pin 36 as an input with an interrupt, "data
  ready"; two free header GPIOs,
  chosen when Terem is drawn, as inputs for the Umnicas' PGOOD; the console on pins 8 and 10 left
  to the ROCK; and the two converters of
  [Terem](../terem/HARDWARE.md#the-converters) as regulators: `regulator-fixed`,
  `enable-active-high`, `gpios` on header pin 16 (GPIO3_A4) for A and pin 32 (GPIO3_C2) for B,
  `startup-delay-us = <4000>` for the LM62460's turn-on and soft start, 1.2 + 2.7 ms at most
  (t_EN and t_SS, SNVSBZ4A), no
  `vin-supply` (Terem's converters run from the battery; naming the ROCK's `vcc3v3_pcie30` would
  make the kernel raise GPIO1_A4 and run the ROCK's own converter idle whenever a Hailo is
  powered, so that rail stays unused and the core disables it), and `vpcie3v3-supply` of
  `pcie3x4` set to A and of `pcie3x2` to B. The *normal* profile sets one port
  `status = "disabled"`. And the USB-C's DisplayPort, which the ROCK 5T's mainline device tree
  leaves off though the board is wired for it (see
  [hardware](HARDWARE.md#which-computer)): the FUSB302B on I2C4 with its interrupt, the
  connector with DisplayPort's alternate mode and the PHY's DisplayPort side, after the RK3588
  boards whose device trees have it already; as a source it offers 5 V at 1.5 A, over the
  glasses' 1 A.
- **The patched driver:** mainline `pcie-dw-rockchip.c` has no `remove` and sets
  `suppress_bind_attrs`, so a port can neither be unbound nor rebound while running, and
  its regulator, PERST# and clocks are held from boot to shutdown. The patch adds a `remove`
  that undoes probe in reverse, PERST# driven low first, then `dw_pcie_host_deinit`, the PHY
  off and out (`rockchip_pcie_phy_deinit`), the clocks off, the reset asserted, while the devm
  cleanup disables the regulator, and drops `suppress_bind_attrs`. Other DWC drivers in the tree
  carry a remove of that shape; it is tens of lines, kept as one patch file against the kernel
  version in use and re-applied on each kernel.
- **Off and on, one Umnica at a time:** off is `unbind` of her port in
  `/sys/bus/platform/drivers/rockchip-dw-pcie/`, after the Hailo's own driver has let her go:
  PERST# falls, the port goes, the regulator and with it her 3.3 V. PERST# stays low while she is
  off, as M.2 has it asserted whenever the power is off (PCI Express M.2 Specification Rev 1.0,
  3.1.3.4); the pin's level once the driver has let it go is seen on the first board. On is
  `bind`: the regulator,
  its 4 ms, the PHY, PERST# held 100 ms (`PCIE_T_PVPERL_MS`) and released, the link trained and
  the device enumerated, the same sequence as at boot. A Hailo whose converter tripped (PGOOD
  low) is taken off that way, and tried again once.

## Storož

**Storož** is one small daemon with one job: when something fatal
breaks, he stops the household, leaves the gate open and says why. One path for every fatal
fault instead of a recovery branch for each.

- **The services** of the suit, Mamka's reader, the model, the output, the recorder and the
  assistants, are systemd units wanted by one target, `suit.target`. Storož is a unit of his
  own, started before them, `Restart=always`, and not part of that target. Both targets
  `Requires=` and `After=` `multi-user.target`, as `graphical.target` does
  (systemd.special(7)), and `AllowIsolate=yes`: the network, `sshd`, Storož, the Mamka link and
  the map, whose page stays up in a halt, are wanted by `multi-user.target`, so they start at
  boot whichever target is the default and stay through an isolate, which stops every unit the
  new target does not pull in, a unit stopped on purpose not restarted by its `Restart=`
  (systemd.unit(5), systemd.service(5)): otherwise `storoz resume` would stop the watchman and
  the SSH session that said it. Storož and the link carry `IgnoreOnIsolate=yes` besides. The
  units are `software/units` ([software](../software/units/README.md)).
- **Baťa always starts halted:** the default target is `storoz.target`, and Storož looks for the
  mark a clean shutdown leaves, a file written as the system goes down, unless the suit is halted
  then. Found, he removes it, isolates `suit.target` and asks Mamka for the suit, her power command
  6, as soon as the map is up to hear the bring-up, and once a second until her event 5 says it was
  taken; missing, he stays halted with the reason 10, an unclean start, and asks her for nothing:
  the watchdog, a kernel panic, the power lost, or a halt that nobody has resumed. The watchdog's
  driver tells no boot status (`dw_wdt.c`), so the mark is what tells the three from a clean start.
  Started again while the suit runs, after a crash of his own or his `WatchdogSec`, he finds
  `suit.target` active and carries on, and while halted keeps his reason from his state's file; the
  mark, `/var/lib/storoz/clean`, decides only at his first start after a boot, when that file is not
  there yet.
- **Watchdogs:** the RK3588's own, `watchdog@feaf0000` (`rockchip,rk3588-wdt`, `snps,dw-wdt`,
  enabled in mainline's `rk3588-base.dtsi`), driven by systemd, `RuntimeWatchdogSec=30s`: systemd
  pings it at least every half of it, so a hung kernel or a hung systemd reboots the board, the
  driver taking the nearest of its sixteen periods (systemd-system.conf(5)). Every service of the
  suit, and Storož, has `WatchdogSec=` of a few seconds and pings from its main loop
  (`sd_notify`, `WATCHDOG=1`): a service that hangs without dying is aborted and restarted by its
  `Restart=` (systemd.service(5)), and one that keeps doing it is Storož's reason 8: its
  `OnFailure=` runs `storoz halt 8` once its start limit is spent (`StartLimitBurst=2`,
  `StartLimitIntervalSec=60s`, systemd.unit(5)), with `RestartMode=direct`, without which every
  failure passes through the failed state and runs `OnFailure=` at once (systemd.service(5)). Storož
  himself and the Mamka link are started again without end, a second between the tries
  (`StartLimitIntervalSec=0`): by itself systemd leaves a unit after five tries in 10 s
  (systemd-system.conf(5)), and nobody would halt the suit for them.
- **What he watches:** Mamka's state and events in her datagrams (a unit's place empty, a unit gone,
  a BMS alarm, the branches' PG, a reset of hers), the battery's charge in her chip 0x04, the bias
  driver each module reads back into its diagnostics, her port's link and the Mamka link; the
  Umnicas' PGOOD on their header GPIOs (GPIO events); the Hailo devices on the bus (a `remove` from
  udev, HailoRT's errors); Mamka's cycles while measuring (none for a second while she still
  answers, measuring running from her first cycle to her event 5, a power command taken, her event
  7, *stop*, or 8, her reset); the SoC's temperatures in sysfs and the Hailos' through HailoRT; the
  disk when recording; and systemd itself (a unit that failed twice in a minute).
- **Fatal:** an Umnica gone or her converter tripped (after the one `bind` retry of
  [the kernel](#the-kernel)), Mamka's datagrams silent, Mamka silent (no datagram of hers for 3 s,
  her state asked once a second) or reset twice within a minute, a temperature over its limit, a BMS
  alarm that touches the discharge (the MOSFETs over temperature, a cell under its voltage,
  over-current, a short or over temperature on discharge: bits 1, 11, 13, 14 and 15 of 0x12A0, JK
  BMS RS485 Modbus general protocol V1.1), two modules driving the bias, a service that keeps dying,
  the Mamka link gone for 10 s, and a halt by hand; the second Umnica in the brutal fitting is not
  fatal, the cameras moving to the RK3588's NPU. **Not fatal,** handled where it happens and logged:
  the BMS's other alarms, a cell over its voltage among them, which ends every charge on purpose
  (see [Babuška](../babuska/SOFTWARE.md#the-bmss-settings)); one reset of Mamka's, after which she
  raises the lines again and the measuring begins anew; a damaged frame (a gap), a unit gone from a
  line (the data go on with a hole), the glove missing, a sensor off, a lost UDP frame; the disk
  full, which stops the recording and not the suit; the battery low, which halts nobody in the
  street (below).
- **An alarm already on:** Mamka's event 4 tells of an alarm newly raised, so Storož takes those
  that are on from her chip 0x04, from its first reading after his start, after a resume and
  whenever the link comes back.
- **The battery low:** he reads the BMS's state of charge in her chip 0x04 once a second, halted or
  not, and three readings in a row at a threshold or under it count. **At 20 %** the wearer is
  warned through the headband: ~31 Wh are left, ~1.5–2 h in the small fitting, ~28 min at the 65 W
  of two computers (see [Babuška](../babuska/HARDWARE.md#the-battery)). **At 0 %,** the pack's 20 %,
  the wearer is told again, and 20 s later, the battery still at 0 %, he writes Mamka the power's
  command 1, once a second until her event 5 says it was taken: the suit goes off as below. The 20 %
  and the 20 s are those of Linux on a battery, UPower's `PercentageLow` and its wait before its
  critical action (`etc/UPower.conf` and `src/up-daemon.c`, 1.90.9, trixie's). Each threshold is
  told once, the pack being charged with the suit off. Behind them stand Mamka's own threshold on
  the pack's voltage, its value still open (see [Mamka](../mamka/SOFTWARE.md#open-questions)), and
  the BMS's cut at 10 V.
- **Two modules driving the bias** are told by each module's own reading of its driver, not by its
  setting: one "on" is right for the whole suit, two in three diagnostics each halt it with the
  reason 11, and every unit's driver is then written off, once a second (see
  [Rubaška](../rubaska/HARDWARE.md#sensing-module)).
- **The temperatures:** mainline's `rk3588-base.dtsi` makes the TSADC's seven sensors seven thermal
  zones: the package, two of the big cores, the little cores, the centre, the GPU and the NPU. The
  cores and the GPU are throttled from 85 °C (a passive trip), the NPU not at all (no trip but the
  critical); every zone has a critical trip at 115 °C, where the kernel shuts the board down in
  order (`thermal_core.c`, the default action of `kernel/reboot.c`); and the TSADC resets the chip
  by itself at 120 °C (`rockchip,hw-tshut-temp`). Storož halts the suit when any zone reaches 90 °C:
  the model and the services stopped, the load falls long before the kernel's shutdown; and Mrazík
  is sized to keep the SoC under it (see [Babuška](../babuska/CONSTRUCTION.md#heat)). The RK3588's
  own datasheet is not published by Rockchip or Radxa, so no junction limit is read from it.
- **What he does:** `systemctl isolate storoz.target`, a target that conflicts with `suit.target`
  and keeps `multi-user.target` and nothing of the suit, so the services fall and the terminal
  stays; queued with `--no-block`, so his loop goes on meanwhile. Then, once a second until told
  otherwise: CI-BTP's event 8, *halted*, the reason in `which`, to every subscriber (see Baťa's port
  below), the headband among them, which tells the wearer, and to Mamka the power's command 4 with
  the reason (0x41, chip 0x00, register 0x10, see
  [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)), who notes it; the lines, the headband and
  Mamka run on without Baťa. Should Baťa fall silent altogether, the headband says "unit
  disconnected" by itself. No reboot, no automatic retry: a person comes over SSH or from Borovičok,
  reads the journal, clears the cause and says `storoz resume`, which isolates `suit.target` again,
  writes the command 5 and asks for the suit anew, the command 6; for the reasons 8–10 the
  headband's main button held 3 s resumes too, Storož reading her buttons as Baťa's input device
  (see [Nataša](../natasa/SOFTWARE.md#the-usb-to-baťa)). His state is one line in
  `/run/storoz/state`, which the map's page shows; `storoz halt` halts by hand, reason 9, or for a
  service that finds its fatal. His code is `software/storoz`
  ([software](../software/storoz/README.md)).
- **The suit switched off:** told by Mamka, her event 5 with the command 1, whoever wrote it, or her
  event 12, the pack's voltage low, he runs `systemctl poweroff`, halted or not. As the system goes
  down, a unit of its own asks Borovičok over SSH to go off, with a key that can do nothing else on
  him, and waits until he is silent, 40 s at most; the mark is written, Baťa goes, and Mamka, seeing
  his pin 1 fall, takes the pack off (see [Mamka](../mamka/HARDWARE.md#on-and-off)). Any `poweroff`
  of Baťa's goes the same way; at a reboot Borovičok stays.
- **Mamka's reader,** a service of `suit.target` and a client of the Mamka link, on cpu7 (see [the
  cores](#cores-on-the-rock-5t)), starts the measurement at the end of every bring-up, told by the
  map's file `/run/suit/units.json`, a new one each time: it reads each unit's table for its kind
  and its IMUs and sends each *get ready*, to all once more when one has not answered, a unit
  waiting for *start* 1 s at most; then the first *start*, cycle 0, which Mamka sends down every
  line at her timer's tick, reporting event 6. With neither the event nor a cycle within 1 s it
  begins with *get ready* again, three times at most. A unit with an IMU missing measures, the
  missing one's steps zeros; one with an ADS1298 or its settings missing does not. It takes her
  cycles in order by their full numbers, from cycle 0 on, asks for a jump again (*send cycles
  again*) and waits 16 cycles, ~8 ms, before a cycle counts as lost; it puts the IMU steps together
  and writes its counts to the journal once a minute.
- **The reader's end:** it sends *stop*, which Mamka reports as event 7; her event 5 or 8 ends the
  measuring too, and the next bring-up's end begins it anew. With no bring-up for 20 s it fails, and
  the second time in a minute Storož halts the suit; units still in the active mode it has brought
  up anew, the power's command 3. Started again after a crash of its own, it reads on from the cycle
  that comes. The windows for the model come with the model. Its code is `software/reader`
  ([software](../software/reader/README.md)).
- **The Mamka link,** one small daemon outside `suit.target`, `IgnoreOnIsolate=yes`, owns the UDP
  socket to her, the spidev of the header's way and every frame to and from Mamka, as gpsd owns a
  GPS for its clients; Storož, the services and the status page speak through it, so command 4 and
  the events still reach her while `storoz.target` holds. They connect to its Unix socket, a
  connection a subscription, and speak in her own datagrams: each gets every datagram she sends, a
  cycle as it came, and sends its frames down in datagrams of kind 3; the link numbers the commands
  anew on the way down and gives each answer, known by its unit, its number and its kind, back to
  the one who asked, its number restored, in a datagram of kind 3, from a cycle's seven places too.
  A client that does not read in time loses datagrams and holds nobody. The header's way waits for
  the board. Its code is `software/link` ([software](../software/link/README.md)). The headband
  needs no link of this kind: her buttons are Baťa's input device and his events reach her on his
  port. The status page stays up in a halt.
- **Baťa's port,** UDP 61001, CI-BTP's *subscribe* and frames (see
  [Porjadok](../porjadok/SOFTWARE.md#ci-btp)), is held by systemd in `ci-btp.socket`
  (`ListenDatagram=61001`), outside `suit.target`, so it stays open in a halt. The output service
  and Storož both inherit it (`Sockets=ci-btp.socket`), and the socket's `Service=` is Storož's
  own unit, so traffic never starts the output service (systemd.service(5), `Sockets=`). While the
  suit runs, the output service reads the *subscribe*; while it is halted, Storož does: the
  clients repeat theirs every second, so he knows them all within a second, answers each as Baťa
  answers it, and sends each once a second a frame in its class, the event 8 with the reason to
  those who asked for events, the event 10 with it when the battery is low, and alive and empty to
  the rest; the frame's sample is Mamka's last cycle, and a repeat is the same event with the same
  count. At the resume he sends the event 9 once and leaves the port. The output service, while the
  suit runs, sends Mamka's buttons and BMS alarms as events and, every second, the event 10 when the
  battery is low, by Storož's own rule, and an alive frame to each subscriber that got nothing else;
  its code is `software/output` ([software](../software/output/README.md)).
- **Reasons** (1 B): 1 an Umnica gone, 2 an Umnica's converter (PGOOD low), 3 Mamka's datagrams
  silent, 4 Mamka silent or reset twice within a minute, 5 over temperature, 6 a BMS alarm that
  touches the discharge, 7 free, 8 a service that keeps dying or the Mamka link gone, 9 by hand, 10
  an unclean start, 11 two modules driving the bias.

## Budilnik

**Budilnik** wakes a wearer who has left the suit alone, and if nobody
answers it puts the household to bed. A service of Baťa's: with every IMU at rest, no button
pressed on the headband and no subscriber, it plays a line in the headphones after a first time, and
after a second asks Mamka for the suit shut down in order (the power's command 1, see
[Mamka](../mamka/HARDWARE.md#on-and-off)). A movement or a press starts the count again. The
times, the lines and the voice are settings, as many lines as anyone wants: our own, in Russian,
recorded or synthesized on Baťa.

## Cores on the ROCK 5T

| cores | job |
|---|---|
| cpu0–3, A55 | the system and everything else, interrupts included |
| cpu7, A76 | input: Mamka's datagrams, hand-off to the Hailo |
| cpu6, A76 | output: the Hailo's results out over UDP or USB HID |
| cpu4–5, A76 | free: sound, the big family's assistants, learning, applications |

- **The suit's level runs on cpu4–5 alone,** with no NPU and no Hailo: Taťána's Parakeet and
  Pomoščnik's OCR (see [Taťána](../tatana/README.md), [Pomoščnik](../pomoscnik/README.md)); Soňa,
  Nikita and Taťána's reading run on the headband (see
  [Nataša](../natasa/README.md#her-cubs-and-the-two-families)). The first Umnica is the suit's; the
  second, in the brutal fitting, is for Ďaďa Sem's cameras and Pomoščnik's "what is it" only.
  Without it the cameras go to the RK3588's NPU and "what is it" online.
- cpu6 and cpu7 are set aside (`isolcpus=6,7`, the interrupts moved to the small cores by
  `irqaffinity=0-3`, threads pinned with `SCHED_FIFO`).
- **Mamka's datagrams:** her port's RTL8125B with no interrupt coalescing: the chip's own the driver
  turns off at every start and `ethtool -C` is refused on it, while the kernel's software
  coalescing, which the driver switches on, 20 µs, goes off through `gro_flush_timeout` and
  `napi_defer_hard_irqs` (`r8169_main.c`, `rtl_hw_start_8125`, `rtl_set_coalesce`; see
  [install](../software/install/README.md)); PCIe's power saving (ASPM) off on its link, its
  interrupt, the link's thread and the reader's on cpu7; the socket's buffer (`SO_RCVBUF`) holds
  ~0.4 s, her ring's, so a late wake catches up from it, and a cycle lost on the way is asked for
  again (see [Porjadok](../porjadok/SOFTWARE.md#into-baťa)).
- The clock is set per cluster: cpu0–3, cpu4–5 and cpu6–7 each have their own. cpu6–7 run at a
  fixed frequency so the response does not wander; the profiles hold cpu4–5 lower or let them go.
- The device tree gives every core a deep idle state (`CPU_SLEEP`, `rk3588-base.dtsi`); on the
  input core it is switched off (`cpuidle/state1/disable`), so the core waits in WFI and wakes
  quickly.

## Latency

From a sample to the output:

| stretch | time |
|---|---|
| sample to Mamka, by the unit's slot | 55–250 µs; a cycle's frames of data are complete at 250 µs |
| Mamka to Baťa, one datagram a cycle, the frames as they came in places by the unit's kind | 1 446 B in ~121 µs at 100 Mbit/s; ~0.37 ms from DRDY in all |
| a step's IMU data, carried in the frames 0–7, 0–11 or all 16 | ~4–8 ms, the step's last bytes in its eighth to sixteenth frame |
| Linux taking the datagram | tens to ~200 µs, now and then a few ms; to be measured |
| the step's envelope and the model's window | 8.3 ms for the step; the window of 267 ms is history, not delay (see [signals](SIGNALS.md)) |
| inference on the Hailo-10H | to be measured |
| output over USB HID | 1 ms (full speed) or 0.125 ms (high speed) |
| output over UDP on Wi-Fi | usually a few ms, with jitter |

Muscles fire before the body moves; the delay is on the order of tens of ms. A step to the side
can show in the EMG before the leg moves, which wins back part of the recognition time.

## Output modes

- **Vector mode:** the values described under [Porjadok](../porjadok/SOFTWARE.md#output) go out over
  UDP, on Wi-Fi, which joins nothing, or on Ethernet, whose transformers isolate it; only the
  capacitor many sockets put from the transformers to the shield bridges it for AC.
- **HID mode** for a computer outside the backpack (Borovičok gets the same over the cable): Baťa
  plugs into it over USB as a keyboard and mouse, set up through
  Linux's USB gadget configuration (configfs) with no driver to write. Gestures turn into key
  presses, for older games for instance: steps on the spot move, the head looks around, the arm aims
  as the mouse.
  - On the ROCK 5T it goes out of the USB-C, which is dual-role and does not power the board;
    it is also the glasses' port, so the two do not run at once.
  - Between Baťa and the other computer sits a USB isolator, TI **ISOUSB211** (SLLSFC5D): a USB 2.0
    repeater at low, full and high speed (1.5, 12 and 480 Mbit/s), 5 700 Vrms of isolation,
    SSOP-28, no crystal, and automatic role reversal, so the ROCK 5T's dual-role USB-C works
    through it. It carries D+ and D− alone; CC and VBUS are the board's (SLLSFC5D, 7.3.3). Each
    side is fed on its own: side 1, the suit's, from the suit's 5 V on VBUS1 (4.25 to 5.5 V, an LDO
    inside makes its 3.3 V), since Baťa as a device gives no VBUS ("The upstream-facing
    (peripheral) port does not provide power to the USB VBUS", TI's SLYT822). So the board is a
    host to Baťa's USB-C, Rp on its CC and a switched, limited 5 V on its VBUS from the suit, and a
    device to the other computer, Rd on its CC; side 2 from the other computer's VBUS; ~10–15 mA
    a side plus up to ~96 mA on the transmitting side at high speed. V1OK and V2OK tell each
    side the other is up. It sits in the backpack between Baťa's USB-C and the shell's socket,
    so the suit and the wearer stay apart from the other computer's ground, and its 5 V never
    meets the suit's.
- **The whole system on a ROCK 5T,** Borovičok, or Baťa alone: the applications run on it, and its
  USB-C carries the picture to glasses that take DisplayPort over USB-C (VITURE, XREAL and the
  like), with their power and their head sensors on the same cable; the suit is the mouse, the
  keyboard and the hands. Radxa gives the port DisplayPort up to 4K at 60 Hz. In the mainline kernel
  (7.3) the ROCK 5T's device tree does not switch it on yet: the USB-C controller is marked `fail`
  there for the 5B, which a power-delivery reset takes off its supply, and the 5T, fed from DC, does
  not have that problem; the DisplayPort driver itself is in mainline, and other RK3588 boards
  switch it on, so Baťa's overlay does too (see [the kernel](#the-kernel)). The fallback is an
  HDMI output through a powered HDMI-to-USB-C adapter, which XREAL's manual shows for computers
  with HDMI only.

## Learning

The Hailo only runs models; HailoRT has no functions for training. Models are compiled for it
with the Hailo Dataflow Compiler on a PC: for the Hailo-10H its version 5.x, on x86 Ubuntu
22.04 or 24.04 (hailo_model_zoo, GETTING_STARTED), with 16 GB of RAM or more.

- **A layout is judged on three putting-ons at least,** the spread between them given beside its
  score, so that one good fit is not taken for a good layout.

The goal is a suit that learns on its own: put it on and wear it for a week, at work, in town,
out picking mushrooms, charging the batteries as needed. Once it has learned, a small piece of
code runs on one core. The plan:

- **The IMUs teach the EMG.** What the IMUs measure becomes the target for the EMG part of the
  model, so nobody has to label anything by hand. The EMG runs ahead of the movement, so the
  model learns to see a movement coming.
- **A split model.** The large fixed part, which turns EMG and IMU data into features, runs on
  the Hailo. A small last part learns on a free core of Baťa, for this person and this fit of
  the suit, and afterwards runs on one core.
- **The general part** is trained on a PC from recordings and compiled for the Hailo.
- **Recordings** are made only when asked, and then perhaps only parts, in BDF, the events as BDF+
  annotations so that the profession's software reads them (see
  [Porjadok](../porjadok/SOFTWARE.md#ci-btp)): all the EMG, 288 channels of 24 bits at 1 920 SPS,
  is 1.66 MB/s, ~6.0 GB an hour, and a part a fraction of it. The large ones go to Borovičok's
  NVMe SSD, since Baťa's PCIe goes to the Hailos in the normal and brutal fittings.
- Learning takes more battery than plain running. That is accepted.
- **The model's shape: convolutions only,** so that one model runs on the Hailo, on the
  RK3588's own NPU and on the cores alike, and the small fitting's fallback is the same model:
  - **The input as an image,** 1 × 32 × 888: the window of 32 steps, the 288 envelopes and the
    100 IMUs' 6 values of each step, 888 values a step, variant A's (see [signals](SIGNALS.md)).
    Variant B's EMG comes as 1 × 512 × 288, the raw samples, into a front of convolutions over
    time with a stride of 16 down to the 32 steps, then 1 × 1 across the channels, joined to the
    IMUs' 1 × 32 × 600; the body after it is variant A's.
  - **Convolutions over time** with a kernel of 1 × k, **1 × 1 across the channels**, which also
    stands for the fully connected head; the 32 steps are covered by stacking layers or by a
    stride of 2, not by dilation.
  - **ReLU and residual additions right after a convolution,** where both can fuse them.
  - **INT8 quantised per tensor,** not per channel.
  - **No recurrent layers and no attention:** a window of 32 steps needs neither.
- **Why:** the Hailo's compiler takes convolutions, depthwise convolutions, element-wise
  operations, average pooling and ReLU, SiLU, Hard-Swish, Mish, PReLU, Tanh; GeLU is a preview,
  and recurrent layers, attention, softmax and layer normalisation are not in that list (the
  Hailo Community's list of supported operators); a layer it does not take fails the whole
  compile, nothing falls back to the CPU. Mesa's Teflon on the RK3588 accelerates convolutions
  only, per-tensor quantised and without dilation, with an addition or a ReLU fused into them;
  everything else runs on the CPU (Mesa's Teflon page; its Rocket driver as reported in 2026).

## The map

The map, the suit's table of what is fitted, and every unit's settings live here, keyed by each
unit's UID; a unit keeps nothing in its flash but its firmware and its boot log, and Baťa sends
the settings through Mamka at every start (see
[Porjadok](../porjadok/SOFTWARE.md#the-registers)). Where a
unit sits on the body no unit can tell, so Baťa asks: an application over plain HTTP, minimal in
what it needs and in its graphics, opened in the browser of a phone, of Borovičok or of the glasses,
up from Baťa's boot and in a halt too.

- **What it knows without asking:** the line a unit answers on tells only the port it is plugged
  into. By default a piece of the suit is a line, so a first fitting is read that way: 1 the left
  arm with its shoulder, 2 the right arm, 3 the left leg, 4 the right leg, 5 the head, 6 the
  chest, 7 the back with the neck, 8 a reserve (see [Mamka](../mamka/HARDWARE.md#lines)); the
  kind tells the glove and the sock, so a line that carries one of them carries a limb, whatever
  its number. A module replaced, a new UID on a line where one of the map is missing, takes the
  missing one's place, and the application only confirms it.
- **What it asks:** the order on a line, at the first fitting or when two modules of one line change
  at once, the piece a line carries wherever it is not the default, and which module drives the
  bias, whenever none of those that are up does. The module's status LED blinks (register 0x02, see
  [Porjadok](../porjadok/SOFTWARE.md#the-registers)) and the application asks which place it is,
  offering the line's free places. Every unit has its number from the bring-up, its own from the
  map or, a new one, its type's next free one, so its LED blinks before its place is known; a
  replacement keeps its own. A unit of the map missing at a bring-up stays in it, shown as
  missing, until the person forgets it.
- **What it shows,** one page, a table by line: the place, the UID's last four hex digits, the
  kind, the firmware's version, present or missing; for a module whether it drives the bias and
  its strip's ground layer; from the diagnostics, the electrodes off by the last check, the
  temperature, the lowest 3.3 V and the last reset's cause; what went wrong at the last bring-up,
  unit by unit; whether the suit is in the service mode, measuring or stopped; and Storož's state,
  running or halted and why, with no button: resuming stays over SSH.
- **What it sets by hand,** at any time: which piece of the suit each line carries (any piece on any
  line, or none) and the place of every unit, a unit's place asked again at a button; each on a page
  of its own that does not reload, so nothing chosen is lost.
- **What it sets while nothing is measured:** which module drives the bias, one alone: a second one
  chosen takes it over, a replacement takes it with its place, and a module placed again gives it
  up; each unit's strip's ground layer, driven by default; for the whole suit the IMU mode and the
  ADS1298's registers. In effect from the next bring-up, since Baťa sends them at every one.
- **What it does at a button:** the bring-up again, the lines off and on, at any time; in the
  service mode *discover* alone, for a unit that lost its number, as after its firmware's update,
  with nothing powered off, and the bus test on every unit, for a time chosen, 10 minutes at most
  (see [Porjadok](../porjadok/SOFTWARE.md#bring-up)).
- **The bring-up,** by the Mamka link: the map listens as long as it runs and does Baťa's part of
  every one, whoever asked for it, Storož at a start or a resume, a person on the page, or Mamka
  herself after a reset; by itself it raises no line. Mamka finds the units herself and sends up
  each *discover* answer, its line and its kind in it, then event 3; Baťa gives each unit its number
  by *assign*, reads its table and its boot log's newest start with how the run before it ended, and
  Mamka's own the same way, puts the suit against the map and writes each unit its settings; the
  order of the cycle's places it learns from the slots the units took (see
  [Porjadok](../porjadok/SOFTWARE.md#bring-up)). At its end it writes the units that are up into
  `/run/suit/units.json`, the word for the reader to begin, and takes the file away at Mamka's event
  5 or 8; started again while the suit runs, it takes the units from the file and writes them
  nothing. Its code is `suitmap/link.py` ([software](../software/map/README.md)).
- **How:** one Python program, the standard library only; plain HTML forms with no JavaScript,
  the page reloading itself every 2 s; the map one JSON file keyed by the UID, which can be edited
  over SSH too; listening on Baťa's local network only.

**The map's file,** as a configuration manager keeps its nodes' settings and writes them at every
boot, each node found by its identity (CANopen's concise DCF, CiA 302-3; EtherCAT's network
information file with each slave's init commands):

| field | what |
|---|---|
| `lines` | the piece each line carries, line 1 to 8: 1 the left arm with its shoulder … 7 the back with the neck, 0 none |
| `imu_mode` | register 0x01 of every unit, one for the suit: 0 eight samples at 960 Hz summed, 1 the chip's 120 Hz |
| `ads1298` | `first` and `second`, registers 0x01–0x19 of chip 0x01 and of a module's chip 0x06, 25 B each, as [Rubaška](../rubaska/SOFTWARE.md#the-ads129xs-settings) gives them; the second's RLD_SENSP and RLD_SENSN 0x00 |
| `units` | an entry a unit, keyed by its UID, 24 hex digits: `line`, `kind` and `ads` as the last bring-up found them; `place` 0–20, 0 not known; `number`, the one *assign* gives, kept from bring-up to bring-up; `confirmed`; `bias`, 1 on the one module that drives; `shield`, register 0x03, 1 the strip's ground layers driven; `replaces`, a missing unit whose place a new one takes until confirmed |

At every start Baťa writes each unit through Mamka, to its number: chip 0x00's registers 0x00
(`bias`), 0x01 (`imu_mode`) and 0x03 (`shield`), then the ADS1298's 25 registers a chip in one
write each. Not in the file: what a unit reports at each start (its firmware, its chips) and what
its firmware fixes (the IMUs' registers by the mode, PD_RLD and the lead-off check's bits).

**The place list,** the numbers behind meta 1's places (see
[Porjadok](../porjadok/SOFTWARE.md#ci-btp)), twenty at most, with the line each takes by default;
the line does not fix the place, the map does; 0 an unknown place:

| by default on line | places |
|---|---|
| 1 | 1 the left shoulder, 2 the left upper arm, 3 the left forearm, 4 the left hand: the glove; without it no unit, the hand's four IMUs on the forearm's module |
| 2 | 5–8 the same on the right |
| 3 | 9 the left hip, 10 the left thigh, 11 the left calf, 12 the left foot: the sock; in a boot no unit, its four IMUs on the calf's module |
| 4 | 13–16 the same on the right |
| 5 | 17 the head |
| 6 | 18 the chest and abdomen |
| 7 | 19 the neck and upper back, 20 the lower back |
| 8 | a reserve, no place yet; open for a simple headband |

**The joint list,** a first draft, the numbers behind the joint table of meta 3 and 4
(see [Porjadok](../porjadok/SOFTWARE.md#ci-btp)): 56 joints, 96 of the snapshot's 127 values, each
the turn of its child bone in its parent bone's frame, from the IMUs' places in Bogatyr's
CONSTRUCTION ([the IMUs](../bogatyr/CONSTRUCTION.md#the-imus)); the bones' IMUs in the order of each
unit's table, the glove's zones in the order of its branches, the thumb first, then the index,
middle, ring and little fingers and the carpus (see [Rubaška](../rubaska/HARDWARE.md#the-glove)),
and the foot's four, on the sock or the calf, guessed until the sock's table is fixed. The ranges
are first guesses with room to spare, set by the recordings, in the table in 2° steps; the shoulder
and the hip as a swing and a twist (see [Porjadok](../porjadok/SOFTWARE.md#output)). In code:
`software/map/suitmap/lists.py`.

| joint | name | parent → child | axes, degrees |
|---|---|---|---|
| 1 | head on neck | C2 → skull | flexion -60 to 60, abduction -50 to 50, rotation -90 to 90 |
| 2 | neck | upper thorax → C2 | flexion -60 to 60, abduction -50 to 50, rotation -90 to 90 |
| 3 | thoracic spine | lower thorax → upper thorax | flexion -40 to 60, abduction -40 to 40, rotation -50 to 50 |
| 4 | lumbar spine | pelvis → lower thorax | flexion -40 to 80, abduction -40 to 40, rotation -40 to 40 |
| 5 | left scapula on thorax | upper thorax → left scapula | flexion -40 to 40, abduction -40 to 40, rotation -40 to 40 |
| 6 | left clavicle on sternum | sternum → left clavicle | flexion -40 to 40, abduction -40 to 40 |
| 7 | left shoulder | left scapula → left humerus | swing forward -150 to 150, swing out -150 to 150, twist -90 to 90 |
| 8 | left elbow | left humerus → left ulna | flexion -10 to 160 |
| 9 | left forearm | left ulna → left radius | rotation -100 to 100 |
| 10 | left wrist | left radius → left hand | flexion -90 to 90, abduction -40 to 40 |
| 11 | left thumb CMC | left hand → left thumb metacarpal | flexion -30 to 60, abduction -20 to 80 |
| 12 | left thumb MCP | left thumb metacarpal → left thumb proximal | flexion -20 to 80 |
| 13 | left thumb IP | left thumb proximal → left thumb distal | flexion -30 to 100 |
| 14 | left index MCP | left hand → left index proximal | flexion -40 to 100, abduction -30 to 30 |
| 15 | left index PIP | left index proximal → left index middle | flexion -10 to 120 |
| 16 | left index DIP | left index middle → left index distal | flexion -20 to 100 |
| 17 | left middle MCP | left hand → left middle proximal | flexion -40 to 100, abduction -30 to 30 |
| 18 | left middle PIP | left middle proximal → left middle middle | flexion -10 to 120 |
| 19 | left middle DIP | left middle middle → left middle distal | flexion -20 to 100 |
| 20 | left ring MCP | left hand → left ring proximal | flexion -40 to 100, abduction -30 to 30 |
| 21 | left ring PIP | left ring proximal → left ring middle | flexion -10 to 120 |
| 22 | left ring DIP | left ring middle → left ring distal | flexion -20 to 100 |
| 23 | left little MCP | left hand → left little proximal | flexion -40 to 100, abduction -30 to 30 |
| 24 | left little PIP | left little proximal → left little middle | flexion -10 to 120 |
| 25 | left little DIP | left little middle → left little distal | flexion -20 to 100 |
| 26 | left hip | pelvis → left femur | swing forward -150 to 150, swing out -150 to 150, twist -90 to 90 |
| 27 | left knee | left femur → left tibia | flexion -10 to 160, rotation -40 to 40 |
| 28 | left ankle | left tibia → left calcaneus | flexion -60 to 40, abduction -40 to 40 |
| 29 | left midfoot | left calcaneus → left forefoot | flexion -30 to 30, abduction -30 to 30 |
| 30 | left big toe | left forefoot → left hallux | flexion -40 to 90 |
| 31 | right scapula on thorax | upper thorax → right scapula | flexion -40 to 40, abduction -40 to 40, rotation -40 to 40 |
| 32 | right clavicle on sternum | sternum → right clavicle | flexion -40 to 40, abduction -40 to 40 |
| 33 | right shoulder | right scapula → right humerus | swing forward -150 to 150, swing out -150 to 150, twist -90 to 90 |
| 34 | right elbow | right humerus → right ulna | flexion -10 to 160 |
| 35 | right forearm | right ulna → right radius | rotation -100 to 100 |
| 36 | right wrist | right radius → right hand | flexion -90 to 90, abduction -40 to 40 |
| 37 | right thumb CMC | right hand → right thumb metacarpal | flexion -30 to 60, abduction -20 to 80 |
| 38 | right thumb MCP | right thumb metacarpal → right thumb proximal | flexion -20 to 80 |
| 39 | right thumb IP | right thumb proximal → right thumb distal | flexion -30 to 100 |
| 40 | right index MCP | right hand → right index proximal | flexion -40 to 100, abduction -30 to 30 |
| 41 | right index PIP | right index proximal → right index middle | flexion -10 to 120 |
| 42 | right index DIP | right index middle → right index distal | flexion -20 to 100 |
| 43 | right middle MCP | right hand → right middle proximal | flexion -40 to 100, abduction -30 to 30 |
| 44 | right middle PIP | right middle proximal → right middle middle | flexion -10 to 120 |
| 45 | right middle DIP | right middle middle → right middle distal | flexion -20 to 100 |
| 46 | right ring MCP | right hand → right ring proximal | flexion -40 to 100, abduction -30 to 30 |
| 47 | right ring PIP | right ring proximal → right ring middle | flexion -10 to 120 |
| 48 | right ring DIP | right ring middle → right ring distal | flexion -20 to 100 |
| 49 | right little MCP | right hand → right little proximal | flexion -40 to 100, abduction -30 to 30 |
| 50 | right little PIP | right little proximal → right little middle | flexion -10 to 120 |
| 51 | right little DIP | right little middle → right little distal | flexion -20 to 100 |
| 52 | right hip | pelvis → right femur | swing forward -150 to 150, swing out -150 to 150, twist -90 to 90 |
| 53 | right knee | right femur → right tibia | flexion -10 to 160, rotation -40 to 40 |
| 54 | right ankle | right tibia → right calcaneus | flexion -60 to 40, abduction -40 to 40 |
| 55 | right midfoot | right calcaneus → right forefoot | flexion -30 to 30, abduction -30 to 30 |
| 56 | right big toe | right forefoot → right hallux | flexion -40 to 90 |

## Assistive use

Muscles below a spinal cord injury often still carry signals even when nothing moves:

- A sleeve of electrodes on the forearm of a person with motor-complete tetraplegia decoded
  attempted movements of single fingers correctly 88 ± 24% of the time (J. Neurophysiol.
  126(6), 2021).
- Carnegie Mellon and Meta are testing a surface-EMG wristband with people with spinal cord
  injuries, who control computer games and screens with it from the first day.

So the suit could let a person who cannot move control a mouse by trying to move a hand. The
face works as in anyone else; a camera can add it. Two things differ from ordinary use: with no
movement the IMUs cannot teach, so the targets come from prompted attempts ("now try to raise
your hand"); and injuries differ in level and extent, so a model learned with one person is a
starting point that then adapts to each next one.

## Open questions

- the joint list's first draft: its ranges, the spine's four joints and the foot's four places, on
  the first recordings,
- the ROCK's header 3.3 V off at a poweroff, tried on the first ROCK: on paper it goes off, pins 1
  and 17 being VCC_3V3_S3 from the RK806's BUCK8 (schematic v1.24, pages 29 and 31), the RK806 the
  mainline's `system-power-controller`, whose power-off writes DEV_OFF (`rk8xx-core.c`), and its
  shutdown powering down the whole system (Rockchip's RK806 Developer Guide, 1.4); else the
  clean-shutdown mark and "pin 1 has fallen" mislead, and every start is reason 10,
- the USB-C behind the ISOUSB211 drawn: the Rp and the switched 5 V toward Baťa, the Rd toward the
  other computer,
- the system measured: its RAM and its boot time; Armbian gives no figure for its minimal image,
- the kernel: ours on mainline, against Rockchip's, which idled ~2 W lower than mainline 6.8.1 on
  a ROCK 5B (Thomas Kaiser, 2024); the overlay's DisplayPort on USB-C tried with the glasses,
- Mesa's Teflon with the Rocket driver, which came in Mesa 25.3: trixie ships
  `mesa-teflon-delegate` 25.0.7, trixie-backports 26.1.6 for arm64 (packages.debian.org), so the
  small fitting takes it from the backports, or from trixie's own by then,
- the overlay and the driver patch written and tried on a ROCK 5T: the two regulators, the
  ports' supplies, unbind and bind with one module, then with two,
- to measure: Mamka's datagrams to the reader through the link (cyclictest, or a PREEMPT_RT
  kernel;
  [asked in Discussions](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/20)),
  the latency of a small model on the Hailo-10H, the USB HID gadget, the Ethernet to Borovičok,
- the model's shape above tried: through Hailo's parser on the Dataflow Compiler 5.x, whose
  own list of layers sits behind Hailo's login, and through Teflon on a ROCK 5T,
- where learning recordings go without Borovičok: an SSD on Baťa's USB 3, in the small fitting
  an NVMe SSD in one of his free M.2 slots, or features only,
- the *small* fitting: a model on the RK3588's own NPU through `accel/rocket` and Mesa's Teflon,
  how large it may be and how fast it runs
  ([asked in Discussions](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/21)),
- Storož's ways not yet laid out, his code waiting for them: the Umnicas' PGOOD lines and the Hailos
  gone; and the Hailo-10H's temperature: HailoRT's `Device::get_health_information` gives the chip's
  own limits (up to four throttling levels, each with its temperature and its clock, and the orange
  and red thresholds, `hailo_health_info_t` in `hailort.h`), and Storož would halt at its red;
  whether the call answers on the 10H beside a running model is asked of Hailo.
