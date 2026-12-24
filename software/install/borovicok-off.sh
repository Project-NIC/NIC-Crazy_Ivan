#!/bin/sh
# Borovičok off before Baťa, by borovicok-off.service as Baťa goes down: after Baťa Mamka cuts the
# pack off under both. Only when Baťa is switched off, not at a reboot; over SSH with a key that can
# do nothing else on him; then a wait until he no longer answers, 40 s at most.
ADDRESS=172.31.253.2             # his, on the cable from Baťa (borovicok/bata.nmconnection)
KEY=/etc/crazy-ivan/borovicok    # made by install.sh; on him it runs `systemctl poweroff` alone

systemctl list-jobs --no-legend poweroff.target | grep -q poweroff.target || exit 0
there() { ping -c 1 -W 1 "$ADDRESS" > /dev/null 2>&1; }
if ! there; then
    echo "Borovičok does not answer: off, or not on the cable"
    exit 0
fi

# no known hosts: the key does nothing but this, and the cable has one other end
ssh -n -i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=3 \
    -o ServerAliveInterval=2 -o ServerAliveCountMax=2 -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR "root@$ADDRESS"
status=$?
if [ $status -ne 0 ]; then
    echo "Borovičok did not take the power-off: ssh $status" >&2
    exit 1
fi

n=0
while there; do
    n=$((n + 1))
    if [ $n -ge 40 ]; then
        echo "Borovičok still answers after 40 s" >&2
        exit 1
    fi
    sleep 1
done
echo "Borovičok is off"
