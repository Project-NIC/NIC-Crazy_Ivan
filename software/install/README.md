# Install

**Baťa's install:** the code and the [units](../units/README.md) into place and the system set
as [Baťa](../../bata/SOFTWARE.md#the-system) gives it. Run in a container without systemd, as in
an image's chroot, twice, and its units checked there with `systemd-analyze verify`; not yet run
on the board. Borovičok takes one file, his end of the cable to Baťa.

| file | what is in it |
|---|---|
| `install.sh` | Python 3 and iproute2 from Debian; the code to `/opt/crazy-ivan/software`; the units installed and enabled, `storoz.target` the default; the network's three files; the board's watchdog; the journal; APT's timers and irqbalance masked, unattended-upgrades purged; the kernel's arguments |
| `network/05-mamka.network` | Mamka's port, J6: 172.31.255.1/30 and nothing else, set with no carrier too; the system online once it is set |
| `network/05-natasa.network` | the headband's NCM function on Baťa's USB: 172.31.254.1/30 |
| `network/05-borovicok.network` | Borovičok's port, J8: 172.31.253.1/30, and DHCP for a router on it |
| `borovicok/bata.nmconnection` | on Borovičok, NetworkManager's profile for his J6: 172.31.253.2/30, never a default route |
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

On Borovičok, from the repository; `nmcli` only where NetworkManager runs, not in a chroot:

```
sudo install -m 600 software/install/borovicok/bata.nmconnection \
    /etc/NetworkManager/system-connections/
sudo nmcli connection reload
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
- **The network** is systemd-networkd's, which Armbian's minimal images use, configured through
  Netplan: its `10-dhcp-all-interfaces.yaml` gives every Ethernet port DHCP, and its
  `systemd-networkd-wait-online` waits for any one link, 20 s at most (Armbian build,
  `lib/functions/configuration/main-config.sh`, `extensions/network/`). Netplan writes
  `/run/systemd/network/10-netplan-*.network` (Netplan, `src/networkd.c`), and networkd applies
  the first file in alphanumeric order that matches a link, whatever its directory
  (systemd.network(5), systemd 257), so the three files here, `05-`, come first for their links
  and every other port keeps Armbian's DHCP.
- **Mamka's port is J6,** "RJ45_1" at the board's corner, J8 beside it, "RJ45_2", Borovičok's
  (Radxa, ROCK 5T placement map v1.24). J6 is on PCIE20_0 (ROCK 5T schematic v1.24, sheet 25),
  the controller `pcie2x1l2` on `combphy0`, PCI domain 4, buses 0x40–0x4f
  (`rk3588-base.dtsi`, kernel v6.18), so its RTL8125B is at bus 0x41 and its name `enP4p65s0`,
  the domain and the bus in decimal (systemd.net-naming-scheme(7)); J8 is on PCIE20_2, sheet 34,
  `pcie2x1l1`, domain 3, `enP3p49s0`.
- **Her address stays whatever the cable:** `ConfigureWithoutCarrier=yes` sets it before Mamka
  is on and keeps it when she goes off, DHCP, IPv6's link-local address and router adverts off
  as the option needs (systemd.network(5)); `RequiredForOnline=no-carrier` makes the system
  online once it is set, so the link and `bata-tune.service`, after `network-online.target`,
  start without waiting for Borovičok's port. Tried with systemd-networkd 255 on a link with no
  carrier: the address set, kept over the carrier's coming and going, no IPv6, the netplan-like
  DHCP file applied to the other port only, `wait-online --any` done at once.
- **Borovičok's cable** runs from Baťa's J8 to Borovičok's J6, so on both boards J6 faces the
  suit and Borovičok's J8 stays free for the outside, with Armbian's DHCP. Baťa 172.31.253.1, he
  .2. Baťa's end keeps DHCP beside the address, so a router on J8 gives him an address for updates
  when Borovičok is not there; `RequiredForOnline=no`, so the system never waits for it.
- **Borovičok's network** is NetworkManager's, which Armbian's desktop images use, Netplan only
  handing it every device (`renderer: NetworkManager`; Armbian build,
  `extensions/network/net-network-manager.sh`, `config-nm/netplan/`). His profile was written by
  `nmcli --offline` (NetworkManager 1.46): J6 by its name, the address by hand, never a default
  route, IPv6 off, `autoconnect-priority` 10 against the default 0, so it wins over any other
  profile for that port (nm-settings-nmcli(5)). NetworkManager makes its default wired connection
  only for a port that has no profile (NetworkManager.conf(5), `no-auto-default`), so J8 takes
  that one. The file must be root's and 0600, or NetworkManager ignores it (nm-settings-keyfile(5)).
- **Both ends tried** in a container on two virtual links named as on the boards: networkd 255
  applied `05-borovicok.network` to `enP3p49s0` over a Netplan-like DHCP file for every port, set
  172.31.253.1/30, and `wait-online --any` was done with Mamka's port beside it;
  NetworkManager 1.46 set 172.31.253.2/30 on `enP4p65s0` with the profile `bata`, and gave the
  other link its default wired connection.
- **The headband** is matched by her function's driver, `cdc_ncm` (systemd.network(5),
  `Driver=`), whatever name Linux gives the link.
- **Her port is found by its address** in `tune.sh`, 172.31.255.1, so it follows the network's
  file.
- **Open:** Baťa's access point; cpu6–7's fixed frequency, its value
  not chosen, which Armbian's `/etc/default/cpufrequtils` sets per cluster (`POLICY6_GOVERNOR`,
  `POLICY6_MIN_SPEED`, `POLICY6_MAX_SPEED`); SSH by keys only, which needs the key to log in with in
  the image first; nftables, which needs the names of the interfaces and of Baťa's access point; the
  fallback kernel in the boot menu.
