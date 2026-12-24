#!/bin/bash
# Baťa's install: the code and the units into place, the system set as Baťa's page gives it.
# As root, on Baťa from the repository's software/, or in the image's chroot from Armbian's
# userpatches/customize-image.sh with software/ in userpatches/overlay:
#     /tmp/overlay/software/install/install.sh
# Run again, it sets the same again.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/.." && pwd)            # the repository's software/
DST=/opt/crazy-ivan/software

# the services' language, tune.sh's ip, the firewall, and borovicok-off.sh's ssh and ping; nothing
# the suit does not use
apt-get update
apt-get install -y --no-install-recommends python3 iproute2 nftables openssh-client iputils-ping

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
    suit-map.service suit-reader.service suit-output.service bata-tune.service \
    borovicok-off.service
systemctl set-default storoz.target

# the network: Mamka's port, the headband's and Borovičok's fixed addresses, read by
# systemd-networkd before Armbian's netplan files, which give every other Ethernet port DHCP;
# the headband's link named for the firewall
install -d /etc/systemd/network
install -m 644 "$DST"/install/network/*.network "$DST"/install/network/*.link \
    /etc/systemd/network/

# the firewall, loaded before the network comes up (Debian's nftables.service), from the next boot
install -m 755 "$DST"/install/nftables.conf /etc/nftables.conf
systemctl enable nftables.service

# the key that switches Borovičok off and can do nothing else on him, made once; its line goes
# into /root/.ssh/authorized_keys on Borovičok
KEY=/etc/crazy-ivan/borovicok
if [ ! -f "$KEY" ]; then
    install -d -m 700 "$(dirname "$KEY")"
    ssh-keygen -q -t ed25519 -N "" -C "bata, Borovicok's power-off" -f "$KEY"
fi
echo "for /root/.ssh/authorized_keys on Borovičok, one line:"
echo "restrict,command=\"systemctl poweroff\" $(cat "$KEY.pub")"

# SSH by keys only, once a key is there to log in with; until then passwords stay on
if grep -qsE '^(ssh-|ecdsa-|sk-)' /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; then
    install -d /etc/ssh/sshd_config.d
    install -m 644 "$DST"/install/ssh/bata.conf /etc/ssh/sshd_config.d/bata.conf
    if [ -d /run/systemd/system ]; then
        systemctl try-reload-or-restart ssh.service
    fi
else
    echo "no SSH key in any authorized_keys: passwords stay on; add a key and run this again"
fi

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
echo "installed; the kernel's arguments and the firewall take effect at the next boot"
