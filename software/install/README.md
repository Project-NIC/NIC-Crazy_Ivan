# Install

**Baťa's install:** the code and the [units](../units/README.md) into place and the system set
as [Baťa](../../bata/SOFTWARE.md#the-system) gives it. Run in a container without systemd, as in
an image's chroot, twice, and its units checked there with `systemd-analyze verify`; not yet run
on the board.

| file | what is in it |
|---|---|
| `install.sh` | Python 3 from Debian; the code to `/opt/crazy-ivan/software`; the units installed and enabled, `storoz.target` the default; the board's watchdog; the journal; APT's timers and irqbalance masked, unattended-upgrades purged; the kernel's arguments |
| `tune.sh` | at every boot, by `bata-tune.service`: Mamka's port found by Baťa's address on it, the kernel's software coalescing off on it, its interrupts on cpu7, ASPM off on its link; cpu7's deep idle state off |

```
sudo software/install/install.sh                   # on Baťa, from the repository
```

In Armbian's build, `software/` copied to `userpatches/overlay/`, and in
`userpatches/customize-image.sh`, which the build runs in the image's chroot with the overlay at
`/tmp/overlay` (Armbian build, `lib/functions/rootfs/customize.sh`):

```
/tmp/overlay/software/install/install.sh
```

- **The board's watchdog:** `RuntimeWatchdogSec=30s` in `/etc/systemd/system.conf.d/bata.conf`
  (systemd-system.conf(5)).
- **The journal** on the eMMC, `Storage=persistent`, `SystemMaxUse=256M` (journald.conf(5)), a
  size of my choosing; Armbian's logs in RAM off (`ENABLED=false` in
  `/etc/default/armbian-ramlog`). Armbian keeps `/var/log` in a RAM disk of 50 MB, written to the
  eMMC once a day and at a clean shutdown, and shrinks the journal to 5 MB
  (`armbian-ramlog`, `armbian-truncate-logs`, Armbian build, `packages/bsp/common`): an unclean
  stop, Storož's reason 10, would lose what led to it.
- **The kernel's arguments,** `isolcpus=6,7 irqaffinity=0-3`, added to `extraargs=` in
  `/boot/armbianEnv.txt`, which Armbian's boot script puts on the kernel's command line
  (`config/bootscripts/boot-rockchip64.cmd`); in effect from the next boot. `irqaffinity=` sets
  every interrupt's default to the small cores, `isolcpus=` keeps the scheduler off cpu6 and
  cpu7 (Documentation/admin-guide/kernel-parameters.txt, which marks `isolcpus` deprecated in
  favour of cpusets; it still works).
- **The coalescing on Mamka's port:** mainline's r8169 turns the RTL8125B's own interrupt
  coalescing off at every start (`rtl_hw_start_8125`, "disable interrupt coalescing") and refuses
  `ethtool -C` for the RTL8125 family (`rtl_set_coalesce` returns `-EOPNOTSUPP`); what it does
  switch on is the kernel's software coalescing, `gro_flush_timeout` 20,000 ns and
  `napi_defer_hard_irqs` 1 (`netdev_sw_irq_coalesce_default_on`, `net/core/dev.c`), and
  `tune.sh` writes 0 to both (Documentation/networking/napi.rst, "Software IRQ coalescing").
  Kernel v6.18, `drivers/net/ethernet/realtek/r8169_main.c`.
- **Her interrupts** are her port's MSI vectors, `/sys/class/net/<port>/device/msi_irqs`, each
  put on cpu7 through `/proc/irq/<n>/smp_affinity_list`; irqbalance, were it installed, would move
  them back, so it is masked. **ASPM** is switched off on her link through
  `/sys/bus/pci/devices/.../link/*_aspm`, where the kernel offers them
  (Documentation/ABI/testing/sysfs-bus-pci). **cpu7's deep idle state** is off through
  `cpuidle/state1/disable` (Documentation/ABI/testing/sysfs-devices-system-cpu).
- **Her port is found by its address,** 172.31.255.1, so which of the two 2.5GbE ports is hers
  is not written anywhere; `bata-tune.service` runs once the network is online and before the
  Mamka link.
- **Open:** the network's settings, which give her port its address, and the service that
  applies them; cpu6–7's fixed frequency, its value not chosen, which Armbian's
  `/etc/default/cpufrequtils` sets per cluster (`POLICY6_GOVERNOR`, `POLICY6_MIN_SPEED`,
  `POLICY6_MAX_SPEED`); SSH by keys only, which needs the key to log in with in the image first;
  nftables, which needs the names of the interfaces and of Baťa's access point; the fallback
  kernel in the boot menu.
