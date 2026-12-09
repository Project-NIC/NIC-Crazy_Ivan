#!/bin/bash
# Baťa's install: the code and the units into place, the system set as Baťa's page gives it.
# As root, on Baťa from the repository's software/, or in the image's chroot from Armbian's
# userpatches/customize-image.sh with software/ in userpatches/overlay:
#     /tmp/overlay/software/install/install.sh
# Run again, it sets the same again.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/.." && pwd)            # the repository's software/
DST=/opt/crazy-ivan/software

# the services' language and tune.sh's ip; nothing the suit does not use
apt-get update
apt-get install -y --no-install-recommends python3 iproute2

# the code, each package run from its folder
if [ "$SRC" != "$DST" ]; then
    rm -rf "$DST"
    mkdir -p "$(dirname "$DST")"
    cp -r "$SRC" "$DST"
fi
find "$DST" -name __pycache__ -prune -exec rm -rf {} +

# the units; storoz.target the default, Storož isolating suit.target at a clean start
install -m 644 "$DST"/units/*.service "$DST"/units/*.socket "$DST"/units/*.target \
    /etc/systemd/system/
if [ -d /run/systemd/system ]; then              # booted with systemd (sd_booted(3)), not a chroot
    systemctl daemon-reload
fi
systemctl enable storoz.service storoz-mark.service ci-btp.socket mamka-link.service \
    suit-map.service suit-reader.service suit-output.service bata-tune.service
systemctl set-default storoz.target

# the network: Mamka's port and the headband's fixed addresses, read by systemd-networkd before
# Armbian's netplan files, which give every other Ethernet port DHCP
install -d /etc/systemd/network
install -m 644 "$DST"/install/network/*.network /etc/systemd/network/

# the board's watchdog, driven by systemd: a hung kernel or systemd reboots the board
mkdir -p /etc/systemd/system.conf.d
cat > /etc/systemd/system.conf.d/bata.conf <<'END'
[Manager]
RuntimeWatchdogSec=30s
END

# the journal on the eMMC and capped; Armbian's logs in RAM off, so an unclean stop keeps
# what led to it
mkdir -p /etc/systemd/journald.conf.d
cat > /etc/systemd/journald.conf.d/bata.conf <<'END'
[Journal]
Storage=persistent
SystemMaxUse=256M
END
if [ -f /etc/default/armbian-ramlog ]; then
    sed -i 's/^ENABLED=.*/ENABLED=false/' /etc/default/armbian-ramlog
fi

# nothing runs by itself: no updates in the background; no irqbalance to move her interrupt
systemctl mask apt-daily.timer apt-daily-upgrade.timer irqbalance.service
apt-get purge -y unattended-upgrades

# cpu6 and cpu7 set aside, every interrupt on the small cores; her port's goes to cpu7 at boot
# (bata-tune.service)
ENV=/boot/armbianEnv.txt
ARGS="isolcpus=6,7 irqaffinity=0-3"
if grep -q '^extraargs=' "$ENV" 2>/dev/null; then
    sed -i -E '/^extraargs=/{s/(=| )(isolcpus|irqaffinity)=[^ ]*/\1/g;s/ +/ /g;s/ $//;'\
's/$/ '"$ARGS"'/;s/= /=/}' "$ENV"
else
    echo "extraargs=$ARGS" >> "$ENV"
fi
echo "installed; the kernel's arguments take effect at the next boot"
