# Install

**Baťa's install:** the code and the [units](../units/README.md) into place and the system set
as [Baťa](../../bata/SOFTWARE.md#the-system) gives it. Run in a container without systemd, as in
an image's chroot, twice, and its units checked there with `systemd-analyze verify`; not yet run
on the board. Borovičok takes one file, his end of the cable to Baťa, and one line, Baťa's key
that switches him off.

| file | what is in it |
|---|---|
| `install.sh` | Python 3, iproute2, nftables, ssh and ping from Debian; the code to `/opt/crazy-ivan/software`; the units installed and enabled, `storoz.target` the default; the network's four files; the firewall; the key for Borovičok's power-off; SSH by keys only once a key is there; the board's watchdog; the journal; APT's timers and irqbalance masked, unattended-upgrades purged; the kernel's arguments |
| `network/05-mamka.network` | Mamka's port, J6: 172.31.255.1/30 and nothing else, set with no carrier too; the system online once it is set |
| `network/05-natasa.network` | the headband's NCM function on Baťa's USB: 172.31.254.1/30 |
| `network/05-natasa.link` | the headband's link named `natasa`, so the firewall can name it |
| `network/05-borovicok.network` | Borovičok's port, J8: 172.31.253.1/30, and DHCP for a router on it |
| `borovicok/bata.nmconnection` | on Borovičok, NetworkManager's profile for his J6: 172.31.253.2/30, never a default route |
| `nftables.conf` | Baťa's firewall, `/etc/nftables.conf`: in, only what the suit uses; out, everything |
| `ssh/bata.conf` | SSH by keys only, `/etc/ssh/sshd_config.d/` |
| `tune.sh` | at every boot, by `bata-tune.service`: Mamka's port found by Baťa's address on it, the kernel's software coalescing off on it, its interrupts on cpu7, ASPM off on its link; cpu7's deep idle state off |
| `borovicok-off.sh` | as Baťa is switched off, by `borovicok-off.service`: Borovičok asked over SSH to shut down, and waited for until he is silent, 40 s at most |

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

and, as one line more in `/root/.ssh/authorized_keys` there, the one `install.sh` prints on Baťa:

```
restrict,command="systemctl poweroff" ssh-ed25519 <Baťa's public key>
```

- **Borovičok off before Baťa.** Mamka watches Baťa's pin 1 and then cuts the pack off
  ([Mamka](../../mamka/HARDWARE.md#on-and-off)), under Borovičok too, so Baťa, whenever he is
  switched off and not at a reboot (a job for `poweroff.target` in `systemctl list-jobs`),
  switches Borovičok off first. The key, `/etc/crazy-ivan/borovicok`, made once by `install.sh`,
  opens nothing else: `restrict` and `command=` in his `authorized_keys` (sshd(8), "AUTHORIZED_KEYS
  FILE FORMAT") run `systemctl poweroff` whatever is asked. Off the cable, or off already, he is
  passed over. Tried with OpenSSH 9.6 at both ends, `systemctl` and `ping` played by scripts: a
  reboot, a Borovičok who is not there, one who goes silent and one who does not, another command
  with the same key, and a key he does not know.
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
  switch on is the kernel's software coalescing, `gro_flush_timeout` 20 000 ns and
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
  `Driver=`), whatever name Linux gives the link, and `05-natasa.link` names the link `natasa` by
  the same match, as udev brings it up (systemd.link(5)). Tried with udev 255 on a virtual link,
  the match turned to its driver, `veth`: the file applied and the link renamed.
- **The firewall** is nftables, as Debian has it: `/etc/nftables.conf` loaded by
  `nftables.service`, `Before=network-pre.target`, enabled by the install (Debian's nftables
  1.1.3-1, `debian/nftables.service`), in effect from the next boot. Everything coming in is
  dropped but for the answers to what Baťa sent and:

| from | what comes in |
|---|---|
| Baťa himself, `lo` | everything |
| Mamka, `enP4p65s0` | UDP to the link's port 61000, from 172.31.255.2 alone |
| the headband, `natasa` | UDP to Baťa's port 61001; ping |
| Borovičok's port, `enP3p49s0` | SSH, TCP 22; the map's page, TCP 8080; UDP 61001; DHCP's answers; ping |

- **The map's page** listens on every address (`--host 0.0.0.0` in `suit-map.service`), the
  firewall letting it in from Baťa himself and Borovičok's port alone, so it does not fail to start
  when Borovičok is off and his port has no address, which networkd sets only with a carrier
  (systemd.network(5), `ConfigureWithoutCarrier=`).
- **The firewall tried** in four network namespaces joined by virtual links named as on the board,
  with listeners on every port above and on two more: each row's traffic came in, Mamka's datagrams
  from another address did not, nor UDP 61001 or SSH from Mamka, nor SSH or the page from the
  headband, nor TCP 9999 or UDP 5000 from Borovičok's side; ping from Mamka did not.
- **SSH by keys only:** `ssh/bata.conf` turns passwords off and keeps root to keys, and Debian's
  `sshd_config` reads `sshd_config.d/*.conf` at its top, the first value of each keyword being the
  one taken (sshd_config(5); Debian's openssh 10.0p1-7+deb13u4, `sshd_config`). The install puts
  it in only when an `authorized_keys` of root or of a user holds a key, so nobody is locked out;
  until then it says so, and run again after a key is put in, it closes passwords. Tried with
  OpenSSH 9.6's `sshd -T` on a configuration that allows passwords and root below its `Include`:
  passwords and keyboard-interactive off, root by key only; the install's both ways run in a
  container.
- **Mamka's port is found by its address** in `tune.sh`, 172.31.255.1, so it follows the network's
  file.
- **Open:** Baťa's access point, and its rows in the firewall; cpu6–7's fixed frequency, its
  value not chosen, which Armbian's `/etc/default/cpufrequtils` sets per cluster
  (`POLICY6_GOVERNOR`, `POLICY6_MIN_SPEED`, `POLICY6_MAX_SPEED`); the owner's SSH key; the fallback
  kernel in the boot menu.
